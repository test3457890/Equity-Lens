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
    import vehicle_lab, privacy_lab
    app.task("Vehicle scene benchmark",vehicle_lab.benchmark,lambda r:app.set_inspection("Vehicle perception lab",r));wait()
    assert len(app.scans["Vehicle perception lab"]["models"])==2
    snap("14-vehicle-perception.png")
    import localization_lab
    app.task("Synthetic localization",localization_lab.benchmark,lambda r:app.set_inspection("Synthetic localization",r));wait()
    assert len(app.scans["Synthetic localization"]["rows"])==32
    assert app.view=="Synthetic localization"
    snap("19-synthetic-localization.png")
    app.set_mode("Technical");assert app.view=="Synthetic localization";snap("20-technical-localization.png")
    app.set_mode("Professional")
    import advanced_vision
    app.task("CNN research",advanced_vision.benchmark,lambda r:app.set_inspection("CNN research",r));wait()
    assert app.scans["CNN research"]["backend"]=="numpy"
    assert len(app.scans["CNN research"]["rows"])==10
    snap("22-cnn-research.png")
    import sensor_research
    app.task("Synthetic sensor fusion",sensor_research.benchmark,lambda r:app.set_inspection("Synthetic sensor research",r));wait()
    assert len(app.scans["Synthetic sensor research"]["rows"])==12
    snap("23-sensor-research.png")
    import learned_detection
    app.task("Learned detection",learned_detection.benchmark,lambda r:app.set_inspection("Learned detection",r));wait()
    assert app.scans["Learned detection"]["map50"]>.4
    snap("25-learned-detection.png")
    app.task("Box refinement comparison",learned_detection.refinement_benchmark,lambda r:app.set_inspection("Learned detection",r));wait()
    comparison=app.scans["Learned detection"]
    assert comparison["refinement"] and len(comparison["comparison"])==2
    print("Box refinement held-out aggregate:",json.dumps(comparison["comparison"],allow_nan=False))
    snap("29-box-refinement-comparison.png")
    import segmentation_research
    app.task("Segmentation research",segmentation_research.benchmark,lambda r:app.set_inspection("Segmentation research",r));wait()
    assert app.scans["Segmentation research"]["mean_iou"]>.5
    snap("26-segmentation-research.png")
    app.set_theme("Dark");assert app.theme_name=="Dark"
    snap("24-dark-sensor.png")
    app.set_theme("Light");assert app.theme_name=="Light"
    app.task("Cancellation fixture",lambda e: e.wait(5),lambda r: (_ for _ in ()).throw(AssertionError("Cancelled result applied")),cancellable=True)
    app.cancel_active();wait()
    assert "cancelled" in app.status.get()

    app.task("Privacy verification",privacy_lab.benchmark,lambda r:app.set_inspection("Privacy laboratory",r));wait()
    assert app.scans["Privacy laboratory"]["png_verified"];snap("15-privacy-lab.png")
    with tempfile.TemporaryDirectory() as tmp:
        csv=Path(tmp)/"schema.csv";csv.write_text("email,measurement\n"+"".join(f"demo@example.invalid,{i}\n" for i in range(30)),encoding="utf-8")
        app.set_inspection("Dataset minimization",privacy_lab.schema(csv));snap("16-privacy-schema.png")
        app.set_inspection("Dataset minimization",privacy_lab.minimize(csv,[2]));snap("17-privacy-minimization.png")
        app.set_inspection("Dataset minimization",privacy_lab.disclosure_report(csv,[2],[10],5));snap("30-dataset-disclosure-risk.png")
        src=Path(tmp)/"original.png";dest=Path(tmp)/"verified.png"
        privacy_lab.fixture_image()[0].save(src)
        app.set_inspection("Artifact privacy",privacy_lab.image_export(src,dest,[(4,104,62,124)]));snap("18-artifact-privacy.png")
        # Actual dialog and mouse-event integration; proposal is explicitly synthetic.
        import tkinter as tk
        from tkinter import ttk
        im=privacy_lab.read_image(src)
        app.review_image(src,im,[{"kind":"synthetic fixture proposal","box":(4,104,62,124),"ocr_confidence":.9}])
        dlg=next(w for w in app.winfo_children() if isinstance(w,tk.Toplevel))
        dlg.geometry("+40+40");app.update()
        entry=next(w for w in dlg.winfo_children() if isinstance(w,ttk.Entry))
        canvas=next(w for w in dlg.winfo_children() if isinstance(w,tk.Canvas))
        assert not entry.get()
        def dialog_snap(name):
            app.update();time.sleep(.15);app.update()
            x,y=dlg.winfo_rootx(),dlg.winfo_rooty()
            ImageGrab.grab(bbox=(x,y,x+dlg.winfo_width(),y+dlg.winfo_height())).save(out/name)
        dialog_snap("27-ocr-proposal-review-fixture.png")
        canvas.event_generate("<ButtonPress-1>",x=2,y=2)
        canvas.event_generate("<ButtonRelease-1>",x=12,y=12);app.update()
        assert entry.get()
        choose=next(w for w in dlg.winfo_children() if isinstance(w,ttk.Button) and w.cget("text")=="Select all proposed regions")
        choose.invoke();assert "4,104,62,124" in entry.get()
        dialog_snap("28-ocr-selected-regions-fixture.png")
        reviewed=Path(tmp)/"reviewed.png"
        confirm=next(w for w in dlg.winfo_children() if isinstance(w,ttk.Button) and w.cget("text")=="Review and choose new output")
        with patch("studio.messagebox.askokcancel",return_value=True),patch("studio.filedialog.asksaveasfilename",return_value=str(reviewed)):
            confirm.invoke();wait()
        assert reviewed.exists() and privacy_lab.read_image(reviewed).getpixel((5,105))==(0,0,0)

        app.project_store=projects.ProjectStore(Path(tmp)/"lab.sqlite3")
        ident=app.project_store.save("Synthetic lab fixture",app.evidence())
        app.restore_project(ident);assert app.scans["Vehicle perception lab"]["manifest"]["test"]["count"]==150
        assert app.scans["Privacy laboratory"]["png_verified"]
        assert app.scans["Privacy laboratory"]["image_quality"]["nonopaque_selected_pixels"]==0
        assert len(app.scans["Synthetic localization"]["rows"])==32
        backup=Path(tmp)/"backup.json";assert app.project_store.backup(backup)["count"]==1
        recovered=projects.ProjectStore(Path(tmp)/"recovered.sqlite3")
        assert recovered.import_backup(backup)["imported"]==1
        assert recovered.load(recovered.list()[0]["id"])["inspections"]["Synthetic localization"]["rows"]
        app.open_view("Project history");snap("21-research-backup-controls.png")
        assert "demo@example.invalid" not in str(app.evidence())
    print("Desktop launch, all workspaces, both laboratories, persistence and aggregate evidence: PASS")
finally:app.destroy()
