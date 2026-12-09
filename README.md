# Equity Lens Studio

Independent, offline-first AI research, algorithm validation, fairness auditing and educational machine learning. Inspired by a July 2020 Inspirit AI Scholars group project on criminal justice. Not affiliated with or endorsed by Inspirit AI, Ballin Electric or any other institution.

Development preview v0.7.0-alpha (unreleased; CI artifacts are not a public release). Research and education only; not for operational criminal justice decisions, individual risk scores, vehicle control, or automated high-impact decisions.

## Application screenshots

Actual v0.4 desktop captures from the Linux virtual-display integration test, using synthetic and fixture data. Current captures, including CNN and synthetic sensor research, are available in the [reviewed privacy capture](https://github.com/test3457890/Equity-Lens/actions/runs/46285673886) and [box-refinement capture](https://github.com/test3457890/Equity-Lens/actions/runs/46285796266). These are not mockups or physical Windows/macOS validation.

![Professional workspace](screenshots/01-professional-overview.png)

[Essential](screenshots/02-essential.png) | [Technical](screenshots/03-technical.png) | [Group audit](screenshots/04-group-audit.png) | [Thresholds](screenshots/05-threshold-explorer.png) | [Stability](screenshots/06-stability.png) | [Archive](screenshots/07-archive.png)

[Dataset inspector](screenshots/08-dataset-inspector.png) | [Notebook inspector](screenshots/09-notebook-inspector.png) | [Model library](screenshots/10-model-library.png) | [Road-symbol lab](screenshots/11-road-symbols.png)

[All screenshots and capture provenance](screenshots/) · [Screenshot verification](docs/SCREENSHOTS.md)

## Run locally

Requires Python 3.12 with Tk. On Windows run `setup-windows.cmd`, then `launch-windows.cmd`. On Linux install Tk if needed; on macOS use a Python distribution with Tk.

```sh
python -m venv .venv
# Activate the environment for your OS.
python -m pip install -r requirements.txt
python studio.py
```

The original synthetic browser demonstration is available at [web/index.html](web/index.html). Run `python audit.py` to regenerate it. It is a secondary demonstration, not the complete desktop interface. No accounts or telemetry; dependency installation requires access to the package source.

## Update a Windows source checkout

For a Windows Git checkout, close Equity Lens before applying an update. Run `setup-windows.cmd` again if the Python dependencies changed, then use `launch-windows.cmd`. Keep your local virtual environment and project exports in place.

From a Git clone, check the official `main` branch or apply a fast-forward update with these commands.

```powershell
powershell -NoProfile -ExecutionPolicy RemoteSigned -File scripts/update-source.ps1
powershell -NoProfile -ExecutionPolicy RemoteSigned -File scripts/update-source.ps1 -Apply
```

For a previously downloaded ZIP, use a fresh source copy and keep your local exports and configuration separately.

## Implemented research modules

| Area | Capability |
|---|---|
| Workspaces | Essential, Professional and Technical share research state |
| Fairness | Synthetic logistic regression / random forest, proxy-reduced experiment, aggregate group metrics, Wilson intervals, threshold exploration |
| Historical audit | Retrospective analysis of existing COMPAS scores, using allowlisted fields; independent aggregate calculation and exact-source Python replay verified |
| Learning | Six independently written Python, regression, classification, sentiment, neural-pattern and robustness labs |
| Road-symbol lab | Abstract synthetic shapes under light, noise and occlusion transformations |
| Vehicle Perception Lab | Reproducible synthetic road scenes, annotated sign crops, logistic and neural classifier comparisons across ten conditions, confidence and abstention. Additional full-frame synthetic color-component localization, trainable CNNs and calibration, and toy synthetic range-sensor fusion. Learned full-frame multiclass detection, semantic segmentation and held-out synthetic box regression comparison are implemented. No verified external road benchmark. |
| Privacy Laboratory | CSV schema and duplicate inspection, count-only numeric minimization, joint numeric generalization and small-group disclosure comparison, notebook output/metadata removal, manual opaque PNG redaction and verified new copies, synthetic leakage/utility exercises. Optional local OCR counts, transient reviewable OCR regions, mouse selection, source-pixel fingerprint verification, QR geometry and reviewed PCM WAV muting; no privacy guarantee. |
| Privacy | Bounded CSV missingness and heuristic sensitive-header/value-pattern counts; no raw values or headers retained in results |
| Model library | Local ONNX file hashes and basic safetensors extent checks; no model loading or inference |
| Notebook inspector | Structural counts only; never executes imported code |
| Evidence | Session aggregate JSON written atomically, reopened and hash-verified |
| Project history | Explicit local SQLite snapshots, integrity-checked restore/delete and bounded private backup/import |
| Evidence assistant | Deterministic aggregate explanation and optional local model discovery and mock-tested Ollama adapter for synthetic metrics |

## Synthetic research result

In the reproducible seed-42 demonstration, the largest measured group error-rate disparity decreased from 14.9 to 4.3 percentage points compared with baseline logistic regression; accuracy decreased from 71.7% to 67.6%. These are simulated results, not evidence of improved fairness on actual cases. See [research update](docs/RESEARCH_UPDATE.md).

## Foundation and laboratory implementation

[Development increment: synthetic localization, severity sweeps and privacy utility](docs/LOCALIZATION_DEVELOPMENT.md). See pull request checks for verification status; this is not a new release.

[Laboratory status and validation (v0.6 baseline)](docs/LABORATORY_STATUS.md) · [Infrastructure](docs/RESEARCH_INFRASTRUCTURE.md) · [Open vision research](docs/OPEN_VISION_RESEARCH.md) · [Dataset and sensor research](docs/DATASET_SENSOR_RESEARCH.md) · [Desktop and distribution development](docs/DESKTOP_RELIABILITY.md)


[Historical validation](docs/HISTORICAL_VALIDATION.md) · [Platform validation and distribution](docs/PLATFORM_VALIDATION.md) · [Vehicle Perception Laboratory](docs/VEHICLE_PERCEPTION_LAB_PLAN.md) · [Privacy Laboratory](docs/PRIVACY_LAB_PLAN.md)

Source ZIP and checksum are produced by the successful CI package job. Download the `equity-lens-source-0.7.0-alpha` (when current CI succeeds) artifact from the [Actions page](https://github.com/test3457890/Equity-Lens/actions). No signed installer or official GitHub release yet. Real local Ollama model execution remains unverified.

## Documentation

[Historical research](docs/RESEARCH_HISTORY.md) · [Updated research report](docs/RESEARCH_UPDATE.md) · [Presentation outline](docs/RESEARCH_PRESENTATION.md) · [Learning labs](docs/LEARNING_LABS.md) · [Data sources](docs/DATA_SOURCES.md)

[Design language](docs/DESIGN.md) · [Architecture](docs/ARCHITECTURE.md) · [Capability matrix](docs/CAPABILITY_MATRIX.md) · [Roadmap](docs/ROADMAP.md) · [Publication review](docs/PUBLICATION.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

## Validation

```sh
python -m pip install pytest
python -m pytest -q
```

GitHub Actions runs unit tests on Ubuntu, Windows and macOS and exercises the Linux desktop under Xvfb, including real screenshots. See the [current workflow results](https://github.com/test3457890/Equity-Lens/actions). Physical Windows/macOS GUI runtime testing, comprehensive accessibility and signed installers remain outstanding. Portable-package and dependency-audit CI gates are separate from unit tests; consult the current run before using an artifact.

Original private notebooks, group presentations, student names, correspondence and datasets are not distributed. The 2020 classroom results remain archival; the separate existing-score historical audit has been reproduced against the pinned source. License selection and third-party review are pending; do not infer redistribution rights from public visibility.

[Development handoff and release gates](docs/RELEASE_HANDOFF.md) · [Box refinement](docs/BOX_REFINEMENT.md) · [Reviewed privacy regions](docs/PRIVACY_REGION_REVIEW.md)
