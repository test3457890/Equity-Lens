# Research and development roadmap

## Completed initial milestone (v0.4)
Unified desktop, three modes, six educational labs, synthetic fairness and road-symbol experiments, bounded CSV/notebook/model inspection, aggregate evidence exports and 17 verified screenshots.

## Foundation milestone (v0.5 alpha)
- Local SQLite aggregate project snapshots, restore/delete and integrity checks.
- Deterministic evidence explainer and optional loopback Ollama adapter for synthetic numeric results; real local model runtime still requires verification.
- Historical source audit reference and exact-source replay script; independent aggregate calculation and exact-source Python CI replay both verified.
- Cross-platform CI tests, Linux GUI and unsigned source ZIP/checksum package. Physical Windows/macOS GUI, installers, signing and project license remain separate owner/hardware gates.
- Read [platform validation](PLATFORM_VALIDATION.md) and [historical validation](HISTORICAL_VALIDATION.md).

## Next: separate laboratories, shared application
- [Vehicle Perception Laboratory build plan](VEHICLE_PERCEPTION_LAB_PLAN.md): V1–V7, synthetic through licensed benchmarks, offline simulation and robustness.
- [Privacy Laboratory build plan](PRIVACY_LAB_PLAN.md): P1–P7, data minimization, artifact review, image privacy, verification and utility.
- Reuse common project manifests, model/dataset registry, job runner, evidence and export contracts. Extend diagnostic/cancellation and dataset/model license register before integrating heavy runtimes. Preserve the 2020 archive and no individual risk scoring or driving-control functionality.

Future releases must separately validate real local models, physical operating systems, DPI/accessibility and dependency review. License and signed installers require owner decisions and credentials. No original course material redistribution, live vehicle control or real-world fairness guarantee.

## v0.6 initial laboratory implementation

[Status, evidence and boundaries](LABORATORY_STATUS.md). Both workspaces now have independent engines and integrate with saved sessions. Next: multiple-severity transformations, licensed external data adapters, validated model runtimes, synthetic localization, broader privacy profiles and local OCR adapter review. No road control or automatic person identification.
