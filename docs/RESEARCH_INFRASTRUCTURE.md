# Research infrastructure and PCM audio development increment

This branch follows the validated full-frame localization increment. It does not change the v0.6.0-alpha version or claim a new release.

- Project History: explicit local backup to a new JSON file; consistent SQLite read transaction; per-record canonical SHA-256; bounded 32 MiB backup; existing record preservation and duplicate-safe atomic import. Backup schema version 1. Import only self-created trusted backups: checksums are not authenticity, encryption or protection from hostile content. Project names and aggregate historical evidence remain private.
- Evidence Assistant: explicit loopback installed-model discovery; tag selection; reported digest and size inspection; cloud-named tags excluded; no automatic download or private dataset transfer. Model license remains unreviewed and service digest is not independent weight integrity verification. Real installed model inference remains unverified.
- Artifact Privacy: bounded mono/stereo uncompressed PCM WAV input; manual reviewed time intervals; overlapping intervals merged; unsigned 8-bit silence handled correctly; canonical PCM re-encoding removes non-audio chunks from the output, and decoded samples and header are verified before exclusive publication. No audio playback, speech recognition, automatic privacy detection, comprehensive source metadata inspection, video, bleeping or other codec support. Original is unchanged. Review source and output separately.
- Existing project schema and historical research archive unchanged. New dependencies: none.

Verification gates: unit and virtual-display integration checks on the pull request; no physical OS, signing, GPU, simulator, OCR, speech recognition or actual local model validation claimed. No external dataset or model redistribution. No new project license decision.

Remaining: durable diagnostic logs, cancellation, accessibility, theme management, SBOM and dependency review, native packaging, external dataset licensing and CNN/detection work, simulator integration, richer media/privacy workflows, historical paper and presentation refresh, direct screenshot publication and prerelease review.
