# Platform and distribution checklist

- Source packages: CI builds a versioned source ZIP and SHA-256 manifest after unit and Linux desktop validation. No installer or executable, signing or release implied. The ZIP contains reviewed tracked source, not local datasets, credentials, notebooks or project databases.
- Windows/macOS: CI unit tests are distinct from interactive desktop runtime checks. On physical systems install Python 3.12 with Tk, run setup, launch, exercise all three workspaces, six labs, road symbols, inspector fixtures, project save/restore/delete and evidence export; verify DPI at 100/125/150/200%, keyboard focus, resizable panes, errors and offline behavior. Record OS, Python, Tk, hardware and exact commit. Do not use private input for screenshots.
- Optional Ollama: installed local model only, no download, fixed loopback service, only synthetic numerical evidence transmitted after explicit approval. Server offline configuration and real installed model must be verified on physical machine. Output is unverified; deterministic explainer is the default.
- License selection and signed installers require owner approval and signing credentials. Keep secrets out of repository. No production or real driving certification.

- Exact historical replay: [verified aggregate CI run](https://github.com/test3457890/Equity-Lens/actions/runs/46279626519/job/141398616265). Pinned public source is downloaded to runner temporary storage, checked against its Git blob identity, audited, and removed; no data artifact is produced.

PRs 10 and 11 each passed Windows/macOS/Linux host-native portable builds with executable self-checks and Linux packaged GUI smoke. No installer, dual-architecture macOS validation, trusted signing or physical device validation. Base SBOM and dependency audit ran separately. Optional Linux CPU dependency audit is staged separately from base and does not cover native binary CVEs.
