import json
import numpy as np
import pytest
import learned_detection as ld
import segmentation_research as sr

def test_mask_and_metrics():
    scenes=ld.generate(42,"test",6)
    assert set(np.unique(scenes[0].mask))=={0}
    assert set(np.unique(scenes[1].mask))=={0,1,2,3}
    m=sr.metrics(np.eye(4,dtype=int)*2)
    assert m["mean_iou"]==1 and m["pixel_accuracy"]==1
    assert sr.color_mask(scenes[1].mask).size==ld.SIZE
    with pytest.raises(ValueError):sr.color_mask([[4]])

def test_heldout_segmentation():
    result=sr.benchmark()
    assert result["mean_iou"]>.5
    assert result["pixel_accuracy"]>.8
    assert len(result["per_class"])==4
    assert result["manifest"]["train"]["sha256"]!=result["manifest"]["test"]["sha256"]
    json.dumps(result,allow_nan=False)
