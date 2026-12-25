# High-Value Improvements — OpenTakeoff Pro

Date: December 24, 2026

## 1. Make the ONNX floorplan model useful
- Retrain or replace the model so it detects rooms on real blueprint images.
- Until then, document the classical-CV fallback accuracy and confidence.

## 2. Wire unused API methods into feature pages
- 66 of 79 frontend API methods are unused.
- Connect each method to a page action or remove it.

## 3. Persist in-memory package state
- bot-evolution, swarm-coordination, and feedback-loop keep state in memory.
- Write their state to SQLite or a shared database.

## 4. Replace placeholder returns
- Many package functions return None or placeholders.
- Return real results or raise NotImplementedError.

## 5. Serve PDF pages as images for analysis
- Render PDF pages to images before floorplan analysis.
- This lets the docs-folder PDFs drive real room detection.

## 6. Add end-to-end browser tests
- No automated UI tests exist.
- Add Playwright tests for upload, docs picker, and floorplan analyze.

## 7. Build and test the Docker image
- The Docker image was not built or run.
- Add a CI step that builds and runs it.

## 8. Provision HTTPS certificates
- nginx has an HTTPS block but no certificates.
- Add certificate setup steps to deployment docs.

## 9. Add distributed rate limiting
- Current rate limiter is per process.
- Use Redis or a shared store for multi-instance setups.

## 10. Add caching for repeated inference
- Cache floorplan results by file hash.
- Avoid re-running ONNX or CV on the same file.

## 11. Add virus scanning and content checks for uploads
- Current checks cover size and type only.
- Add malware scanning and content validation.

## 12. Add Prometheus metrics and tracing
- /metrics exists but is basic.
- Add request tracing and alerting rules.

## 13. Complete the conversion to full sidebar layout
- boq.html and estimate.html use top nav only.
- Convert them to the standard sidebar layout.

## 14. Add payment provider integration
- Billing endpoints exist but no real provider.
- Integrate a payment provider for purchases.

## 15. Install ifcopenshell for real IFC compile
- /bim/compile-ifc is a stub.
- Install ifcopenshell to generate real IFC files.
