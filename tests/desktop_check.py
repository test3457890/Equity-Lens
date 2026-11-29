"""Actual Linux virtual-display screenshots and desktop integration checks."""
import sys,time,json,tempfile
from pathlib import Path
from PIL import ImageGrab
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from studio import Studio, LABS
root=Path(__file__).resolve().parents[1]
out=root/"screenshots";out.mkdir(exist_ok=True)
app=Studio();app.geometry("1280x820+15+15");app.update()
def wait():
    end=time.monotonic()+120
    while app.busy and time.monotonic()<end:app.update();time.sleep(.03)
    assert not app.busy;app.update()
def snap(name):
    app.update();time.sleep(.15);app.update();x=app.winfo_rootx();y=app.winfo_rooty()
    ImageGrab.grab(bbox=(x,y,x+app.winfo_width(),y+app.winfo_height())).save(out/name)
try:
    wait();assert app.data["n"]==7214
    snap("01-professional-overview.png")
    original=app.data
    app.set_mode("Essential");assert app.data is original;snap("02-essential.png")
    app.set_mode("Technical");assert app.data is original;snap("03-technical.png")
    app.set_mode("Professional")
    app.show("Group audit");snap("04-group-audit.png")
    app.show("Threshold explorer");snap("05-threshold-explorer.png")
    app.run_labs();wait();assert len(app.labs)==6
    for i,name in enumerate(LABS):
        app.show(name);snap(f"lab-{i+1:02d}.png")
    app.run_stability();wait();assert len(app.stable)==3;snap("06-stability.png")
    app.show("2020 project archive");snap("07-archive.png")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"evidence.json"
        with patch("studio.filedialog.asksaveasfilename",return_value=str(p)):app.export()
        data=json.loads(p.read_text());assert data["audit"]["n"]==7214 and len(data["learning"])==6
    print("Desktop launch, mode state, six labs, stability, aggregate export: PASS")
finally:app.destroy()
