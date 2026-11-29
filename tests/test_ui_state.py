import json
import threading
import pytest
import ui_state
import advanced_vision
import localization_lab
import sensor_research

def test_preferences_and_log(tmp_path,monkeypatch):
    s=ui_state.LocalState(tmp_path)
    assert s.theme()=="Light"
    s.save_theme("Dark")
    assert ui_state.LocalState(tmp_path).theme()=="Dark"
    with pytest.raises(ValueError):s.save_theme("Unknown")
    s.record("START","Synthetic fixture")
    log=tmp_path/"diagnostics.jsonl"
    data=json.loads(log.read_text().splitlines()[0])
    assert data["event"]=="START" and data["message"]=="Synthetic fixture"
    monkeypatch.setattr(ui_state,"MAX_LOG",log.stat().st_size+1)
    s.record("PASS","Synthetic fixture")
    assert (tmp_path/"diagnostics.previous.jsonl").exists()
    assert json.loads(log.read_text())["event"]=="PASS"
    with pytest.raises(ValueError):s.record("START","bad\nline")
    (tmp_path/"settings.json").write_text("not json")
    assert s.theme()=="Light"

@pytest.mark.parametrize("benchmark",[advanced_vision.benchmark,localization_lab.benchmark,sensor_research.benchmark])
def test_cancel_checkpoint(benchmark):
    event=threading.Event();event.set()
    with pytest.raises(InterruptedError):benchmark(cancel=event)
