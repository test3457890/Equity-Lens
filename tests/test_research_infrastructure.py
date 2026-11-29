import json
from unittest.mock import patch

import pytest

import projects
import evidence_assistant


def evidence():
    return {"version":"0.6.0-alpha","audit":{"mode":"synthetic","models":[{"name":"fixture"}]},
            "learning":[],"stability":[],"inspections":{},"model_records":[],"road_symbols":{}}


def test_backup_roundtrip(tmp_path):
    source=projects.ProjectStore(tmp_path/"original.db")
    source.save("Fixture",evidence())
    path=tmp_path/"backup.json"
    result=source.backup(path)
    assert result["count"]==1
    assert len(result["sha256"])==64
    with pytest.raises((ValueError,OSError)):
        source.backup(path)
    target=projects.ProjectStore(tmp_path/"recovered.db")
    assert target.import_backup(path)=={"imported":1,"skipped":0}
    assert target.import_backup(path)=={"imported":0,"skipped":1}
    assert target.load(target.list()[0]["id"])==evidence()


def test_backup_corruption(tmp_path):
    source=projects.ProjectStore(tmp_path/"original.db")
    source.save("Fixture",evidence())
    path=tmp_path/"backup.json"
    source.backup(path)
    data=json.loads(path.read_text())
    data["records"][0]["evidence"]["version"]="tampered"
    path.write_text(json.dumps(data))
    target=projects.ProjectStore(tmp_path/"recovered.db")
    with pytest.raises(ValueError):
        target.import_backup(path)
    assert not target.list()


def test_model_discovery():
    entries={"models":[{"name":"fixture:1","digest":"sha256:"+"a"*64,"size":123},
                       {"name":"fixture-cloud"},{"name":"bad/tag"},None,
                       {"name":"other:1","digest":"invalid","size":-1}]}
    with patch("evidence_assistant.request",return_value=entries) as request:
        result=evidence_assistant.installed_models()
        request.assert_called_once_with("GET","/api/tags")
    assert [m["name"] for m in result]==["fixture:1","other:1"]
    assert result[0]["reported_digest"]=="sha256:"+"a"*64
    assert result[1]["reported_digest"] is None
    assert result[1]["size_bytes"] is None
    assert result[0]["license"]=="Unreviewed"
