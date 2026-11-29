# Application screenshot gallery

The 17 committed screenshots were captured from v0.4 Linux CI and remain a historical, real application gallery. v0.5 Linux desktop CI additionally captures project history and the evidence explainer (19 captures total); download the current studio-linux-screenshots artifact on the associated Actions run. Do not relabel v0.4 captures as v0.5. Current workflow has read-only repository permission and does not commit screenshots automatically.

To capture locally install Tk, Pillow, Xvfb and Xauth, then run `xvfb-run -a -s "-screen 0 1440x900x24" python tests/desktop_check.py`. Use synthetic fixtures only, review images before publication. Native Windows/macOS screenshot verification remains pending.

The v0.6 desktop capture adds five views (vehicle perception, privacy overview, schema, minimization, artifact privacy). CI regenerates the current gallery; the committed v0.4 images remain historical until explicitly replaced with reviewed captures. Only synthetic inputs are used.

## v0.7 development captures

[PR 10 privacy GUI artifact](https://github.com/test3457890/Equity-Lens/actions/runs/46285673886/artifacts/15319903282) contains 34 actual captures, including reviewed synthetic proposal and selected-region dialogs. [PR 11 detector artifact](https://github.com/test3457890/Equity-Lens/actions/runs/46285796266/artifacts/15320067724) contains the matched detector comparison. These are Linux Xvfb captures, not physical hardware validation. Existing tracked gallery remains historical. New screenshots must be reviewed and committed separately; CI has no write permission.
