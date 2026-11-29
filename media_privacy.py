"""Local PCM WAV only. No speech recognition, video or automatic privacy detection."""
import io
import math
import wave
import struct
from pathlib import Path
import inspection
import privacy_lab

def read_pcm(path):
    p=inspection.bounded(path)
    with wave.open(str(p),"rb") as w:
        channels,width,rate,count=w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes()
        if channels not in (1,2) or width not in (1,2,3,4) or not 8000<=rate<=192000 or count<=0 or count*width*channels>inspection.LIMIT:
            raise ValueError("Unsupported PCM configuration")
        if w.getcomptype()!="NONE":raise ValueError("Only uncompressed PCM supported")
        pcm=w.readframes(count)
        if len(pcm)!=count*width*channels:raise ValueError("Truncated PCM")
    return (channels,width,rate,count),pcm

def inspect_wav(path):
    (channels,width,rate,count),_=read_pcm(path)
    return {"mode":"local PCM WAV inspection","channels":channels,"bits_per_sample":width*8,
            "sample_rate":rate,"frames":count,"duration_seconds":count/rate,
            "limitation":"PCM only; no speech, embedded text or comprehensive metadata inspection."}

def mute_wav(source,destination,ranges):
    """Ranges are reviewed start/end seconds. Preserve original, mute full intersecting frames."""
    params,pcm=read_pcm(source)
    channels,width,rate,count=params
    if not isinstance(ranges,(list,tuple)) or len(ranges)>1000:raise ValueError("Invalid ranges")
    stride=channels*width
    silence=(b"\x80" if width==1 else b"\x00"*width)*channels
    frames=[]
    for pair in ranges:
        if not isinstance(pair,(list,tuple)) or len(pair)!=2:raise ValueError("Invalid interval")
        a,b=pair
        if any(type(v) not in (int,float) or not math.isfinite(v) for v in pair) or not 0<=a<b<=count/rate:raise ValueError("Interval outside duration")
        frames.append((max(0,math.floor(a*rate)),min(count,math.ceil(b*rate))))
    merged=[]
    for a,b in sorted(frames):
        if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
        else:merged.append((a,b))
    output=bytearray(pcm)
    for a,b in merged:output[a*stride:b*stride]=silence*(b-a)
    buffer=io.BytesIO()
    with wave.open(buffer,"wb") as w:
        w.setparams((channels,width,rate,count,"NONE","not compressed"))
        w.writeframes(output)
    expected=bytes(output)
    def verify(raw):
        # The stdlib writer emits a canonical 44-byte PCM header, plus data only.
        if len(raw)!=44+len(expected) or raw[:4]!=b"RIFF" or raw[8:16]!=b"WAVEfmt " or raw[36:40]!=b"data":return False
        if struct.unpack_from("<I",raw,4)[0]!=len(raw)-8 or struct.unpack_from("<I",raw,40)[0]!=len(expected):return False
        with wave.open(io.BytesIO(raw),"rb") as w:
            return (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==params and w.readframes(count)==expected
    digest=privacy_lab.publish_new(Path(source),destination,buffer.getvalue(),verify,".wav")
    return {"mode":"verified PCM WAV mute export","frames":count,"muted_frames":sum(b-a for a,b in merged),
            "sha256":digest,"limitation":"Reviewed ranges only; no speech detection, no privacy guarantee. Output contains canonical PCM header and audio data."}
