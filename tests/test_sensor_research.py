import json
import numpy as np
import pytest
import sensor_research as sr

def test_geometry_and_repeatability():
    a=sr.truth_ranges(0)
    assert np.isfinite(a).any() and np.isnan(a).any()
    assert np.nanmin(a)>=16
    truth,first=sr.observations(0)
    _,second=sr.observations(0)
    for name in first:
        assert np.array_equal(first[name],second[name],equal_nan=True)
    union=np.any(np.stack([np.isfinite(first[n]) for n in ("depth","lidar","radar")]),axis=0)
    assert np.array_equal(np.isfinite(first["fusion"]),union)
    assert np.array_equal(a,truth,equal_nan=True)
    with pytest.raises(ValueError):sr.observations(120)
    with pytest.raises(ValueError):sr.observations(0,severity=4)

def test_known_metric():
    r=sr.metric(np.array([1.,2.,np.nan]),np.array([2.,np.nan,3.]))
    assert r=={"coverage":.5,"rmse_m":1.,"mae_m":1.,"target_rays":2,"observed_rays":1}

def test_benchmark_manifest_and_coverage():
    a=sr.benchmark()
    assert a==sr.benchmark()
    assert len(a["rows"])==12
    for s in (1,2,3):
        rows={r["sensor"]:r for r in a["rows"] if r["severity"]==s}
        assert rows["fusion"]["coverage"]>=max(rows[n]["coverage"] for n in ("depth","lidar","radar"))
        assert rows["fusion"]["rmse_m"]>=0
    assert len(a["manifest_sha256"])==64
    json.dumps(a,allow_nan=False)
