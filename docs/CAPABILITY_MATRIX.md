# v0.4.0-alpha capability and validation matrix

| Capability | Evidence | Boundary |
|---|---|---|
| Three workspaces | Linux desktop integration | Native Windows/macOS GUI not tested |
| Synthetic model audit | Unit tests, repeatable benchmark | No real-world fairness proof |
| Historical CSV audit | Controlled fixture tests | Real COMPAS source not tested |
| Six educational labs | Unit and desktop tests | Independent synthetic/toy exercises |
| Road-symbol lab | Synthetic held-out test | No actual vehicle perception |
| Dataset inspector | Fixture tests, desktop view | Heuristic, not a privacy certification |
| Notebook inspector | Fixture tests, desktop view | Structure only, never executes code |
| Model file inspection | Fixture tests, desktop view | Hash/basic extents, no inference |
| Aggregate JSON export | Unit and desktop tests | Byte integrity, not anonymity or signature |
| Project persistence and model catalog | Not implemented | Session-only metadata records |
| Local AI assistant | Planned | No connector or model installed |
| Signed installers and releases | Not implemented | Source development preview |

v0.4 test evidence: [run 46277338230](https://github.com/test3457890/Equity-Lens/actions/runs/46277338230). An earlier successful v0.3 run is [46276878563](https://github.com/test3457890/Equity-Lens/actions/runs/46276878563). Passing tests do not establish production safety, model fairness or privacy.
