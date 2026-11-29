from PIL import Image
import pytest
import traffic_datasets as td

def make_split(root,split,name,color,box="0;0;7;7"):
    folder=root/split
    folder.mkdir()
    Image.new("RGB",(8,8),color).save(folder/name,format="PPM")
    (folder/"GT-local.csv").write_text(";".join(td.GTSRB_FIELDS)+"\n"+f"{name};8;8;{box};2\n")
    return folder

def test_gtsrb_tracks_and_exact_duplicates(tmp_path):
    make_split(tmp_path,"train","00001_00000.ppm","red")
    make_split(tmp_path,"validation","00001_00001.ppm","red")
    make_split(tmp_path,"test","00002.ppm","green")
    result=td.inspect_gtsrb(tmp_path)
    val=result["splits"][1]
    assert val["cross_split_duplicate_pixels"]==1
    assert val["cross_split_track_rows"]==1
    assert result["leakage_check"]=="FAIL"
    assert str(tmp_path) not in str(result)

def test_gtsrb_valid_and_invalid(tmp_path):
    make_split(tmp_path,"train","00001_00000.ppm","red")
    folder=make_split(tmp_path,"validation","00002_00000.ppm","blue")
    make_split(tmp_path,"test","00003.ppm","green")
    assert td.inspect_gtsrb(tmp_path)["leakage_check"].startswith("No exact")
    (folder/"GT-local.csv").write_text(";".join(td.GTSRB_FIELDS)+"\n../00002.ppm;8;8;0;0;7;7;2\n")
    with pytest.raises(ValueError):
        td.inspect_gtsrb(tmp_path)

def test_gtsdb_boxes(tmp_path):
    Image.new("RGB",(10,10),"blue").save(tmp_path/"00001.ppm",format="PPM")
    ann=tmp_path/"gt.txt";ann.write_text("00001.ppm;1;2;8;9;2\n00001.ppm;1;2;8;9;2\n")
    r=td.inspect_gtsdb(ann)
    assert r["annotated_images"]==1 and r["duplicate_annotations"]==1
    ann.write_text("00001.ppm;1;2;8;10;2\n")
    with pytest.raises(ValueError):
        td.inspect_gtsdb(ann)
