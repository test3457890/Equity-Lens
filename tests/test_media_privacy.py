import wave
import pytest
import media_privacy

@pytest.mark.parametrize("width,sample,silence",[(1,b"\x90",b"\x80"),(2,b"\x01\x02",b"\x00\x00")])
def test_mute(tmp_path,width,sample,silence):
    src=tmp_path/"source.wav";dst=tmp_path/"out.wav"
    with wave.open(str(src),"wb") as w:
        w.setparams((2,width,8000,8000,"NONE","not compressed"))
        w.writeframes(sample*16000)
    original=src.read_bytes()
    assert media_privacy.inspect_wav(src)["duration_seconds"]==1
    report=media_privacy.mute_wav(src,dst,[(.25,.5),(.375,.75)])
    assert report["muted_frames"]==4000
    assert src.read_bytes()==original
    with wave.open(str(dst),"rb") as w:
        assert w.readframes(8000)==sample*4000+silence*8000+sample*4000
    with pytest.raises((ValueError,OSError)):
        media_privacy.mute_wav(src,dst,[(0,.1)])
    with pytest.raises(ValueError):
        media_privacy.mute_wav(src,tmp_path/"bad.wav",[(.9,1.1)])

def test_invalid(tmp_path):
    src=tmp_path/"bad.wav";src.write_bytes(b"not audio")
    with pytest.raises((wave.Error,EOFError,ValueError)):
        media_privacy.inspect_wav(src)
