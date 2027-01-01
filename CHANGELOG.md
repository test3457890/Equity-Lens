# Changelog

## 0.7.0-alpha (development, not published)
- Unreleased (2026-12-26): added aggregate-only `evaluation_template.py`, `tests/test_evaluation_template.py`, `SYNTHETIC_EVALUATION_TEMPLATE.md`, and `AI_HANDOFF.md` with provenance checks, identifier-column rejection, missing-data audits (`indicator_median`/`complete_case`), `MIN_CELL` suppression, Wilson 95% CIs, run comparison, and unsupported-claim detection (educational research only; no individual scoring or operational claims).
- Unreleased (2027-01-01): `evaluation_template.py` no longer lets a single suppressed small group be worked out from the overall totals.
- Merged PRs #4–#7: synthetic full-frame localization and environmental sweeps; privacy quality measurements; project backup/import; local model discovery; verified PCM WAV muting; trained CNN and optional PyTorch, Tesseract and OpenCV; local traffic dataset inspection; toy sensor fusion.
- PR #6 actual optional Linux CPU run: seven tests passed; PyTorch synthetic crop benchmark 89/90 correct. PR #7: 46 passed and three optional skips per standard OS, all seven optional tests and desktop checks passed.
- Desktop reliability branch adds themes, bounded diagnostic logs, cooperative cancellation, portable package and dependency-audit/SBOM workflows. PRs #8–#9 merged: native CI portable builds, base dependency audit/SBOM, learned full-frame multiclass detection and semantic segmentation. PR #10 merged: reviewed OCR region detection, mouse selection, source fingerprint verification and pinned primary workflow. PR #11 merged: learned box regression, validation-only comparison and actual synthetic benchmark evidence. See release handoff for boundaries.

## 0.6.0-alpha
- Added integrated synthetic vehicle scene classification laboratory with disjoint splits, model comparisons, ten conditions, confidence, abstention and aggregate metrics.
- Added privacy laboratory, schema and count-only minimization, notebook cleaning and manually reviewed opaque PNG export with exact pixel/chunk verification and no overwrite.
- Added synthetic known-answer tests, utility comparison, project persistence integration and desktop capture checks. No live vehicle, real-road data, OCR or automated redaction.

## 0.5.0-alpha
- Explicitly saved local SQLite aggregate research snapshots and hash-checked restore/delete.
- Deterministic evidence explanation and optional local Ollama synthetic-only adapter.
- Independent historical COMPAS aggregate result and verified exact-source Python CI replay.
- CI unsigned source ZIP and SHA-256 package; two new desktop integration captures.
- Vehicle Perception and Privacy Laboratory phased build specifications.
- Removed initial-import gallery workflow write permission. Real local model, physical OS validation and signed installers remain pending.

## 0.4.0-alpha
- Unified desktop research workspace with shared modes and a scrollable navigation tree.
- Six independently reconstructed educational labs, synthetic fairness benchmark, repeatability and historical aggregate audit.
- Synthetic road-symbol experiment under four conditions.
- CSV privacy/missingness heuristics, notebook metadata inspection, model file SHA-256 and basic safetensors extent validation.
- Atomic aggregate evidence export with final hash verification.
- Research report, historical record, presentation outline and actual desktop capture workflow.
- Verified cross-platform unit tests and Linux GUI integration. No production release, real source dataset validation or physical Windows/macOS GUI validation.

## 0.3.0-alpha
Initial GitHub import: six educational topics, shared modes and screenshot tests.

## 0.2.0 / 0.1.0 (local prototypes)
Native research desktop and initial synthetic browser fairness demonstration.

The v0.7 development version, package metadata, compact comparison view and separate optional dependency audit are staged; verify their own CI before publication.

PR 13 adds a local aggregate comparison of joint equivalence-class risk under exact numeric values versus user-selected generalization bins; no row export or differential privacy claim. Optional audit follow-up retains failed evidence and tests a patched PyTorch candidate with dependency constraints.
