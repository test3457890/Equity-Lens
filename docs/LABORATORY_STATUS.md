# v0.6 alpha laboratory implementation

The first integrated Vehicle Perception and Privacy laboratories are part of the same Tk application, research session, local snapshots and aggregate export. No private course data or third-party model weights are bundled.

## Vehicle perception
- Synthetic road-scene generator (192×128 RGB) with deterministic split IDs, annotation boxes, class ground truth and split pixel/annotation hashes.
- Disjoint seeded training (360), validation (90) and held-out test (150) scenes. Logistic regression and an MLP classify annotated crops; they do not find objects or control a vehicle. Validation selects an abstention threshold with target coverage; held-out evaluation reports accuracy, macro F1, per-class precision/recall, confusion matrices, Wilson accuracy intervals and accepted coverage/accuracy.
- Ten conditions: clean, low light, fog, glare, motion blur, rain, occlusion, low resolution, JPEG compression and a synthetic marker redaction. The same held-out scenes are used across conditions. Fixed synthetic preview shows the supplied box, truth, model prediction and confidence (uncalibrated).
- V1 implemented in synthetic form, V2 partial (no CNN or licensed external dataset), V4 partial (single severity per condition), V7 partial (redaction outside sign crop only). V3 object detection, V5 CARLA, V6 runtime benchmarking remain planned.

## Privacy laboratory
- Schema checks use bounded CSV input, missing/numeric/text/mixed counts, duplicate rows and heuristic pattern/header findings. Reports omit source names and values.
- Explicit numeric column allowlist generates count-only aggregate results for columns with at least 25 nonmissing finite numbers and no known sensitive header/pattern/text findings. This is not anonymization.
- Notebook copy strips metadata and outputs without running code; code and markdown remain and must be reviewed.
- Bounded single-frame JPEG/PNG input can be flattened to RGB PNG with optional explicit manual opaque rectangles. Output is a new file, checked for exact decoded pixels and absence of ancillary PNG chunks; hard-link publication fails closed if unsupported. No auto OCR, QR, faces, plates or other object detection. Unselected pixels may contain sensitive content.
- Eight synthetic test strings and one image fixture provide known-answer checks, not representative sensitivity/specificity. Privacy utility experiment removes a marker outside the annotated crop, not within real sensitive objects.
- P1 implemented in bounded CSV form, P2 count-only partial, P3 notebook partial, P4 manual image partial, P5–P7 limited synthetic and verified output implementation. Broader policy and media support remain planned.

## Evidence boundary
No raw images, rows, original notebooks, secret strings, file paths or model weights in normal aggregate exports. Model confidence is not calibrated. No actual road footage, object detection, vehicle control or safety certification. Never claim that a scanner, count threshold, redaction or hash guarantees privacy. Local files and project storage are not encrypted. External data, simulator, OCR models and real model runtimes require separate license/privacy/security review and testing.

Automated tests cover split manifests, per-condition sample totals, known-answer privacy tests, malformed/blocked selection, no overwrite, notebook metadata removal, decoded image verification and desktop session persistence. Consult current CI results before relying on new code. Physical Windows/macOS GUI, signed installers and official release remain separate gates.
