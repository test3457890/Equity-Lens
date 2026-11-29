# Application architecture

`studio.py` is the Tk desktop shell and session controller. Essential, Professional and Technical modes filter the same navigation and session state. Tasks execute in a worker thread; results return through a queue to the UI thread.

- `audit.py`: synthetic benchmarking and fixed-score retrospective aggregate audit.
- `learning.py`: independently authored educational experiments and repeated synthetic runs.
- `perception.py`: synthetic road-symbol classification and held-out transformation tests.
- `inspection.py`: bounded CSV heuristics, notebook structure, model hashes and basic safetensors metadata, atomic JSON export and final hash comparison.
- `web/`: secondary static synthetic demonstration.
- `tests/`: unit and actual Linux desktop integration checks.

No imported notebook execution, pickled model loading, real-person prediction endpoints, remote calls, or vehicle control. Model file inspection does not verify authorship or licenses and does not load weights. Project snapshots persist explicit aggregate session evidence to a local SQLite database via projects.py; the database is not encrypted. evidence_assistant.py provides deterministic summaries and an opt-in local Ollama adapter restricted to synthetic numeric metrics. No model runtime or private data upload is bundled. A worker cannot yet be cancelled from the toolbar; exiting terminates the session. Future modules must retain shared evidence contracts, bounded resource handling, explicit data provenance and no individual decision automation.

- `vehicle_lab.py`: deterministic synthetic annotated scene fixtures, crop classification, robustness and aggregate evidence. PIL used for local generation and preview; no external imagery loaded by this lab.
- `privacy_lab.py`: bounded schema, count-only minimization, notebook copy, PNG transformation and exclusive verified output. Transformed artifacts are saved outside repository through the desktop review dialogs. `scans` holds only aggregate reports and synthetic benchmark data for existing SQLite snapshots.
