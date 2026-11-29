# Application screenshot gallery

The 17 committed screenshots were captured from v0.4 Linux CI and remain a historical, real application gallery. v0.5 Linux desktop CI additionally captures project history and the evidence explainer (19 captures total); download the current studio-linux-screenshots artifact on the associated Actions run. Do not relabel v0.4 captures as v0.5. Current workflow has read-only repository permission and does not commit screenshots automatically.

To capture locally install Tk, Pillow, Xvfb and Xauth, then run `xvfb-run -a -s "-screen 0 1440x900x24" python tests/desktop_check.py`. Use synthetic fixtures only, review images before publication. Native Windows/macOS screenshot verification remains pending.

The v0.6 desktop capture adds five views (vehicle perception, privacy overview, schema, minimization, artifact privacy). CI regenerates the current gallery; the committed v0.4 images remain historical until explicitly replaced with reviewed captures. Only synthetic inputs are used.
