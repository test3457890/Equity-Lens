import hashlib,json
import pytest
from PIL import Image
import vehicle_lab as v
import privacy_lab as p

def test_manifest_and_disjoint_splits():
    a=v.generate(42,"train",9);b=v.generate(42,"test",9)
    assert not ({s.ident for s in a}&{s.ident for s in b})
    assert v.manifest(a)==v.manifest(v.generate(42,"train",9))
    assert v.manifest(a)!=v.manifest(b)
    assert all(s.image.size==v.SIZE and 0<=s.label<3 for s in a)
def test_vehicle_benchmark():
    r=v.benchmark()
    assert len(r["models"])==2
    for m in r["models"]:
        assert len(m["conditions"])==len(v.CONDITIONS)
        assert m["conditions"][0]["accuracy"]>=.70
        for c in m["conditions"]:
            assert c["n"]==150 and sum(map(sum,c["confusion"]))==150
            assert 0<=c["coverage"]<=1 and len(c["per_class"])==3
        assert abs(m["privacy_accuracy_delta"])<1e-12
def test_schema_and_minimize(tmp_path):
    f=tmp_path/"sample.csv";f.write_text("email,measurement,mixed\n"+"".join(f"demo@example.invalid,{i},x\n" for i in range(30))+"demo@example.invalid,1,x\n")
    r=p.schema(f);assert r["duplicate_rows"]==1 and r["rows"]==31 and r["columns"][0]["pattern_hits"]==31
    assert "demo@example.invalid" not in str(r) and "email" not in str(r)
    assert p.minimize(f,[2])["counts"][0]["nonmissing_count"]==31
    with pytest.raises(ValueError):p.minimize(f,[1])
    with pytest.raises(ValueError):p.minimize(f,[3])
def test_minimum_and_mixed(tmp_path):
    f=tmp_path/"x.csv";f.write_text("n\n1\ntext\n")
    assert p.schema(f)["columns"][0]["mixed_type"]
    with pytest.raises(ValueError):p.minimize(f,[1])
def test_notebook_new_copy(tmp_path):
    source=tmp_path/"original.ipynb";dest=tmp_path/"copy.ipynb"
    source.write_text(json.dumps({"nbformat":4,"metadata":{"private":"x"},"cells":[{"cell_type":"code","source":["print(1)"],"outputs":[{"text":"secret"}],"metadata":{"x":1},"execution_count":9}]}))
    original=source.read_bytes();r=p.notebook_copy(source,dest)
    assert source.read_bytes()==original and r["outputs_removed"]==1 and "secret" not in dest.read_text()
    with pytest.raises(ValueError):p.notebook_copy(source,dest)
def test_image_verification_and_no_overwrite(tmp_path):
    source=tmp_path/"original.png";dest=tmp_path/"copy.png"
    from PIL.PngImagePlugin import PngInfo
    info=PngInfo();info.add_text("test","private synthetic marker")
    Image.new("RGB",(32,24),(200,150,100)).save(source,pnginfo=info)
    old=source.read_bytes();r=p.image_export(source,dest,[(1,2,10,12)])
    assert source.read_bytes()==old and r["sha256"]==hashlib.sha256(dest.read_bytes()).hexdigest()
    with Image.open(dest) as im:
        assert im.getpixel((1,2))==(0,0,0) and im.getpixel((10,12))==(200,150,100)
        assert "test" not in im.info
    with pytest.raises(ValueError):p.image_export(source,dest,[])
    with pytest.raises(ValueError):p.image_export(source,tmp_path/"bad.png",[(-1,0,3,3)])
def test_toy_privacy():
    r=p.benchmark();assert r["tp"]==4 and r["fn"]==r["fp"]==0 and r["png_verified"]
