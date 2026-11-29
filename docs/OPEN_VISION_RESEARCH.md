# Open computer vision research

The existing scikit-learn classifiers and color-component localization remain available. The new CNN learns eight 3x3 filters and a dense head from synthetic crops, with ReLU and average pooling. Default NumPy CPU backend; optional PyTorch CPU backend trains a similar architecture from scratch. No downloaded weights, training datasets or unsafe model files. Neither CNN localizes objects. No physical vehicle or person identification use.

The experiment uses 180 training, 60 validation and 90 held-out synthetic scenes. Temperature selected by validation NLL; abstention threshold chosen from validation coverage. Report ECE (ten equal-width confidence bins), multiclass Brier score, NLL, class metrics, coverage and accuracy across existing controlled conditions. OOD fixtures are blank, white and random-noise images, not representative external unknown objects.

## Optional runtimes and licensing

| Component | Code license | Status |
| --- | --- | --- |
| NumPy | BSD-3-Clause | Existing dependency |
| scikit-learn | BSD-3-Clause | Existing dependency |
| PyTorch | BSD-style | Optional CPU runtime, CI candidate 2.12.1 |
| TorchVision | BSD-3-Clause | Evaluated, not integrated |
| OpenCV 4.x | Apache-2.0 | Optional QR geometry, CI candidate headless 4.13.0.92 |
| Tesseract | Apache-2.0 | Optional locally installed English OCR |

Official sources: https://pytorch.org/get-started/previous-versions/ ; https://github.com/pytorch/vision ; https://opencv.org/license/ ; https://tesseract-ocr.github.io/tessdoc/ ; https://scikit-learn.org/ . Review individual distribution notices, transitive components, trained language data and model/data licenses separately before redistribution. No model or dataset distribution approved. Optional packages are not part of normal requirements or automatically installed by the application. The separate CI workflow exercises Linux CPU runtimes on synthetic fixtures only.

OCR accepts bounded decoded single-frame PNG/JPEG, passes re-encoded pixels to the locally installed Tesseract executable through stdin, and returns only aggregate regex counts (email/SSN/credential patterns, telephone patterns) and character count. Transient OCR text stays in memory; not stored in project evidence. No coordinates or automatic redaction. QR adapter detects geometry, not decoded payload, never follows URLs. These are not comprehensive scanners or privacy guarantees. Use a trusted installed executable and reviewed language data; the subprocess is not an OS sandbox.

Remaining: licensed external traffic datasets, true learned detection, segmentation, depth, real OOD and calibration experiments, CARLA, GPU, richer OCR findings, multimedia video and subtitles, security/SBOM review, screenshots publication, native packaging and owner license decision. CI results must be inspected before merging. Physical hardware and real local Ollama remain unverified.

Security follow-up: actual prior PyTorch 2.12.1 runtime tests are historical. An optional dependency audit discovered a published-version advisory and a vulnerable setuptools dependency constraint. The release-staging workflow tests the candidate CPU PyTorch 2.13.0 with explicit patched packaging-tool constraints; do not claim success before its CI passes.
