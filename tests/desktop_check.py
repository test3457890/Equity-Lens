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
    import inspection, perception
    with tempfile.TemporaryDirectory() as temp:
        csv=Path(temp)/"fixture.csv";csv.write_text("email,measurement\nsample@example.invalid,1\n,2\n",encoding="utf-8")
        app.set_inspection("Dataset inspector",inspection.scan_csv(csv));snap("08-dataset-inspector.png")
        nb=Path(temp)/"sample.ipynb";nb.write_text('{"cells":[{"cell_type":"code","source":["print(1)"],"outputs":[]}],"nbformat":4}',encoding="utf-8")
        app.set_inspection("Notebook inspector",inspection.notebook_file(nb));snap("09-notebook-inspector.png")
        model=Path(temp)/"fixture.onnx";model.write_bytes(b"synthetic metadata-only fixture; not a model")
        app.set_inspection("Model library",inspection.model_file(model));snap("10-model-library.png")
    app.task("Synthetic road-symbol benchmark",perception.benchmark,app.set_road);wait();assert len(app.road["conditions"])==4;snap("11-road-symbols.png")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"evidence.json"
        with patch("studio.filedialog.asksaveasfilename",return_value=str(p)):app.export()
        data=json.loads(p.read_text());assert data["audit"]["n"]==7214 and len(data["learning"])==6 and len(data["road_symbols"]["conditions"])==4 and "sample@example.invalid" not in str(data)
    import projects
    with tempfile.TemporaryDirectory() as tmp:
        app.project_store=projects.ProjectStore(Path(tmp)/"test-project.sqlite3")
        ident=app.project_store.save("Synthetic research fixture",app.evidence())
        app.open_view("Project history");snap("12-project-history.png")
        app.restore_project(ident);assert app.data["n"]==7214 and app.road is not None
        app.project_store.delete(ident);assert not app.project_store.list()
    app.explain_evidence();assert "Deterministic evidence explanation" in app.assistant_text
    snap("13-evidence-assistant.png")
    print("Desktop launch, shared modes, labs, inspectors, project restoration, evidence assistant and aggregate export: PASS")
finally:app.destroy()
