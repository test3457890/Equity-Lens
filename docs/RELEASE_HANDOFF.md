# Equity Lens Studio 0.7.0-alpha development handoff

This is release staging, not an official release. Main was validated in increments through PRs 10 and 11. Latest combined and release-staging CI must be checked independently. Use Python 3.12 with Tk, create a virtual environment, install requirements.txt and run studio.py. Optional Tesseract (English language data), OpenCV and CPU PyTorch are explicit local installations. No auto-download of weights. Native portable CI archives require extracting the entire directory; no signing or installer is implied.

## Implementation matrix

| Area | Current status | Evidence / exact boundary |
|---|---|---|
| Three workspaces, educational labs, historical aggregate audit | Implemented and CI-verified | Original classroom materials remain private |
| CNN, calibration, abstention, object detection, semantic segmentation | Implemented on synthetic fixtures | No external road images; instance segmentation, depth and broader OOD outstanding |
| Learned box regression | Implemented and verified synthetic comparison | PR 11: 86.51% mAP75 vs 21.80% fixed windows |
| Local traffic datasets | Partial | GTSRB/GTSDB fixture inspection only; external rights, training and held-out evaluation outstanding |
| Sensor research | Partial | Toy aligned range analogues; CARLA integration and Open3D point clouds not implemented |
| Privacy review and PNG | Implemented and verified on fixtures | Manual selection and local OCR proposals; broader detector categories, batch and blur/pixelation outstanding |
| Audio/video | Partial | PCM WAV inspection and manual mute; other codecs, subtitles, speech, video not implemented |
| Dataset privacy | Partial | Schema, count-only minimization, joint numeric binning and small-group comparison (merged PR 13); formal DP and row-level export not implemented |
| Local assistant | Partial | Deterministic explanation and loopback adapter; real Ollama model inference unverified |
| Model library | Partial | Hash and extent checks; verified licensed weights, ONNX inference, GPU missing |
| Performance | Partial | CPU latency; memory, GPU, driver and hardware comparative runs outstanding |
| Persistence and reliability | Partial | Local aggregate snapshots, backups, themes, diagnostic logs; broader migrations/crash recovery/accessibility outstanding |
| Security | Partial | Base pip audit/SBOM, pinned actions; optional audit staged, native binary threat review incomplete |
| Packaging | CI portable build verified | Physical OS tests, macOS dual architecture, installer, signing and public releases outstanding |
| Documentation and history | Partial | Research paper and presentation source outlines updated; no private course documents published |
| Screenshots | Actual CI captures | Current artifacts downloadable; reviewed repository gallery publication outstanding |
| Public distribution | Blocked | No owner-approved original-code license; third-party notices and final validation required |

## Engineering references and licensing

Ballin Electric Validation Suite provides a reference pattern for hardware-specific diagnostics and separating physical and virtual evidence; repository license not declared. AI Photo Defense App declares MIT and separates privacy tools and model licensing. Jarvis has a LICENSE but GitHub does not classify it; do not infer permission. No source copied from any reference. Reuse only independently developed compatible patterns until component licenses are confirmed. PyTorch, OpenCV and Tesseract are optional; their code licenses do not confer dataset or model-weight rights. GTSRB/GTSDB and BDD100K external data, pretrained models, CARLA and other optional candidates are not approved for redistribution. No external data or weights included. Do not describe public visibility as an open-source license.

## Release gates

Review original-code license (owner decision), dependencies and notices, optional and native binary audit, final combined CI, screenshot privacy review, versioned packages and checksums, platform/install limitations, research documentation, and outstanding functionality. No tag or GitHub release is created by this branch. Do not distribute classroom materials, credentials, datasets or model weights. No physical vehicle control, individual scoring, privacy guarantee, autonomous safety certification or official Inspirit AI affiliation.

## Test and maintenance

Run python -m pytest -q. Linux desktop: xvfb-run -a -s "-screen 0 1440x900x24" python tests/desktop_check.py. Portable packaging: install reviewed PyInstaller on the target host, run python build_portable.py and inspect build-info.json, dependency manifest and SHA256SUMS.txt. Check artifact commit and checksum before use. Keep backups private; local SQLite is unencrypted. Use synthetic fixtures for screenshots and reproductions. Report security issues privately. The original detector remains available alongside the refinement experiment. No physical device, licensed model or simulator result may be claimed without actual evidence.

## Optional dependency audit finding

Initial optional audit [46286257292](https://github.com/test3457890/Equity-Lens/actions/runs/46286257292) failed with 17 vulnerability entries (duplicates included) in pip 25.0.1 and setuptools 78.1.0. The report also skipped the exact torch 2.12.1+cpu wheel because the version was not present on PyPI. Upgrade the audited environments to pip 26.2 and setuptools 84.1.0, the highest listed fixed versions, and rerun the full installed-environment scan without suppression. A separate audit of the published torch version supplements but does not eliminate the exact-wheel/native-code coverage gap. No clean optional audit claim until logs and JSON are inspected. Both findings and original failing evidence remain recorded.

Retest [46286485799](https://github.com/test3457890/Equity-Lens/actions/runs/46286485799) showed pip remediation succeeded, but torch 2.12.1+cpu required setuptools<82 and downgraded it to 78.1.0 (five vulnerability entries); a published-version audit identified PYSEC-2025-194 (CVE-2025-3000) in torch 2.12.1 with 2.13.0 listed as fixed. Pin the candidate 2.13.0 CPU runtime with constraints requiring setuptools 84.1.0 and pip 26.2; run pip check, runtime tests and both audit paths. If the constraints cannot resolve, the optional release remains blocked. Exact CPU-wheel advisory matching and native binary audit remain separate limitations.
