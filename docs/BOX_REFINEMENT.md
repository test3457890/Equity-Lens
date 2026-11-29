# Learned box refinement comparison (development)

Original fixed-window detector and benchmark remain unchanged. New experiment uses a predeclared seed (20261129), translated synthetic scenes, shared classifier, per-class Ridge regression on positive training proposals, bounded box offsets, and a small fixed NMS grid selected by validation AP75. Both variants choose operating confidence on validation macro F1. The test split is generated and evaluated after decisions are fixed. Report both variants, including regressions, on the same held-out synthetic scenes. AP uses the original .25 candidate floor and is not COCO AP. CPU latency includes both candidate paths, not isolated inference. No new dependency, external data, downloaded weights, real-road validation or safety claim. Actual benchmark results pending CI; do not tune against the test split.

## Verified evidence

[Linux desktop CI](https://github.com/test3457890/Equity-Lens/actions/runs/46285796266) reported mAP50 0.8058933873 versus 0.9942504409, mAP75 0.2180127267 versus 0.8651499118, FP 128 versus 24 and FN 2 versus 0. No further tuning was performed against this held-out split. PR 11 merged after validation. Results are not transferable to real roads.
