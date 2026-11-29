# Application screenshot gallery

The desktop integration test produces 17 actual PNG captures using synthetic or fixture data. Linux Xvfb virtual display, 1280×820 application window, not physical hardware or native Windows/macOS validation. All screenshots display the actual running application, not design concepts.

[Gallery directory](../screenshots/) · [Capture source commit](../screenshots/CAPTURE_SOURCE.txt)

To capture locally from the repository root, install Tk, Pillow, Xvfb and Xauth, then run:

    xvfb-run -a -s "-screen 0 1440x900x24" python tests/desktop_check.py

The initial-import branch has a narrowly scoped CI job that publishes only the 17 known PNG paths and a capture source manifest, after successful unit and desktop jobs. It runs only on pushes to that branch, not pull requests or main, and refuses to push if the branch head changed. No force-push. Subsequent development should review screenshots before publication and use synthetic data only.

Previous verified v0.3 capture archive: [run 46276878563](https://github.com/test3457890/Equity-Lens/actions/runs/46276878563). v0.4 inspection and road-symbol captures: [run 46277338230](https://github.com/test3457890/Equity-Lens/actions/runs/46277338230). GitHub Actions artifacts expire; committed PNGs provide the lasting gallery.
