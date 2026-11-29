# Equity Lens Studio

Independent AI research, algorithm validation, fairness auditing and educational machine learning. Inspired by a July 2020 Inspirit AI Scholars group project on criminal justice. Not affiliated with or endorsed by Inspirit AI or Ballin Electric.

Development preview 0.3.0-alpha on the review branch. The code is in development; check the GitHub Actions results for this commit before relying on it.

## Run

Python 3.12 with Tk, plus the requirements. On Windows, run setup-windows.cmd and launch-windows.cmd. On Linux install Tk via the system package manager if needed. For macOS use a Python installation with Tk support.

    python -m venv .venv
    # Activate the environment for your OS.
    python -m pip install -r requirements.txt
    python studio.py

Alternatively open [web/index.html](web/index.html) locally for the prior synthetic browser demo, or run python audit.py to regenerate it. Setup requires dependency access; application runs locally.

## Workspaces

- Essential: overview, group audit, evidence export.
- Professional: full research and learning tree.
- Technical: threshold, repeatability, methodology and robustness views.

Shared research state across modes; compact menu, navigation tree, inspection tables and event log. Six independent educational labs (Python foundations, linear regression, logistic regression, text sentiment, neural pattern recognition, neural robustness) plus synthetic aggregate fairness experiments and retrospective historical score auditing.

## Research documentation

- [2020 project history](docs/RESEARCH_HISTORY.md)
- [Learning laboratory reconstruction](docs/LEARNING_LABS.md)
- [Design direction](docs/DESIGN.md)
- [Integration roadmap](docs/ROADMAP.md)
- [Publication review](docs/PUBLICATION.md)
- [Screenshot capture and verification](docs/SCREENSHOTS.md)

## Testing

    python -m pip install pytest
    python -m pytest -q

For Linux virtual-display GUI checks, install Pillow, Xvfb and Tk and run the desktop check described in the screenshot guide. GitHub CI produces an artifact containing actual captures from the current build when the desktop check succeeds. Windows and macOS desktop runtime verification are separate outstanding tasks. No production release.

Research and education only. No individual risk scoring, criminal justice deployment, driving control or other automated high-impact decisions. Synthetic metrics do not establish real-world fairness. Historical results are archival, not independently reproduced. Original private worksheets, slides, names, emails and datasets are not distributed. License selection and third-party review pending.
