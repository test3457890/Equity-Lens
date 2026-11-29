import json
import numpy as np
import pytest
from PIL import Image
import learned_detection as ld

def test_splits_and_manifest():
    a=ld.generate(42,"train",12);b=ld.generate(42,"test",12)
    assert ld.manifest(a)==ld.manifest(ld.generate(42,"train",12))
    assert ld.manifest(a)["sha256"]!=ld.manifest(b)["sha256"]
    assert not set(s.ident for s in a)&set(s.ident for s in b)
    assert not a[0].objects
    assert {o["label"] for s in a for o in s.objects}=={0,1,2}

def test_nms_and_multiclass_scoring():
    box=(0,0,16,16)
    candidate={"box":box,"score":.9,"label":0}
    assert ld.nms([candidate,dict(candidate,score=.5)])==[candidate]
    assert len(ld.nms([candidate,dict(candidate,label=1)]))==2
    scenes=[ld.Scene("x",Image.new("RGB",ld.SIZE),[{"box":box,"label":0}])]
    good=ld.score(scenes,[[candidate]])
    assert good["map"]==1 and good["tp"]==1
    bad=ld.score(scenes,[[dict(candidate,label=1)]])
    assert bad["map"]==0 and bad["fp"]==1 and bad["fn"]==1

def test_trained_full_frame_benchmark():
    r=ld.benchmark()
    assert len(r["per_class"])==3
    assert 0<=r["map75"]<=r["map50"]<=1
    assert r["map50"]>.4
    assert r["tp"]+r["fn"]==r["manifests"]["test"]["objects"]
    assert r["latency_p95_ms"]>=r["latency_p50_ms"]>=0
    assert len(set(v["sha256"] for v in r["manifests"].values()))==3
    json.dumps(r,allow_nan=False)
    with pytest.raises(ValueError):ld.features(Image.new("RGB",(5,5)))
