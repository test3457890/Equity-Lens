import json,hashlib
import pytest
import inspection
import perception

def test_csv_no_values(tmp_path):
    p=tmp_path/"sample.csv";p.write_text("email,measurement\nprivate@example.invalid,1\n,2\n")
    r=inspection.scan_csv(p);assert r["rows"]==2 and r["pattern_hits"]==1 and r["columns"][0]["missing"]==1
    assert "private@example.invalid" not in str(r) and "email" not in str(r)
def test_csv_reject_ragged(tmp_path):
    p=tmp_path/"bad.csv";p.write_text("a,b\n1\n")
    with pytest.raises(ValueError):inspection.scan_csv(p)
def test_notebook_never_executes(tmp_path):
    p=tmp_path/"n.ipynb";p.write_text(json.dumps({"cells":[{"cell_type":"code","source":["raise Exception('private')"],"outputs":[{"text":"secret"}]}]}))
    r=inspection.notebook_file(p);assert r["code_cells"]==r["output_entries"]==1 and "secret" not in str(r) and "private" not in str(r)
def test_model_inspection(tmp_path):
    p=tmp_path/"t.safetensors";h=json.dumps({"x":{"dtype":"F32","shape":[1],"data_offsets":[0,4]}}).encode();p.write_bytes(len(h).to_bytes(8,"little")+h+b"\x00"*4)
    r=inspection.model_file(p);assert r["tensors"]==1 and r["sha256"]==hashlib.sha256(p.read_bytes()).hexdigest()
    p.write_bytes(p.read_bytes()[:-1])
    with pytest.raises(ValueError):inspection.model_file(p)
    p=tmp_path/"unsafe.pkl";p.write_bytes(b"fixture")
    with pytest.raises(ValueError):inspection.model_file(p)
def test_export(tmp_path):
    p=tmp_path/"out.json";digest=inspection.write_evidence(p,{"rows":2});assert digest==hashlib.sha256(p.read_bytes()).hexdigest() and json.loads(p.read_bytes())=={"rows":2}
def test_road_symbols():
    r=perception.benchmark();assert len(r["conditions"])==4 and r["conditions"][0]["accuracy"]>=.8
    assert all(sum(map(sum,x["confusion"]))==300 for x in r["conditions"])
