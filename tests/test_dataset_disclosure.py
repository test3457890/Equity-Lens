import pytest
import privacy_lab as p

def test_generalization_known_answer(tmp_path):
    path=tmp_path/"data.csv";path.write_text("measurement,other\n"+"".join(f"{i},0\n" for i in range(30))+"na,0\n")
    r=p.disclosure_report(path,[1],[10],5)
    assert r["complete_rows"]==30 and r["excluded_missing_rows"]==1
    assert r["comparison"][0]["singleton_rows"]==30
    assert r["comparison"][0]["rows_in_small_groups"]==30
    assert r["comparison"][1]["groups"]==3
    assert r["comparison"][1]["rows_in_small_groups"]==0
    assert "measurement" not in str(r)

def test_negative_decimal_and_joint_grouping(tmp_path):
    path=tmp_path/"data.csv";path.write_text("x,y\n-1.2,0\n-1.1,0\n0.1,0\n0.2,1\n")
    r=p.disclosure_report(path,[1,2],["1","1"],2)
    assert r["comparison"][0]["groups"]==4
    assert r["comparison"][1]["groups"]==3
    assert r["comparison"][1]["rows_in_small_groups"]==2

def test_reject_invalid_and_sensitive_input(tmp_path):
    path=tmp_path/"data.csv";path.write_text("email,x\nname@example.invalid,1\nname@example.invalid,2\n")
    for indices,widths in (([1],[1]),([2],[0]),([2],[float("inf")]),([2,2],[1,1])):
        with pytest.raises(ValueError):p.disclosure_report(path,indices,widths,2)
    path.write_text("x\n1\n1e999999\n")
    with pytest.raises(ValueError):p.disclosure_report(path,[1],[1],2)
