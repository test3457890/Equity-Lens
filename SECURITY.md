# Security and privacy

Development research software. Do not provide personal records or confidential production data to the synthetic exercises. Historical audit should use authorized local data only. Keep datasets, notebooks, model weights, credentials and exports out of Git. Never execute imported notebooks or deserialize pickle files. The inspectors are intentionally limited to structural checks and heuristics; neither a hash nor a successful test establishes safety or authenticity.

Report security issues privately through GitHub's private vulnerability reporting feature if enabled, or contact the repository owner through an agreed private channel. Do not post secrets, personal records, or exploit details in public issues. Report software version, affected component and a minimal synthetic reproduction. No security audit or production SLA is claimed.

CI uses read-only contents permissions by default. A dedicated initial-import-branch gallery job has narrowly scoped contents write permission for the tested screenshot files only, not for pull requests or main. Review dependencies and action pins before a stable release.
