# Application architecture

`studio.py` is the Tk desktop shell and session controller. Essential, Professional and Technical modes filter the same navigation and session state. Tasks execute in a worker thread; results return through a queue to the UI thread.

- `audit.py`: synthetic benchmarking and fixed-score retrospective aggregate audit.
- `learning.py`: independently authored educational experiments and repeated synthetic runs.
- `perception.py`: synthetic road-symbol classification and held-out transformation tests.
- `inspection.py`: bounded CSV heuristics, notebook structure, model hashes and basic safetensors metadata, atomic JSON export and final hash comparison.
- `web/`: secondary static synthetic demonstration.
- `tests/`: unit and actual Linux desktop integration checks.

No imported notebook execution, pickled model loading, real-person prediction endpoints, remote calls, or vehicle control. Model file inspection does not verify authorship or licenses and does not load weights. Project snapshots persist explicit aggregate session evidence to a local SQLite database via projects.py; the database is not encrypted. evidence_assistant.py provides deterministic summaries and an opt-in local Ollama adapter restricted to synthetic numeric metrics. No model runtime or private data upload is bundled. Read-only CNN, localization and synthetic sensor tasks have cooperative cancellation checkpoints; write/export tasks are not cancellable. Normal window close refuses while a task is running. Future modules must retain shared evidence contracts, bounded resource handling, explicit data provenance and no individual decision automation.

- `vehicle_lab.py`: deterministic synthetic annotated scene fixtures, crop classification, robustness and aggregate evidence. PIL used for local generation and preview; no external imagery loaded by this lab.
- `privacy_lab.py`: bounded schema, count-only minimization, notebook copy, PNG transformation and exclusive verified output. Transformed artifacts are saved outside repository through the desktop review dialogs. `scans` holds only aggregate reports and synthetic benchmark data for existing SQLite snapshots.

- `localization_lab.py`: full-frame synthetic color-component localization, single-class AP and CPU timing.
- `advanced_vision.py`: learned NumPy and optional PyTorch crop CNN; calibration and abstention.
- `traffic_datasets.py`: bounded local benchmark-format annotation validation and split-integrity evidence.
- `sensor_research.py`: toy geometric range simulation and fusion.
- `media_privacy.py`, `local_ocr.py`: verified PCM mute and optional local OCR/QR aggregate inspection.
- `ui_state.py`: atomic local theme preference and bounded structured diagnostic rotation. No raw file paths, private records or model prompts are intended in events.
- `build_portable.py`: unsigned host-native build and executable checks, with optional Python ML runtimes excluded.
