import json
import numpy as np
import pytest
from PIL import Image
import localization_lab as lab
import vehicle_lab

def test_full_frame_prediction_and_blank():
    scenes = vehicle_lab.generate(42,"test",12)
    predicted = [lab.detect(s.image) for s in scenes]
    assert all(p for p in predicted)
    assert sum(any(lab.iou(s.box,d["box"]) >= .5 for d in p) for s,p in zip(scenes,predicted)) >= 10
    assert lab.detect(lab.negative_frame(0)) == []
    assert lab.detect(lab.negative_frame(1))  # deliberate distractor
    with pytest.raises(ValueError):
        lab.detect(Image.new("RGB",(10,10)))

def test_matching_counts_duplicates_and_empty_frames():
    box = [0,0,10,10]
    truth = [[box],[],[box]]
    pred = [[{"box":box,"score":.9},{"box":box,"score":.8}],[{"box":box,"score":.7}],[]]
    m = lab.evaluate(truth,pred)
    assert (m["tp"],m["fp"],m["fn"]) == (1,2,1)
    assert m["ap"] == .5
    assert m["recall"] == .5
    assert m["mean_matched_iou"] == 1
    assert lab.evaluate([[]],[[]])["ap"] is None
    assert lab.evaluate([[box]],[[]])["ap"] == 0

def test_severity_repeatability_and_original_unchanged():
    scene = vehicle_lab.generate(42,"test",3)[0]
    original = scene.image.tobytes()
    for condition in lab.CONDITIONS:
        low = lab.disturbed(scene,condition,1)
        high = lab.disturbed(scene,condition,3)
        assert high.tobytes() == lab.disturbed(scene,condition,3).tobytes()
        assert low.size == high.size == scene.image.size
        assert low.tobytes() != high.tobytes()
    assert scene.image.tobytes() == original
    with pytest.raises(ValueError):
        lab.disturbed(scene,"Fog",4)

def test_sweep_aggregate_and_timing():
    result = lab.benchmark()
    assert len(result["rows"]) == 2 + len(lab.CONDITIONS)*3
    for row in result["rows"]:
        assert row["tp"] + row["fn"] == 30
        assert row["frames"] == 36
        assert 0 <= row["ap75"] <= 1
        assert 0 <= row["ap"] <= 1
        assert 0 <= row["latency_p50_ms"] <= row["latency_p95_ms"]
        assert row["throughput_fps"] > 0
    json.dumps(result,allow_nan=False)

def test_privacy_pixel_checks():
    import privacy_lab
    before=Image.new("RGB",(5,5),(255,255,255))
    rect=(1,1,3,3)
    after=privacy_lab.redacted(before,[rect])
    q=privacy_lab.image_quality(before,after,[rect])
    assert q["changed_pixels"] == q["selected_pixels"] == 4
    assert q["changed_unselected_pixels"] == q["nonopaque_selected_pixels"] == 0
    assert q["rgb_mse"] == pytest.approx(255**2*4/25)
    assert q["psnr_db"] > 0
    after.putpixel((1,1),(1,0,0))
    after.putpixel((0,0),(0,0,0))
    q=privacy_lab.image_quality(before,after,[rect])
    assert q["nonopaque_selected_pixels"] == q["changed_unselected_pixels"] == 1
    assert privacy_lab.image_quality(before,before,[])["psnr_db"] is None
    assert privacy_lab.benchmark()["image_quality"]["nonopaque_selected_pixels"] == 0
