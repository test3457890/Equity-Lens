# Security and privacy

Development research software. Do not provide personal records or confidential production data to the synthetic exercises. Historical audit should use authorized local data only. Keep datasets, notebooks, model weights, credentials and exports out of Git. Never execute imported notebooks or deserialize pickle files. The inspectors are intentionally limited to structural checks and heuristics; neither a hash nor a successful test establishes safety or authenticity.

Report security issues privately through GitHub's private vulnerability reporting feature if enabled, or contact the repository owner through an agreed private channel. Do not post secrets, personal records, or exploit details in public issues. Report software version, affected component and a minimal synthetic reproduction. No security audit or production SLA is claimed.

CI uses read-only contents permissions; the initial-import gallery publisher has been removed. Local aggregate snapshots are unencrypted SQLite files; avoid personal information in project names and do not commit the database. The optional Ollama adapter only sends numeric synthetic aggregates to a fixed loopback address after approval. Confirm the local service and installed model are offline; no model download, cloud endpoint or arbitrary prompt is included. Review dependencies and action pins before a stable release.

The v0.6 privacy lab creates new local files only. Notebook outputs and metadata are removed, but source text may contain secrets. PNG redaction is manual and verification checks selected pixels/decoded bytes and ancillary chunks, not unselected content. Count-only minimization and heuristics do not guarantee anonymity. Unsupported formats or destination filesystems fail closed. Keep transformed copies outside the repository and review before sharing.

PR 10 pinned the primary CI actions to the same immutable commits as the portable and optional workflows. Reviewed OCR regions are transient, and source pixels are fingerprint-checked against the review snapshot before export. OCR output is not logged; Tesseract is a local executable, not a sandbox. Base and optional dependency audits are separate; coverage of native libraries, model weights and transitive distribution licensing remains incomplete. Do not publish a release if audits fail or license review is incomplete.

The initial optional audit found 17 vulnerability entries in pip and setuptools. The release-staging branch upgrades both audited environments and adds an independent published-version PyTorch advisory query because the exact CPU wheel has a local version suffix unavailable on PyPI. Neither query verifies the native wheel's complete vulnerability status. Keep the original audit evidence; do not suppress unresolved findings.

The optional audit retest identified a PyTorch 2.12.1 published-version advisory and setuptools downgrade enforced by the old CPU package. Candidate PyTorch 2.13.0 with patched pip/setuptools constraints is staged; verify full dependency consistency and audit evidence before distribution. No ignore lists were added.

## Open advisory: Pillow 13.0.0

Checked 2026-12-28. Pillow 13.0.0 is affected by [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9): `ImageMath` integer division can crash the process on a crafted image. 13.0.0 is the newest release and no fixed version exists. Older versions are not an option because they carry many advisories that 13.0.0 fixes.

This project does not use `ImageMath`. The dependency audit still reports the finding and fails on purpose; it is not on any ignore list. When a fixed Pillow is released, update the pin in `requirements.txt` and rerun the audit.
