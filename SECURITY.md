# Security and privacy

Development research software. Do not provide personal records or confidential production data to the synthetic exercises. Historical audit should use authorized local data only. Keep datasets, notebooks, model weights, credentials and exports out of Git. Never execute imported notebooks or deserialize pickle files. The inspectors are intentionally limited to structural checks and heuristics; neither a hash nor a successful test establishes safety or authenticity.

Report security issues privately through GitHub's private vulnerability reporting feature if enabled, or contact the repository owner through an agreed private channel. Do not post secrets, personal records, or exploit details in public issues. Report software version, affected component and a minimal synthetic reproduction. No security audit or production SLA is claimed.

CI uses read-only contents permissions; the initial-import gallery publisher has been removed. Local aggregate snapshots are unencrypted SQLite files; avoid personal information in project names and do not commit the database. The optional Ollama adapter only sends numeric synthetic aggregates to a fixed loopback address after approval. Confirm the local service and installed model are offline; no model download, cloud endpoint or arbitrary prompt is included. Review dependencies and action pins before a stable release.
