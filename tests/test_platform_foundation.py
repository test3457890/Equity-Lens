import sqlite3
import pytest
import projects
import evidence_assistant as ea
import audit
import validate_compas

def fixture():
    a={"mode":"synthetic","n":100,"models":[{"name":"Synthetic baseline","overall":{"accuracy":.7},"fpr_gap":.15,"fnr_gap":.1,"eo_gap":.15}]}
    return {"version":"0.5.0-alpha","audit":a,"learning":None,"stability":None,"inspections":{},"model_records":[],"road_symbols":None}

def test_store_roundtrip_and_delete(tmp_path):
    db=projects.ProjectStore(tmp_path/"local.sqlite3")
    d=fixture();key=db.save("First experiment",d)
    assert projects.ProjectStore(db.path).load(key)==d
    assert db.list()[0]["name"]=="First experiment"
    db.delete(key);assert not db.list()
    with pytest.raises(ValueError):db.load(key)
def test_corrupt_snapshot(tmp_path):
    db=projects.ProjectStore(tmp_path/"local.sqlite3")
    key=db.save("Test",fixture())
    with sqlite3.connect(db.path) as conn:conn.execute("UPDATE snapshots SET payload=? WHERE id=?",(b"{}",key))
    with pytest.raises(ValueError):db.load(key)
def test_assistant_payload_and_mock(monkeypatch):
    d=fixture()["audit"]
    d["models"][0]["name"]="PRIVATE VALUE"
    assert "PRIVATE VALUE" not in str(ea.synthetic_payload(d))
    calls=[]
    def mock(method,path,payload=None):
        calls.append((method,path,payload))
        if method=="GET":return {"models":[{"name":"local:1"}]}
        return {"response":"Synthetic evidence summary"}
    monkeypatch.setattr(ea,"request",mock)
    assert "UNVERIFIED" in ea.ollama(d,"local:1")
    assert "PRIVATE VALUE" not in str(calls)
    with pytest.raises(ValueError):ea.ollama(d,"example:cloud")
    with pytest.raises(ValueError):ea.ollama(dict(d,mode="historical"),"local:1")
def test_wrong_historical_blob(tmp_path):
    p=tmp_path/"wrong.csv";p.write_text("no,source\n")
    with pytest.raises(ValueError,match="Source differs"):validate_compas.validate(p)
