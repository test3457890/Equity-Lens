"""Evidence-first assistant. No arbitrary prompts, dataset uploads, or remote endpoints."""
import json
import re
import http.client
import math

def percent(x,unit="%"):
    return "N/A" if x is None else f"{100*x:.2f}{unit}"

def explain(data):
    lines=["Deterministic evidence explanation (not an LLM).",f"Evidence mode: {data['mode']}; records: {data['n']:,}."]
    for m in data["models"]:
        lines.append(f"{m['name']}: accuracy {percent(m['overall']['accuracy'])}; maximum measured group FPR/FNR disparity {percent(m['eo_gap'],' pp')}.")
    if data["mode"]=="synthetic" and len(data["models"])>=3:
        a,b=data["models"][0],data["models"][2]
        lines.append(f"Compared with the first baseline, the final model changes accuracy by {percent(b['overall']['accuracy']-a['overall']['accuracy'],' pp')}.")
        if a["eo_gap"] is not None and b["eo_gap"] is not None:lines.append(f"Measured disparity changes by {percent(b['eo_gap']-a['eo_gap'],' pp')}.")
    lines.append("Group error rates and accuracy are different measurements. Missing or suppressed groups are not evidence of parity. Synthetic experiments do not validate real-world fairness; historical audits do not justify individual decisions.")
    return "\n\n".join(lines)

def synthetic_payload(data):
    if data.get("mode")!="synthetic":raise ValueError("Synthetic aggregate only")
    models=[]
    for i,m in enumerate(data["models"][:8],1):
        row={"model_index":i}
        for key,value in (("accuracy",m["overall"]["accuracy"]),("fpr_gap",m["fpr_gap"]),("fnr_gap",m["fnr_gap"]),("eo_gap",m["eo_gap"])):
            if value is not None and (type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=1):raise ValueError("Invalid aggregate")
            row[key]=value
        models.append(row)
    return {"synthetic":True,"models":models}

def request(method,path,payload=None):
    conn=http.client.HTTPConnection("127.0.0.1",11434,timeout=30)
    try:
        conn.request(method,path,body=None if payload is None else json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        res=conn.getresponse()
        if res.status!=200:raise ValueError("Local service did not return success")
        raw=res.read(256*1024+1)
        if len(raw)>256*1024:raise ValueError("Local response too large")
        return json.loads(raw)
    finally:conn.close()

def installed_models():
    """Explicit loopback discovery; reported digests are not independent verification."""
    tags=request("GET","/api/tags")
    if not isinstance(tags,dict) or not isinstance(tags.get("models"),list):raise ValueError("Invalid local model list")
    records=[]
    for entry in tags["models"][:100]:
        if not isinstance(entry,dict):continue
        name=entry.get("name")
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}",name) or "cloud" in name.lower():continue
        digest=entry.get("digest","")
        if not isinstance(digest,str) or not re.fullmatch(r"(?:sha256:)?[a-fA-F0-9]{64}",digest):digest=None
        size=entry.get("size")
        if type(size)!=int or size<0:size=None
        records.append({"name":name,"reported_digest":digest,"size_bytes":size,"license":"Unreviewed","integrity":"Reported by local service; not independently verified"})
    return records

def ollama(data,model):
    payload=synthetic_payload(data)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}",model) or "cloud" in model.lower():raise ValueError("Choose a local installed model tag")
    tags=request("GET","/api/tags")
    available={m.get("name") for m in tags.get("models",[]) if isinstance(m,dict)}
    if model not in available:raise ValueError("Model not installed; no auto-download")
    prompt="Explain these synthetic aggregate research metrics in plain language. Do not provide deployment advice, individual predictions, claims of certification, or invented facts. Describe tradeoffs and limitations. "+json.dumps(payload)
    result=request("POST","/api/generate",{"model":model,"prompt":prompt,"stream":False,"options":{"num_predict":256,"temperature":0}})
    answer=result.get("response")
    if not isinstance(answer,str) or not answer.strip() or len(answer)>16000:raise ValueError("Invalid model response")
    return "OPTIONAL LOCAL MODEL OUTPUT / UNVERIFIED\n"+answer.strip()+"\n\n"+explain(data)
