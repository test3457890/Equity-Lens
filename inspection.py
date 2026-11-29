"""Bounded, local metadata and aggregate inspections. Never run imported code or models."""
import csv
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

LIMIT=32*1024*1024
MODEL_LIMIT=512*1024*1024
SENSITIVE_HEADER=re.compile(r"(?:email|e_mail|phone|mobile|address|ssn|social_security|password|secret|token|api_key|birth|dob|first_name|last_name|full_name|license|passport)",re.I)
PATTERNS=[re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",re.I),re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b")]
def bounded(path,limit=LIMIT):
    p=Path(path)
    if not p.is_file() or p.stat().st_size>limit:raise ValueError("Missing file or size limit exceeded")
    return p
def digest_file(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for data in iter(lambda:f.read(1024*1024),b""):h.update(data)
    return h.hexdigest()
def scan_csv(path):
    p=bounded(path);rows=0;flags=[]
    with p.open("r",encoding="utf-8-sig",newline="") as f:
        reader=csv.reader(f,strict=True)
        header=next(reader,[])
        if not header or len(header)>256:raise ValueError("Missing header or too many columns")
        flags=[{"index":i+1,"missing":0,"sensitive_header":bool(SENSITIVE_HEADER.search(k)),"pattern_hits":0} for i,k in enumerate(header)]
        for row in reader:
            if len(row)!=len(flags):raise ValueError("Inconsistent CSV row width")
            rows+=1
            if rows>100000:raise ValueError("CSV row limit exceeded")
            for value,flag in zip(row,flags):
                if not value.strip() or value.strip().lower() in {"na","n/a","null","nan"}:flag["missing"]+=1
                elif any(pat.search(value) for pat in PATTERNS):flag["pattern_hits"]+=1
    return {"mode":"csv aggregate inspection","rows":rows,"column_count":len(flags),"sensitive_header_count":sum(c["sensitive_header"] for c in flags),"pattern_hits":sum(c["pattern_hits"] for c in flags),"columns":flags,"limitation":"Heuristic only; no privacy guarantee. Column names and raw values omitted."}
def notebook_file(path):
    p=bounded(path)
    if p.suffix.lower()!=".ipynb":raise ValueError("Expected a Jupyter notebook")
    d=json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(d,dict) or not isinstance(d.get("cells"),list) or len(d["cells"])>10000:raise ValueError("Unsupported notebook structure")
    cells=d["cells"]
    if any(not isinstance(c,dict) or not isinstance(c.get("outputs",[]),list) for c in cells):raise ValueError("Malformed cell")
    return {"mode":"notebook structure only","bytes":p.stat().st_size,"cells":len(cells),"code_cells":sum(c.get("cell_type")=="code" for c in cells),"markdown_cells":sum(c.get("cell_type")=="markdown" for c in cells),"output_entries":sum(len(c.get("outputs",[])) for c in cells),"limitation":"No code or output content read into results; nothing executed."}
def model_file(path):
    p=bounded(path,MODEL_LIMIT);suffix=p.suffix.lower()
    if suffix not in {".onnx",".safetensors"}:raise ValueError("Only ONNX or safetensors metadata inspection supported")
    size=p.stat().st_size
    report={"format":suffix[1:],"bytes":size,"sha256":digest_file(p),"inspection":"Hash only; content not loaded"}
    if suffix==".safetensors":
        with p.open("rb") as f:
            head=f.read(8)
            n=int.from_bytes(head,"little")
            if len(head)!=8 or n<2 or n>min(size-8,8*1024*1024):raise ValueError("Invalid safetensors header size")
            d=json.loads(f.read(n))
        if not isinstance(d,dict):raise ValueError("Invalid header")
        intervals=[];sizes={"BOOL":1,"U8":1,"I8":1,"I16":2,"U16":2,"F16":2,"BF16":2,"I32":4,"U32":4,"F32":4,"I64":8,"U64":8,"F64":8}
        for k,v in d.items():
            if k=="__metadata__":continue
            if not isinstance(v,dict) or v.get("dtype") not in sizes:raise ValueError("Unsupported tensor descriptor")
            shape=v.get("shape");offsets=v.get("data_offsets")
            if not isinstance(shape,list) or len(shape)>16 or any(type(x)!=int or x<0 or x>1000000000 for x in shape):raise ValueError("Invalid shape")
            if not isinstance(offsets,list) or len(offsets)!=2 or any(type(x)!=int for x in offsets):raise ValueError("Invalid offsets")
            a,b=offsets;count=sizes[v["dtype"]]
            for x in shape:count*=x
            if not 0<=a<=b<=size-8-n or b-a!=count:raise ValueError("Invalid tensor extent")
            intervals.append((a,b))
        cursor=0
        for a,b in sorted(intervals):
            if a!=cursor:raise ValueError("Overlapping or non-contiguous tensor data")
            cursor=b
        if cursor!=size-8-n:raise ValueError("Unexpected trailing tensor data")
        report.update(tensors=len(intervals),inspection="Basic tensor extents checked; no inference")
    return report
def write_evidence(path,evidence):
    dest=Path(path);payload=json.dumps(evidence,indent=2,allow_nan=False).encode("utf-8")
    expected=hashlib.sha256(payload).hexdigest()
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=dest.parent,prefix=".equity-",suffix=".tmp",delete=False) as f:
            tmp=Path(f.name);f.write(payload);f.flush();os.fsync(f.fileno())
        if digest_file(tmp)!=expected:raise ValueError("Temporary file verification failed")
        os.replace(tmp,dest)
        if digest_file(dest)!=expected:raise ValueError("Final file verification failed")
        return expected
    finally:
        if tmp is not None and tmp.exists():tmp.unlink()
