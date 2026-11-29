# Genuine application screenshots

The previous locally tested v0.2 screenshots are not yet committed in this branch. The GitHub Actions desktop job launches the current application in a Linux Xvfb display, checks shared state across modes, runs the labs, exports aggregate evidence and captures actual application windows. On a successful run, download the studio-linux-screenshots artifact from that run. It is not a physical Windows/macOS validation.

To capture locally from the repository root, install Tk, Pillow, Xvfb and Xauth, then run:

    xvfb-run -a -s "-screen 0 1440x900x24" python tests/desktop_check.py

Review the generated PNGs before adding them to the repository. Use synthetic data only, no real names, credentials or private file paths. Never substitute mockups for verified screenshots.
