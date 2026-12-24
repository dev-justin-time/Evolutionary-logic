import os
from pathlib import Path
import numpy as np

try:
    import cv2
except Exception:
    cv2 = None
import onnxruntime as ort

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "vendor" / "desktop-imports" / "floorplan-expert-trained-model" / "floorplan_expert_team.onnx"

# semantic class ids from CubiCasa5K CLASS_MAP used during training
CLASS_NAMES = {
    0: "background",
    1: "wall",
    2: "door",
    3: "window",
    4: "room",
    5: "stairs",
    6: "fixture",
}
ROOM_CLASS = 4

_session = None


def get_session():
    global _session
    if _session is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError("ONNX model not found: %s" % MODEL_PATH)
        _session = ort.InferenceSession(str(MODEL_PATH), providers=["CPUExecutionProvider"])
    return _session


def preprocess(image_bgr, size=512):
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(rgb, (size, size), interpolation=cv2.INTER_AREA)
    arr = resized.astype(np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    arr = (arr - mean) / std
    arr = np.transpose(arr, (2, 0, 1))  # CHW
    arr = np.expand_dims(arr, 0).astype(np.float32)  # NCHW
    return arr, rgb.shape[1], rgb.shape[0]


def _rooms_from_model_mask(mask, orig_w, orig_h):
    room_mask = (mask == ROOM_CLASS).astype(np.uint8) * 255
    kernel = np.ones((5, 5), np.uint8)
    room_mask = cv2.morphologyEx(room_mask, cv2.MORPH_OPEN, kernel)
    room_mask = cv2.morphologyEx(room_mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(room_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    scale_x = orig_w / 512.0
    scale_y = orig_h / 512.0

    rooms = []
    for idx, c in enumerate(contours):
        area_px = cv2.contourArea(c)
        if area_px < 200:
            continue
        x, y, w, h = cv2.boundingRect(c)
        eps = 0.01 * cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, eps, True)
        poly = [[int(p[0][0] * scale_x), int(p[0][1] * scale_y)] for p in approx]
        rooms.append({
            "id": "room_%d" % idx,
            "bbox": [int(x * scale_x), int(y * scale_y), int(w * scale_x), int(h * scale_y)],
            "area_px": int(area_px * scale_x * scale_y),
            "centroid": [int((x + w / 2) * scale_x), int((y + h / 2) * scale_y)],
            "polygon": poly,
            "point_count": int(len(c)),
        })
    return rooms


def _rooms_cv(img):
    """Classical CV fallback: detect enclosed regions bounded by dark walls."""
    if cv2 is None:
        return []
    # cap size for performance
    h0, w0 = img.shape[:2]
    scale = 1.0
    max_dim = 1024
    if max(h0, w0) > max_dim:
        scale = max_dim / float(max(h0, w0))
        img = cv2.resize(img, (int(w0 * scale), int(h0 * scale)), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Otsu: walls are dark strokes
    _, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    kernel = np.ones((3, 3), np.uint8)
    walls = cv2.dilate(bw, kernel, iterations=2)
    walls = cv2.morphologyEx(walls, cv2.MORPH_CLOSE, kernel, iterations=2)
    free = cv2.bitwise_not(walls)
    fh, fw = free.shape
    min_area = fh * fw * 0.005
    num, labels, stats, centroids = cv2.connectedComponentsWithStats(free, 8)
    rooms = []
    idx = 0
    inv_scale = 1.0 / scale if scale != 1.0 else 1.0
    for i in range(1, num):
        x, y, ww, hh, area = stats[i]
        if area < min_area:
            continue
        comp = (labels == i).astype(np.uint8)
        if comp[0, :].any() or comp[-1, :].any() or comp[:, 0].any() or comp[:, -1].any():
            continue
        contours, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            continue
        c = max(contours, key=cv2.contourArea)
        eps = 0.01 * cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, eps, True)
        poly = [[int(p[0][0] * inv_scale), int(p[0][1] * inv_scale)] for p in approx]
        rooms.append({
            "id": "room_%d" % idx,
            "bbox": [int(x * inv_scale), int(y * inv_scale), int(ww * inv_scale), int(hh * inv_scale)],
            "area_px": int(area * inv_scale * inv_scale),
            "centroid": [int(centroids[i][0] * inv_scale), int(centroids[i][1] * inv_scale)],
            "polygon": poly,
            "point_count": int(len(c)),
        })
        idx += 1
    return rooms


_CACHE = {}
_CACHE_MAX = 16

def run_inference(image_bytes):
    key = hash(image_bytes)
    if key in _CACHE:
        return _CACHE[key]
    if cv2 is None:
        raise RuntimeError("opencv (cv2) is required")
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not decode image")
    orig_h, orig_w = img.shape[:2]
    inp, ow, oh = preprocess(img, 512)
    sess = get_session()
    inputs = {sess.get_inputs()[0].name: inp}
    outs = sess.run(None, inputs)
    # outs[0] semantic_logits (1,7,512,512), outs[1] topology_logits
    sem = outs[0][0]  # (7,512,512)
    mask = np.argmax(sem, axis=0).astype(np.uint8)  # (512,512)

    rooms = _rooms_from_model_mask(mask, orig_w, orig_h)
    method = "onnx"
    if not rooms:
        rooms = _rooms_cv(img)
        method = "cv_fallback"

    # class distribution
    unique, counts = np.unique(mask, return_counts=True)
    class_pixels = {CLASS_NAMES.get(int(u), str(int(u))): int(c) for u, c in zip(unique, counts)}

    result = {
        "image_size": [orig_w, orig_h],
        "model_input": [512, 512],
        "room_count": len(rooms),
        "rooms": rooms,
        "class_pixels": class_pixels,
        "detection_method": method,
    }
    if len(_CACHE) >= _CACHE_MAX:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[key] = result
    return result
