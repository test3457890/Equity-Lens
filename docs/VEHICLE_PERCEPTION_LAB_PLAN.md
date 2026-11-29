# Vehicle Perception Laboratory: proposed build plan

## Purpose and boundary
A desktop research and validation workspace for evaluating offline image and simulated sensor perception under changing conditions. It is not a self-driving system, safety certification, road-test controller, surveillance system or individual identification tool. The v0.4 synthetic symbol classifier is the baseline, not a deployed perception model.

## User experience
Keep Studio's industrial layout: left project tree with datasets, benchmark profiles, model runs and evidence; center image viewer with ground truth and predictions; right inspection pane with confidence, class, failures and provenance; bottom diagnostic/event log. Essential offers guided benchmark runs, Professional exposes comparisons and condition controls, Technical exposes confusion matrices, latency and uncertainty. All share the same experiment engine and evidence records.

## Build phases and acceptance gates

| Phase | Deliverable | Acceptance test |
|---|---|---|
| V1 | Procedural synthetic sign scenes and dataset manifest | Fixed seeds; train/validation/test scene IDs never overlap; ground truth and exact file hashes; no person-level imagery |
| V2 | Traffic sign classification and comparison | Separately licensed, offline dataset adapter; baseline and CNN comparison; per-class precision/recall, macro F1, confusion matrix, confidence and abstention; no unreviewed downloads |
| V3 | Offline bounding-box object detection for simulated vehicles, signs and road obstacles | Synthetic ground truth; precision/recall and mAP at defined IoU thresholds; false negatives by object size and distance; no identification or tracking of people |
| V4 | Environmental robustness | Lighting, glare, blur, fog, rain, occlusion, resolution and compression sweeps with severity levels; matched baseline test set and confidence intervals; fail visibly if evidence is missing |
| V5 | Simulator adapter | Optional CARLA capture/replay of scripted, non-person synthetic scenes; deterministic scenario IDs; camera/depth/segmentation ground truth; no control of physical vehicles |
| V6 | Offline sensor/model benchmark | Compare CPU/GPU inference latency (p50/p95), throughput, memory use, calibration and abstention; validate each runtime separately; no unsupported device readings |
| V7 | Privacy intersection and reporting | Redact test imagery before sharing, verify metadata and export, compare perception utility pre/post privacy edits, publish only licensed synthetic examples and aggregate reports |

## Dataset and model candidates, not approved downloads
- German Traffic Sign Recognition Benchmark: https://benchmark.ini.rub.de/gtsrb_dataset.html (classification; verify dataset-specific terms before use). Avoid near-duplicate sign tracks across splits.
- German Traffic Sign Detection Benchmark: https://benchmark.ini.rub.de/ (detection; terms and scope review required).
- CARLA: https://github.com/carla-simulator/carla (CARLA-specific code MIT and assets CC BY; inspect third-party assets separately and preserve required attribution). Do not require it for basic Studio use.
- BDD100K: https://github.com/bdd100k/bdd100k/blob/master/doc/source/license.rst (code and data have separate terms; future candidate only, road imagery may include people and identifiers; no import until rights/privacy review).
- Start with scikit-learn baselines and optional reviewed ONNX model runtime; no pickle, untrusted notebooks or unsigned executable model plug-ins. Review model weights and data licenses independently.

## Validation requirements
Record dataset/version/hash, split strategy, label set, seed, model/configuration, runtime, hardware, transformation parameters and failure samples where rights allow. Report confidence intervals and denominators, unknown labels and out-of-distribution conditions. Calibrate on validation only. Never tune on the final test set. A benchmark pass is not driving safety, autonomy readiness or regulatory compliance.

## UI deliverables
Image/simulation inspector, condition matrix, model comparison table, confusion matrix, errors gallery, timeline replay (offline), model manifest, privacy export review and evidence report. Actual screenshots only after each feature runs and passes its tests. No physical vehicle controls, camera surveillance, face recognition, license plate lookup or person tracking.

Status v0.6: V1 synthetic scenes/manifests implemented; V2 synthetic crop classification and model comparisons partially implemented (no CNN/external dataset); V4 ten single-severity conditions implemented; V7 synthetic marker utility partial. V3, V5 and V6 remain planned. See [implementation status](LABORATORY_STATUS.md).
