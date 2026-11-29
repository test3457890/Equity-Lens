# Privacy Laboratory: proposed build plan

## Purpose and design
A local research workspace for identifying and reducing unintended disclosure in datasets, notebooks, model artifacts and finished images. Borrow the non-destructive workflows, review queues and verified exports of AI Photo Defense without assuming that project's experimental AI protection has been demonstrated. Reuse compatible code only after license, dependency and security review. No face identification, personal profiling, credential recovery, remote scanning or upload of private inputs.

## User experience
Traditional project tree, evidence table, selected finding inspector, before/after viewer for synthetic samples, privacy profile selector, persistent diagnostic log. Essential guides inspection and reviewed export; Professional adds field policies and transformations; Technical adds validation cases and utility measurements. Source files are read-only, transformations write a new copy, and original data remains local.

| Phase | Deliverable | Acceptance gate |
|---|---|---|
| P1 | Dataset/schema inspector | CSV limits, missingness, duplicates and type mismatch counts; heuristic sensitive fields; no raw values in logs; malformed files rejected |
| P2 | Data minimization and export profiles | Explicit allowlist; drop unnecessary columns, aggregate or generalize approved fields; block known sensitive data; preview transformation counts; no claim of anonymity |
| P3 | Notebook and model artifact review | Structural notebook inspection, metadata/output count, explicit sanitized copy with outputs/metadata removed after review; safe model manifest, format and hash/license review; never execute imported code |
| P4 | Image privacy integration | Offline EXIF/GPS removal, manual opaque redaction, local OCR/QR detection only with reviewed adapters; detect unsupported features, verify decoded output and metadata; use synthetic fixtures |
| P5 | Privacy robustness and leakage tests | Seeded fake identifiers and planted test secrets, false-positive/false-negative rates, transform effectiveness, small-cell risk and residual metadata tests; no real secrets or re-identification attempts |
| P6 | Utility vs privacy | Measure model accuracy/quality on approved non-person fixtures before/after minimization; report trade-offs, uncertainty and residual risk |
| P7 | Evidence and publication review | Atomic export, reopened bytes/hash, manifest, output scan, explicit review before publication; fail closed on unknown or unsupported checks |

## Technical rules
- Use bounded parsers and no unsafe deserialization; default offline; explicit opt-in only for local integrations.
- No private file paths, raw text, personal images, decoded secrets or real identifiers in exported evidence or screenshot tests.
- Distinguish discovery, verified redaction, integrity checking and unsupported checks. A heuristic scan or SHA-256 does not establish anonymity or protection.
- User-approved policies are separate from transformations; never overwrite original media or datasets. Deletion is not secure erasure.
- Privacy-preserving synthetic fixtures and data retention controls; consider differential privacy only after formal mechanism, budget and utility review. Do not label simple masking as differential privacy.
- For application-risk guidance, reference https://www.nist.gov/privacy-framework and https://www.nist.gov/itl/ai-risk-management-framework (voluntary frameworks; no certification claim).

## Cross-lab workflow
Vehicle lab creates licensed synthetic benchmark -> Privacy lab checks/redacts export -> Vehicle lab reruns utility evaluation -> Evidence center compares aggregate results and records source/transform hashes -> human publication review. No real-person or vehicle-identification tracking.

Status v0.6: P1 bounded schema and duplicate inspection implemented; P2 count-only minimization, P3 notebook metadata/output removal, P4 manual JPEG/PNG redaction/export, P5–P7 synthetic verification and utility partially implemented. OCR, auto redaction, formal anonymity mechanisms and broader leakage tests remain planned. See [implementation status](LABORATORY_STATUS.md).
