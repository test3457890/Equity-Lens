import json
import numpy as np
import pytest
import learned_detection as ld

def test_offset_roundtrip_and_clipping():
    proposal=(8,8,24,24);target=(9,6,26,22)
    assert ld.apply_offsets(proposal,ld.box_offsets(proposal,target))==target
    assert ld.apply_offsets((0,0,16,16),[-.5,-.5,0,0])==(0,0,16,16)
    with pytest.raises(ValueError):ld.apply_offsets(proposal,[0,float("nan"),0,0])

def test_comparison_split_is_deterministic_and_disjoint():
    a=ld.comparison_scenes(19,"train",12);b=ld.comparison_scenes(19,"train",12)
    assert ld.manifest(a)==ld.manifest(b)
    assert ld.manifest(a)!=ld.manifest(ld.comparison_scenes(19,"test",12))
    for scene in a:
        for obj in scene.objects:
            x,y,r,b=obj["box"]
            assert 0<=x<r<=ld.SIZE[0] and 0<=y<b<=ld.SIZE[1]

def test_refinement_heldout_report():
    result=ld.refinement_benchmark()
    assert len(result["comparison"])==2
    assert len({x["sha256"] for x in result["manifests"].values()})==3
    for row in result["comparison"]:
        assert 0<=row["map50"]<=1 and 0<=row["map75"]<=1
        assert row["fp"]>=0 and row["fn"]>=0
    json.dumps(result,allow_nan=False)
