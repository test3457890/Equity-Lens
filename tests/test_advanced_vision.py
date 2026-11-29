import json
import shutil
from unittest.mock import patch
import numpy as np
import pytest
from PIL import Image,ImageDraw
import advanced_vision as av
import vehicle_lab
import local_ocr

def test_cnn_updates_filters():
    scenes=vehicle_lab.generate(42,"train",30)
    x=av.batch(scenes);y=np.array([s.label for s in scenes])
    model=av.CNN()
    original=model.filters.copy()
    model.fit(x,y,epochs=2)
    assert not np.array_equal(original,model.filters)
    prob=av.softmax(model.logits(x))
    assert prob.shape==(30,3)
    assert np.allclose(prob.sum(axis=1),1)

def test_calibration_known_answer():
    result=av.calibration(np.array([0,1]),np.array([[1.,0.,0.],[0.,1.,0.]]))
    assert result=={"ece_10_bins":0.,"multiclass_brier":0.,"nll":0.}

def test_synthetic_benchmark():
    r=av.benchmark()
    assert r["backend"]=="numpy"
    assert len(r["rows"])==len(vehicle_lab.CONDITIONS)
    assert len({v["sha256"] for v in r["manifest"].values()})==3
    for row in r["rows"]:
        assert row["n"]==90
        assert 0<=row["accuracy"]<=1
        assert 0<=row["calibration"]["ece_10_bins"]<=1
    assert r["ood"]["n"]==40
    json.dumps(r,allow_nan=False)

def test_torch_optional():
    torch=pytest.importorskip("torch")
    torch.set_num_threads(1)
    scenes=vehicle_lab.generate(42,"train",12)
    x=av.batch(scenes);y=np.array([s.label for s in scenes])
    model=av.TorchCNN()
    before=model.logits(x).copy()
    model.fit(x,y,epochs=2)
    assert not np.array_equal(before,model.logits(x))

def test_ocr_counts_no_values(tmp_path):
    p=tmp_path/"fixture.png";Image.new("RGB",(100,100),"white").save(p)
    from subprocess import CompletedProcess
    with patch("local_ocr.shutil.which",return_value="/trusted/tesseract"),patch("local_ocr.subprocess.run",return_value=CompletedProcess([],0,b"demo@example.invalid 202-555-0100")):
        result=local_ocr.scan_ocr(p)
    assert result["email_ssn_credential_matches"]==1
    assert result["phone_pattern_matches"]==1
    assert "demo@example.invalid" not in str(result)
    with patch("local_ocr.shutil.which",return_value=None),pytest.raises(ValueError):
        local_ocr.scan_ocr(p)

def test_qr_optional(tmp_path):
    cv2=pytest.importorskip("cv2")
    if not hasattr(cv2,"QRCodeEncoder_create"):pytest.skip("No QR fixture encoder")
    code=cv2.QRCodeEncoder_create().encode("synthetic fixture")
    im=Image.fromarray(code).resize((300,300),Image.Resampling.NEAREST)
    p=tmp_path/"qr.png";im.save(p)
    assert local_ocr.scan_qr(p)["candidate_count"]==1

def test_real_ocr_optional(tmp_path):
    if not shutil.which("tesseract"):pytest.skip("Local OCR not installed")
    import subprocess
    languages=subprocess.check_output(["tesseract","--list-langs"],text=True)
    if "eng" not in languages.splitlines():pytest.skip("English data not installed")
    from PIL import ImageFont
    try:font=ImageFont.truetype("DejaVuSans.ttf",36)
    except OSError:pytest.skip("Synthetic fixture font unavailable")
    im=Image.new("RGB",(800,140),"white")
    ImageDraw.Draw(im).text((24,30),"demo@example.invalid",font=font,fill="black")
    p=tmp_path/"ocr.png";im.save(p)
    result=local_ocr.scan_ocr(p)
    assert result["email_ssn_credential_matches"]>=1
    assert "demo@example.invalid" not in str(result)
