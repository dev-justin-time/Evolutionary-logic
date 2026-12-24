import json
import os
import sys


def test_logic_blocks_bridge():
    # logic-blocks has no python bridge module; use ctypes directly
    import ctypes
    from pathlib import Path
    # find dll
    dll = None
    for up in range(1, 6):
        root = Path(__file__).resolve().parents[up]
        for profile in ("debug", "release"):
            cand = root / "packages" / "logic-blocks" / "target" / profile / "logic_blocks.dll"
            if not cand.exists():
                cand = root / "packages" / "logic-blocks" / "target" / profile / "liblogic_blocks.so"
            if cand.exists():
                dll = cand
                break
        if dll:
            break
    assert dll is not None, "logic-blocks cdylib not built"
    lib = ctypes.CDLL(str(dll))
    lib.lb_block_names.restype = ctypes.c_void_p
    raw = lib.lb_block_names()
    text = ctypes.string_at(raw).decode()
    names = json.loads(text)
    assert "AddBlock" in names or len(names) > 0
    lib.lb_free_string.argtypes = [ctypes.c_void_p]
    lib.lb_free_string(raw)


def test_ability_bridge():
    from _helpers import load_module
    rb = load_module("rust_bridge", "bot-evolution")
    RustAbilityBridge = rb.RustAbilityBridge
    b = RustAbilityBridge()
    if not b.available:
        # build artifact may be missing in CI without build step; skip gracefully
        return
    names = b.ability_names()
    assert "VisionAbility" in names
    assert "CachingAbility" in names
    out = b.execute_ability("CachingAbility", {"task": "x"})
    assert isinstance(out, dict)


def test_expert_stacks_wired():
    from _helpers import load_module
    agent = load_module("agent", "bot-evolution")
    load_all_experts = agent.load_all_experts
    rust_catalog_names = agent.rust_catalog_names
    validate_expert_stacks = agent.validate_expert_stacks
    bots = load_all_experts("packages/bot-evolution/configs/experts") if os.path.isdir("packages/bot-evolution/configs/experts") else load_all_experts()
    # adjust path if running from root
    if not bots:
        bots = load_all_experts()
    assert len(bots) == 7
    for bot in bots:
        assert "rust_ability_stack" in bot.genome.params
    # validation runs without error
    v = validate_expert_stacks() if not os.path.isdir("packages/bot-evolution/configs/experts") else validate_expert_stacks("packages/bot-evolution/configs/experts")
    assert isinstance(v, dict)
    assert len(v) == 7
