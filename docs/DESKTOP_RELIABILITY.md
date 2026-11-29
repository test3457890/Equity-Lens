# Desktop reliability and distribution development

- Light/Dark preference is saved atomically in the private local application directory; no cloud sync.
- Local structured diagnostic events rotate at 512 KiB with one retained previous log. Internal event names and aggregate status only; no user data paths, OCR text or raw model prompts. Local logs/settings and project database are not encrypted. OS file permissions are best effort. Multi-instance log coordination is not implemented.
- Ctrl+E opens evidence export; Ctrl+S saves a snapshot; Esc requests cancellation for supported research jobs. CNN, synthetic localization and sensor benchmarks check cancellation between batches, frames or conditions. Write operations remain noncancellable; normal window close is blocked while active.
- Portable CI builds host-native PyInstaller directory bundles (Windows ZIP, Linux tar.gz, macOS app tar.gz). The build checks the packaged executable, and Linux additionally launches the real GUI under Xvfb. Windows/macOS physical GUI validation, native installers, signing and notarization are not established. macOS architecture is that of the actual runner. Optional PyTorch/OpenCV Python modules are excluded from frozen builds; source runs can use separately reviewed installations.
- Package checksum, build provenance, and environment dependency versions are included. The separate security workflow generates a CycloneDX SBOM and checks resolved base Python dependencies with pip-audit. It does not audit all optional runtime, OS, native binary or model dependencies; no blanket security claim.
- Actual portable artifacts and audit evidence require successful CI jobs; check the linked pull request. No official release or project-license decision is implied.

## Local build
Use a clean Python 3.12 environment on the desired OS, with Tk. On Linux install Xvfb and xauth.

    python -m pip install -r requirements.txt pyinstaller==6.22.3
    python build_portable.py

Extract the entire archive from portable-output. Keep bundled files together. Verify SHA256SUMS.txt before launch. On macOS this is an unsigned or ad-hoc development app, not publisher notarized. Do not disable OS security controls to run untrusted packages.

## Remaining gates
Comprehensive accessibility and high-DPI testing, crash recovery, database migrations beyond backup schema, per-job progress reporting, actual external model/traffic data and CARLA validation, learned full-frame detection and segmentation/depth, richer multimedia and automatic redaction, GPU benchmarking, direct new screenshot publication, owner-approved license and third-party notices, native installers and prerelease publication.
