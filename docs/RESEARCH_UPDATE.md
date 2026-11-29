# Equity Lens Studio: independent research update (2026)

## Abstract

The July 2020 Inspirit AI Scholars group investigated the fairness of recidivism prediction. Equity Lens Studio reconstructs its educational themes in an offline research application with a controlled synthetic benchmark, transparent aggregate measurements, reproducibility checks and inspectable evidence. This is not a system for assigning risk scores to individuals.

## Historical record

The original group presentation reported 7,214 data points, logistic regression accuracy of 65–70%, and random forest accuracy of 70.2%. It reported false-positive rates of 15.3% and 33.3%, and false-negative rates of 66.1% and 35.0%, for Caucasian and African-American defendants respectively. These are archival group claims, not independently replicated. They are not directly comparable to the current simulation or the published ProPublica study.

## Current method

The synthetic generator creates 7,214 non-person records with artificial groups, a simulated outcome and group-correlated measurements. Seed 42 gives reproducible stratified 60/20/20 training, validation and test splits. Baselines use logistic regression and random forest. The reduced-feature logistic experiment excludes the deliberately constructed proxy and recorded measurement. A common threshold is selected on validation data with a within-model accuracy tolerance; the test set remains separate for reported performance. Protected group labels are used for aggregate audit, not individual inference. Group error-rate intervals are Wilson intervals; small-denominator groups are suppressed.

| Synthetic model | Accuracy | FPR gap | FNR gap | Maximum error-rate gap |
|---|---:|---:|---:|---:|
| Baseline logistic | 71.7% | 6.5 pp | 14.9 pp | 14.9 pp |
| Baseline forest | 71.0% | 7.9 pp | 11.0 pp | 11.0 pp |
| Proxy-reduced logistic | 67.6% | 4.3 pp | 1.6 pp | 4.3 pp |

Values are rounded from the verified v0.3 synthetic desktop capture. The current v0.4 code retains that synthetic benchmark. Accuracy declines by about 4.1 percentage points compared with baseline logistic regression; maximum group error-rate gap declines by about 10.6 points. The experiment illustrates a trade-off, not an established real-world improvement. Different fairness definitions may conflict.

## Independent laboratories

The original notebook topics inspired separate exercises in data inspection, linear and logistic regression, authored text sentiment classification, synthetic neural image patterns and noise robustness. The road-symbol laboratory adds independent training and held-out abstract shapes and compares clean, low illumination, noise and central occlusion conditions. It is not a vehicle perception or driving-control system.

## Inspection and evidence

The application supports bounded CSV checks, local model-file hashing, basic safetensors extent validation, structural notebook inspection without execution, and verified aggregate JSON export. These checks do not certify privacy, model authenticity, licensing, safety or anonymity. Review exported aggregates before public sharing.

## Reproducibility and limitations

Verified GitHub run [46277338230](https://github.com/test3457890/Equity-Lens/actions/runs/46277338230) passed Windows, macOS and Ubuntu unit jobs and Linux desktop integration for commit eb0fcf5c334db93fab64aeff0414d035aa29f524. The current research does not validate real-world COMPAS fairness, actual driving data, or physical platform GUI behavior. No original worksheets, model weights or private records are distributed.

## Sources and attribution

- Original July 2020 Inspirit AI Scholars group presentation and planning notes (private archive; not republished). Acknowledge collaborators and obtain consent before publishing names or original slides.
- [ProPublica COMPAS analysis repository](https://github.com/propublica/compas-analysis)
- [ProPublica methodology](https://www.propublica.org/article/how-we-analyzed-the-compas-recidivism-algorithm)
- [Equity Lens source and CI](https://github.com/test3457890/Equity-Lens)

Further work: review data provenance and rights, replicate retrospective aggregate results on authorized source data, test calibration and distribution shifts, strengthen privacy controls, validate platform accessibility and document release evidence. Do not use research output to make decisions about people.

## 2026 foundation follow-up

The independent retrospective aggregate audit and Python exact-source replay matched all four confusion-matrix counts for 6,172 filtered records from the published 7,214-record CSV. The observed accuracy of existing scores at the selected threshold was 66.07%. See [historical validation](HISTORICAL_VALIDATION.md) for provenance, rates, limitations and the verified run. These existing-score results are separate from the original classroom results and the synthetic experiments, and do not establish real-world model fairness or operational suitability.

## Modern independent computer-vision research

The 2026 development increments add full-frame synthetic color-component localization (single-class AP50/AP75), matched environmental sweeps, privacy pixel utility and a learned convolutional crop classifier. A separate actual PyTorch CPU run trained from scratch and classified 89 of 90 held-out synthetic sign crops correctly (98.89%); the training and validation sets were separate (180 and 60 scenes). See [verified run](https://github.com/test3457890/Equity-Lens/actions/runs/46283081706) and [methodology](OPEN_VISION_RESEARCH.md). This is not a real traffic-sign benchmark, a learned detector, or evidence of driving safety. Local GTSRB/GTSDB-format inspection was tested with authored PPM fixtures only. Toy range fusion uses ideal aligned rays and simulated errors; it is not physical sensor validation. The original group research and separately reproduced historical COMPAS aggregate remain distinct.

## Learned localization follow-up

A new predeclared seed (20261129) generated disjoint 48/18/30 off-grid synthetic training/validation/test scenes. A shared classifier was paired with per-class Ridge box regression. NMS and operating confidence were chosen on validation; the held-out test compared both variants under the same scenes and AP candidate floor. Linux desktop CI [46285796266](https://github.com/test3457890/Equity-Lens/actions/runs/46285796266) reported:

| Variant | mAP50 | mAP75 | TP | FP | FN |
|---|---:|---:|---:|---:|---:|
| Original fixed windows | 80.59% | 21.80% | 63 | 128 | 2 |
| Learned box regression | 99.43% | 86.51% | 65 | 24 | 0 |

This is synthetic localization, not an external benchmark or COCO mAP. Semantic segmentation is a separate synthetic supervised pixel experiment. The historical classroom work, independent COMPAS replay, synthetic experiments and future external data results are distinct categories. No authorized external traffic evaluation has been completed.
