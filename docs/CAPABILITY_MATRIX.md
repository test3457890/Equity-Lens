# v0.6.0-alpha capability and validation matrix

| Capability | Evidence | Boundary |
|---|---|---|
| Three workspaces | Linux desktop integration | Native Windows/macOS GUI not tested |
| Synthetic model audit | Unit tests, repeatable benchmark | No real-world fairness proof |
| Historical CSV audit | Fixture tests and independent published-source aggregate calculation | Exact-source Python replay passed; retrospective existing-score audit only |
| Six educational labs | Unit and desktop tests | Independent synthetic/toy exercises |
| Road-symbol lab | Synthetic held-out test | No actual vehicle perception |
| Dataset inspector | Fixture tests, desktop view | Heuristic, not a privacy certification |
| Notebook inspector | Fixture tests, desktop view | Structure only, never executes code |
| Model file inspection | Fixture tests, desktop view | Hash/basic extents, no inference |
| Aggregate JSON export | Unit and desktop tests | Byte integrity, not anonymity or signature |
| Project persistence | SQLite aggregate snapshots with integrity checks | Local unencrypted storage, not a secure vault |
| Evidence assistant | Deterministic explainer and mock-tested optional Ollama adapter | Real local model not verified; synthetic numeric payload only |
| Source packaging | CI ZIP and SHA-256 | Unsigned source only, not an installer or official release |

v0.4 test evidence: [run 46277338230](https://github.com/test3457890/Equity-Lens/actions/runs/46277338230). An earlier successful v0.3 run is [46276878563](https://github.com/test3457890/Equity-Lens/actions/runs/46276878563). Passing tests do not establish production safety, model fairness or privacy.

| Vehicle scene crop classification | Synthetic benchmarks and GUI integration tests | Ground truth crops, no localization or real imagery |
| Privacy schema/minimization | Bounded fixture tests | Count-only; not anonymous |
| Notebook copy / opaque PNG export | New-file, known-answer and byte/pixel checks | Source text/unselected pixels may remain private |
| Cross-lab utility | Synthetic marker outside sign crop | Not representative of arbitrary redaction |

## v0.7 development increments

| Capability | Evidence | Boundary |
|---|---|---|
| Full-frame synthetic localization | PR #4 | Color heuristic, single sign class |
| Robustness severity and CPU timing | PR #4 | Pixel blend, CPU only |
| Backup and PCM WAV mute | PR #5 | Trusted private backups, manual intervals |
| Trained CNN, calibration, optional PyTorch | PR #6 and actual Linux runtime CI | Annotated synthetic crops |
| Tesseract OCR / OpenCV QR | PR #6 actual Linux runtime tests | Count-only OCR, QR geometry only |
| GTSRB/GTSDB-format inspection | PR #7 fixture tests | No actual external benchmark execution |
| Synthetic sensor research | PR #7 fixture and desktop tests | Ideal range analogues, no CARLA |
| Themes, rotating logs, cancellation | Desktop reliability development | Pending latest CI; three read-only benchmark types |
| Portable packaging and SBOM/audit | Desktop reliability workflow | Pending build results, no signing or full security certification |
