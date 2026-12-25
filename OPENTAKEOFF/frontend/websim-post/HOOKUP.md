# Websim Post Apps — Hookup Guide

Use these self-contained HTML files in Websim.ai. Each app receives a `postMessage` from OpenTakeoff Pro and sends a structured response back.

## Files

- `client-portal.html` — client approval portal.
- `synthetic-lidar-generator.html` — synthetic LiDAR generator.
- `permit-portal.html` — municipal permit simulator.

## Live Websim sites

- Synthetic LiDAR Forge (live): https://websim.com/@ou812/lidar-forge
- Alternate host: https://lidar-forge.on.websim.com
- Permit Review (live): https://websim.com/@ou812/permit-review
- Department of Building Safety (live): https://DepartmentofBuildingSafety.on.websim.com
- Client Approval Portal (live): https://websim.com/@ou812/client-portal
- Forma AR (live): https://websim.com/@ou812/forma-ar
- Lidar Forge (live): https://websim.com/@ou812/lidar-forge
- AR/VR Viewer (live): https://ar-vr.on.websim.com
- Build Review (live): https://youngconstruction.on.websim.com
- Permit Review alt host: https://permit-review.on.websim.com

## Page links

- Synthetic LiDAR Generator page: `frontend/pages/point-cloud-forge.html` (or `pages/model.html` for inference).
- Websim API Manager page: `frontend/pages/websim-api-manager.html`.
- Client Approval page: `frontend/pages/client-approval.html`.
- Permit Review page: `frontend/pages/permit-review.html`.

## Hookup steps

1. Open a live Websim site above, or paste one HTML file into a new simulation.
2. Copy the generated Websim URL.
3. Embed it in OpenTakeoff Pro with an iframe:

```js
const iframe = document.createElement('iframe');
iframe.src = 'https://websim.com/@ou812/lidar-forge';
iframe.className = 'w-full h-[600px] rounded-lg border border-dark-outline-variant';
document.getElementById('websim-container').appendChild(iframe);

function sendToWebsim(type, payload) {
  iframe.contentWindow.postMessage({ type, payload }, '*');
}

window.addEventListener('message', (event) => {
  if (event.data.type === 'CLIENT_RESPONSE') {
    console.log('Client response:', event.data.payload);
  }
  if (event.data.type === 'SYNTHETIC_READY') {
    console.log('Synthetic asset ready:', event.data.payload.url);
  }
  if (event.data.type === 'PERMIT_REVIEW_COMPLETE') {
    console.log('Permit review result:', event.data.payload);
  }
});
```

## Message contracts

- Client Portal:
  - Send: `{ type: 'LOAD_BOQ', payload: { project_name, total_cost, total_elements, materials } }`
  - Receive: `{ type: 'CLIENT_RESPONSE', action, timestamp, project, comment, files }`
- Send (to portal): `{ type: 'LOAD_PRODUCT_FILES', payload: { files: [{ name, url, type }] } }`
- Send (from portal): `{ type: 'CLIENT_FILES_LOADED', payload: { project, count } }`
- Send (from portal): `{ type: 'REQUEST_PRODUCT_FILES', payload: { project } }`
- Synthetic Generator:
  - Send: `{ type: 'GENERATE_SYNTHETIC', payload: { type, clashes, noise } }`
  - Receive: `{ type: 'SYNTHETIC_READY', payload: { url, meta } }`
- Permit Portal:
  - Send: `{ type: 'RFI_PERMIT_APPLICATION', payload: { id, project, type, description } }`
  - Receive: `{ type: 'PERMIT_REVIEW_COMPLETE', payload: { id, status, violations, timestamp } }`
## Additional permit messages

- Send (from portal): `{ type: 'PERMIT_APPLICATION_SUBMITTED', payload: application }`
- Send (from portal): `{ type: 'PERMIT_PULLED', payload: { id, permitNumber, files, timestamp } }`
- Send (from portal): `{ type: 'INSPECTION_REQUESTED', payload: { id, timestamp } }`
- Send (to portal): `{ type: 'LOAD_PLANS', payload: { files: [{ name, url, type }] } }`
- Send (to portal): `{ type: 'LOAD_PRODUCT_FILES', payload: { files: [{ name, url, type }] } }`
- Send (to portal): `{ type: 'PRODUCT_FILES', payload: { files: [{ name, url, type }] } }`
- Send (from portal): `{ type: 'PERMIT_PLANS_LOADED', payload: { id, count } }`
- Send (from portal): `{ type: 'REQUEST_PRODUCT_FILES', payload: { id } }`

## Product files / plans

Use the OpenTakeoff Pro API to upload plans and attach them to a permit:

- `POST /permit/plans/upload?permit_id=ID` (multipart file) -> `{ filename, saved_path, permit_id }`
- `POST /permit/attach` with `{ id, file: { name, url, type } }`
- `POST /permit/submit` with `{ application: { ..., files: [{ name, url, type }] } }`

Then push the resulting file list to the portal with `LOAD_PLANS` so the reviewer can open the product files.
