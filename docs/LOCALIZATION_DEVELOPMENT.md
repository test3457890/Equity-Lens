# Localization and privacy utility development increment

Development branch based on v0.6.0-alpha. No release or cross-platform verification is implied by this document.

## Implemented in source
- Full-frame RGB color segmentation and four-connected components. The detector does not receive the supplied ground-truth box. It predicts a single synthetic sign class, not sign subclasses, vehicles, obstacles, or real-world objects.
- Thirty held-out authored sign scenes plus six independently generated negative frames (three deliberate color distractors). Fixed seed, no tuning or training in the benchmark. Ground-truth sign boxes are used only for scoring and controlled occlusion generation. Negative frames are unchanged in the target-occlusion condition.
- One-to-one matching; precision, recall, F1, mean matched IoU, single-class AP50 and AP75. AP uses an all-point precision envelope. Scores are heuristic component sizes, not probabilities or calibrated confidence. AP is not multi-class mAP.
- Matched robustness sweep at three levels, clean baseline and synthetic marker redaction. Existing transformations are blended with the original to control pixel strength; noise and overexposure use explicit strengths. These levels are not physically calibrated weather or sensor models.
- CPU p50/p95 per-frame detector latency and sequential throughput; excludes transformation, rendering and file IO. No GPU or memory measurement. Platform labels are descriptive, not hardware compatibility certification.
- Desktop Professional and Technical workspace view: selectable condition/severity, paired ground-truth and prediction previews, sortable aggregate table. Uses the existing worker, inspection evidence, JSON export and snapshot services.
- Privacy fixture pixel quality and selected opaque region residual checks: RGB MSE, PSNR (null if identical), changed pixels, selected pixels not black, and changed pixels outside selection. Cross-lab AP50 change for the synthetic marker only.

## Verification
New unit tests cover full-frame detection, deliberate distractors, duplicates in matching, AP known answers, severity repeatability, benchmark counts and privacy pixel checks. Consult the pull request checks for actual test results. The desktop view and screenshot capture require separate GUI verification.

## Boundaries and blockers
No external datasets or models downloaded; no transfer of reference repository code. No final project license decision. No CNN, general-purpose trained object detection, segmentation, depth estimation, CARLA, GPU inference, OCR, multimedia privacy, automatic redaction, differential privacy, or actual local Ollama execution established by this increment. No safety certification. Existing historical archive and v0.6 release version remain unchanged until release verification. No private data or original course materials included.
