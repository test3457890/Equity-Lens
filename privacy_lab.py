"""Local bounded privacy research. No raw input in reports; no automatic publication."""
import csv
import hashlib
import io
import json
import math
import os
import struct
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
import inspection

MISSING={"","na","n/a","null","nan"}
MIN_GROUP=25
MAX_IMAGE_PIXELS=12_000_000

def schema(path):
    p=inspection.bounded(path);seen=set();duplicate=0;rows=0
    with p.open("r",encoding="utf-8-sig",newline="") as f:
        reader=csv.reader(f,strict=True);header=next(reader,[])
        if not header or len(header)>256:raise ValueError("Missing or oversized CSV header")
        cols=[{"index":i+1,"missing":0,"numeric":0,"text":0,"sensitive_header":bool(inspection.SENSITIVE_HEADER.search(k)),"pattern_hits":0} for i,k in enumerate(header)]
        for row in reader:
            if len(row)!=len(cols):raise ValueError("Inconsistent row width")
            rows+=1
            if rows>100000:raise ValueError("Row limit exceeded")
            key=hashlib.sha256(json.dumps(row,ensure_ascii=False).encode()).digest()
            if key in seen:duplicate+=1
            seen.add(key)
            for c,v in zip(cols,row):
                v=v.strip()
                if v.lower() in MISSING:c["missing"]+=1;continue
                try:
                    number=float(v)
                    if math.isfinite(number):c["numeric"]+=1
                    else:c["text"]+=1
                except ValueError:c["text"]+=1
                if any(pat.search(v) for pat in inspection.PATTERNS):c["pattern_hits"]+=1
    for c in cols:c["mixed_type"]=bool(c["numeric"] and c["text"])
    return {"mode":"bounded schema scan","rows":rows,"duplicate_rows":duplicate,"column_count":len(cols),"columns":cols,
            "limitation":"Heuristics only; no raw values or headers retained. Duplicate rows count occurrences beyond the first."}

def minimize(path,indices):
    """Explicit numeric allowlist; output only counts, never row values, extrema or means."""
    if not indices or any(type(i)!=int or i<1 for i in indices) or len(set(indices))!=len(indices):raise ValueError("Choose unique one-based column indices")
    report=schema(path);by={c["index"]:c for c in report["columns"]};out=[]
    for i in indices:
        c=by.get(i)
        if c is None or c["sensitive_header"] or c["pattern_hits"] or c["text"]:raise ValueError("Selected column is missing, sensitive or not strictly numeric")
        if c["numeric"]<MIN_GROUP:raise ValueError("Selected column has fewer than 25 nonmissing numeric values")
        out.append({"column_index":i,"nonmissing_count":c["numeric"],"missing_count":c["missing"]})
    return {"mode":"numeric aggregate minimization","selected_columns":len(out),"excluded_columns":report["column_count"]-len(out),"counts":out,
            "limitation":"Count-only output, no row data. Small-cell rule is not an anonymity guarantee; human review required."}

def notebook_copy(source,dest):
    p=inspection.bounded(source);d=json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(d,dict) or d.get("nbformat")!=4 or not isinstance(d.get("cells"),list) or len(d["cells"])>10000:raise ValueError("Expected notebook v4")
    cells=[];removed=0
    for c in d["cells"]:
        if not isinstance(c,dict) or c.get("cell_type") not in {"code","markdown","raw"} or not isinstance(c.get("outputs",[]),list):raise ValueError("Malformed cell")
        src=c.get("source",[])
        if not (isinstance(src,str) or isinstance(src,list) and all(isinstance(x,str) for x in src)):raise ValueError("Invalid notebook source")
        cell={"cell_type":c["cell_type"],"source":src,"metadata":{}}
        if c["cell_type"]=="code":cell.update(outputs=[],execution_count=None);removed+=len(c.get("outputs",[]))
        cells.append(cell)
    obj={"nbformat":4,"nbformat_minor":4,"metadata":{},"cells":cells}
    payload=json.dumps(obj,ensure_ascii=False,indent=1).encode()
    verify=lambda raw: json.loads(raw)==obj
    digest=publish_new(p,dest,payload,verify,".ipynb")
    return {"mode":"notebook metadata/output removal","cells":len(cells),"outputs_removed":removed,"sha256":digest,
            "limitation":"Code and markdown source retained and may contain private information. Not anonymized; never executed."}

def publish_new(source,destination,payload,verify,suffix):
    """Write verified new file only; never overwrite source or existing output."""
    source=Path(source);dest=Path(destination)
    if dest.suffix.lower()!=suffix or dest.resolve()==source.resolve() or dest.exists() or dest.is_symlink():raise ValueError("Choose a new output file with the required extension")
    if not verify(payload):raise ValueError("Pre-export verification failed")
    tmp=None;created=False
    try:
        with tempfile.NamedTemporaryFile(dir=dest.parent,prefix=".equity-",delete=False) as f:
            tmp=Path(f.name);f.write(payload);f.flush();os.fsync(f.fileno())
        if not verify(tmp.read_bytes()):raise ValueError("Temporary output verification failed")
        # Hard link is exclusive and atomic; unsupported filesystem fails closed.
        os.link(tmp,dest);created=True
        raw=dest.read_bytes()
        if raw!=payload or not verify(raw):raise ValueError("Final output verification failed")
        return hashlib.sha256(raw).hexdigest()
    except Exception:
        if created:dest.unlink(missing_ok=True)
        raise
    finally:
        if tmp is not None:tmp.unlink(missing_ok=True)

def read_image(path):
    p=inspection.bounded(path)
    with Image.open(p,formats=["JPEG","PNG"]) as im:
        if im.format not in {"JPEG","PNG"} or im.width*im.height>MAX_IMAGE_PIXELS or getattr(im,"n_frames",1)!=1:raise ValueError("Only bounded single-frame JPEG/PNG supported")
        return ImageOps.exif_transpose(im).convert("RGB").copy()

def redacted(im,rectangles):
    clean=Image.new("RGB",im.size);clean.paste(im.convert("RGB"))
    d=ImageDraw.Draw(clean)
    for rect in rectangles:
        if len(rect)!=4 or any(type(v)!=int for v in rect):raise ValueError("Invalid rectangle")
        a,b,c,e=rect
        if not 0<=a<c<=im.width or not 0<=b<e<=im.height:raise ValueError("Rectangle outside image")
        d.rectangle((a,b,c-1,e-1),fill=(0,0,0))
    return clean

def verified_png(raw,expected):
    # Reject ancillary metadata chunks; verify every decoded RGB pixel.
    if raw[:8]!=b"\x89PNG\r\n\x1a\n":return False
    pos=8;types=[]
    while pos+12<=len(raw):
        n=struct.unpack(">I",raw[pos:pos+4])[0];typ=raw[pos+4:pos+8];end=pos+12+n
        if end>len(raw) or typ not in {b"IHDR",b"IDAT",b"IEND"}:return False
        types.append(typ);pos=end
        if typ==b"IEND":break
    if pos!=len(raw) or not types or types[0]!=b"IHDR" or types[-1]!=b"IEND":return False
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        return im.mode=="RGB" and im.size==expected.size and im.tobytes()==expected.tobytes()

def image_fingerprint(im):
    return hashlib.sha256(str(im.size).encode()+im.tobytes()).hexdigest()

def image_export(source,dest,rectangles,expected_pixels=None):
    im=read_image(source)
    if expected_pixels is not None and image_fingerprint(im)!=expected_pixels:
        raise ValueError("Source pixels changed after review; review again")
    clean=redacted(im,rectangles);buf=io.BytesIO();clean.save(buf,format="PNG")
    digest=publish_new(source,dest,buf.getvalue(),lambda raw:verified_png(raw,clean),".png")
    return {"mode":"verified opaque PNG export","width":clean.width,"height":clean.height,"rectangles":len(rectangles),"sha256":digest,"metadata_chunks":"none beyond required PNG chunks",
            "limitation":"Manual selected regions only; no OCR, face, QR or object detection. Unselected pixels may remain sensitive."}

def fixture_image():
    from vehicle_lab import generate,PATCH
    im=generate(42,"test",3)[0].image;rect=(PATCH[0],PATCH[1],PATCH[2]+1,PATCH[3]+1)
    return im,redacted(im,[rect])

def image_quality(before, after, rectangles):
    """Deterministic pixel utility and selected-region residual checks."""
    if before.size != after.size or before.mode != "RGB" or after.mode != "RGB":
        raise ValueError("Expected matching RGB images")
    import numpy as np
    a=np.asarray(before,dtype=np.int16);b=np.asarray(after,dtype=np.int16)
    delta=a.astype(np.float64)-b
    mse=float(np.mean(delta**2))
    mask=np.zeros((before.height,before.width),dtype=bool)
    for rect in rectangles:
        if len(rect)!=4 or any(type(v)!=int for v in rect):raise ValueError("Invalid rectangle")
        x1,y1,x2,y2=rect
        if not 0<=x1<x2<=before.width or not 0<=y1<y2<=before.height:raise ValueError("Invalid rectangle bounds")
        mask[y1:y2,x1:x2]=True
    return {"rgb_mse":mse,"psnr_db":10*math.log10(255**2/mse) if mse else None,
            "changed_pixels":int(np.count_nonzero(np.any(a!=b,axis=2))),
            "selected_pixels":int(mask.sum()),
            "nonopaque_selected_pixels":int(np.count_nonzero(np.any(b[mask]!=0,axis=1))),
            "changed_unselected_pixels":int(np.count_nonzero(np.any(a[~mask]!=b[~mask],axis=1))),
            "limitation":"Pixel metrics and black-region verification only; no claim that all sensitive information was detected."}

def benchmark():
    """Measure detection on planted fake values and the synthetic image transform."""
    positives=["demo@example.invalid","123-45-6789","ghp_"+"A"*24,"sk-"+"B"*20]
    negatives=["sample measurement","47.3","road symbol","no identifier"]
    pred=lambda value:any(p.search(value) for p in inspection.PATTERNS)
    tp=sum(pred(v) for v in positives);fp=sum(pred(v) for v in negatives)
    before,after=fixture_image();buf=io.BytesIO();after.save(buf,format="PNG")
    from vehicle_lab import PATCH
    quality=image_quality(before,after,[(PATCH[0],PATCH[1],PATCH[2]+1,PATCH[3]+1)])
    return {"mode":"synthetic privacy verification","tp":tp,"fn":len(positives)-tp,"fp":fp,"tn":len(negatives)-fp,"png_verified":verified_png(buf.getvalue(),after),"image_quality":quality,
            "limitation":"Eight authored toy strings and one synthetic image only. Not a real-world detector benchmark or privacy guarantee."}


def disclosure_report(path,indices,widths,minimum=25):
    """Compare exact and binned joint equivalence-class sizes without emitting rows or keys."""
    from collections import Counter
    from decimal import Decimal,InvalidOperation,ROUND_FLOOR,localcontext
    if not indices or len(indices)>8 or len(indices)!=len(widths) or len(set(indices))!=len(indices):
        raise ValueError("Choose 1 to 8 distinct numeric columns and one width per column")
    if any(type(i)!=int or not 1<=i<=256 for i in indices) or type(minimum)!=int or not 2<=minimum<=1000:
        raise ValueError("Invalid column index or group threshold")
    def number(value):
        if len(str(value))>64:raise ValueError("Numeric input too long")
        try:d=Decimal(str(value))
        except InvalidOperation as exc:raise ValueError("Expected numeric values") from exc
        if not d.is_finite() or abs(d)>Decimal("1e12") or (d and d.adjusted()<-12):
            raise ValueError("Numeric magnitude outside supported bounds")
        return d
    bins=[number(w) for w in widths]
    if any(w<=0 for w in bins):raise ValueError("Bin widths must be positive")
    p=inspection.bounded(path)
    if p.is_symlink():raise ValueError("Symlink input refused")
    exact=Counter();coarse=Counter();rows=missing=0
    with p.open("r",encoding="utf-8-sig",newline="") as stream,localcontext() as ctx:
        ctx.prec=48
        reader=csv.reader(stream,strict=True);header=next(reader,[])
        if not header or len(header)>256 or max(indices)>len(header):raise ValueError("Invalid CSV header")
        if any(inspection.SENSITIVE_HEADER.search(header[i-1]) for i in indices):
            raise ValueError("Sensitive column selected")
        for row in reader:
            rows+=1
            if rows>100000 or len(row)!=len(header):raise ValueError("CSV row limit or malformed width")
            raw=[row[i-1].strip() for i in indices]
            if any(any(p.search(v) for p in inspection.PATTERNS) for v in raw):
                raise ValueError("Sensitive pattern in selected column")
            values=[None if v.lower() in MISSING else number(v) for v in raw]
            if any(v is None for v in values):missing+=1;continue
            key=tuple(values)
            grouped=tuple(int((v/w).to_integral_value(rounding=ROUND_FLOOR)) for v,w in zip(values,bins))
            exact[key]+=1;coarse[grouped]+=1
    included=rows-missing
    if included<minimum:raise ValueError("Insufficient complete rows for chosen group threshold")
    def summary(counter):
        sizes=list(counter.values());small=sum(v for v in sizes if v<minimum)
        return {"groups":len(sizes),"singleton_rows":sum(v==1 for v in sizes),
                "small_groups":sum(v<minimum for v in sizes),"rows_in_small_groups":small,
                "small_row_fraction":small/included}
    return {"mode":"joint numeric disclosure-risk simulation","selected_columns":len(indices),
            "minimum_group_size":minimum,"complete_rows":included,"excluded_missing_rows":missing,
            "comparison":[dict(summary(exact),name="Exact numeric values"),dict(summary(coarse),name="Generalized numeric bins")],
            "limitation":"Local aggregate equivalence-class counts only. No group keys, row values or generalized dataset exported. Missing rows excluded; unselected fields and outside information may re-identify people. No anonymity guarantee or differential privacy."}
