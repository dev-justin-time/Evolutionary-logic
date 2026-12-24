# Demos

Demo scripts that exercise OpenTakeoff Pro functions using the PDF files in `../docs/`.

- `demo_upload_pdf.py` - uploads every PDF in docs/ to `/upload` and records page counts.
- `demo_floorplan.py` - renders PDF pages to images and tests `/floorplan/analyze`.
- `demo_storage.py` - instantiates storage modules and creates SQLite database files in `db/`.
- `demo_endpoints.py` - exercises package endpoints via the FastAPI server.
- `demo_all.py` - runs all of the above.

Run with the API server up on `http://localhost:8000` (set `OPENTAKEOFF_API` to override). Database files are written to `db/`; results to `output/`.
"""