"""Reproduce aggregate historical audit with the exact published source; no download or raw export."""
import argparse,hashlib,json
from pathlib import Path
import audit
BLOB="d5c382e68132f84f5bf901c1c53ab875d447bebd"
EXPECTED={"tp":1733,"tn":2345,"fp":1018,"fn":1076}
def validate(path):
    p=Path(path)
    if not p.is_file() or p.stat().st_size>64*1024*1024:raise ValueError("Source missing or too large")
    raw=p.read_bytes()
    git_blob=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    if git_blob!=BLOB:raise ValueError("Source differs from recorded Git blob; use exact original CSV")
    r=audit.audit_historical(p)
    counts=r["models"][0]["overall"]
    if r["raw_n"]!=7214 or r["n"]!=6172 or any(counts[k]!=v for k,v in EXPECTED.items()):raise ValueError("Aggregate differs from independent reference calculation")
    return {"source_git_blob":git_blob,"source_sha256":r["source_sha256"],"raw_n":r["raw_n"],"filtered_n":r["n"],"overall":{k:counts[k] for k in ("tp","tn","fp","fn","accuracy","fpr","fnr")},"match":True}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("csv");a=p.parse_args()
    print(json.dumps(validate(a.csv),indent=2))
