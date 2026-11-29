"""Toy 2-D range-sensor research. No vehicle control, live capture, or CARLA runtime."""
import hashlib
import json
import numpy as np

ANGLES=np.linspace(-np.pi/4,np.pi/4,61)
MAX_RANGE=60.0

def scene(frame):
    if type(frame)!=int or not 0<=frame<120:raise ValueError("Frame outside bounded scenario")
    # Static obstacle and independently scripted synthetic vehicle-sized rectangles.
    return [(16+frame*.05,19+frame*.05,-3.,-1.),(27.,29.,4.,7.)]

def truth_ranges(frame):
    directions=np.stack((np.cos(ANGLES),np.sin(ANGLES)),axis=1)
    out=np.full(len(ANGLES),np.nan)
    for i,(dx,dy) in enumerate(directions):
        hits=[]
        for xmin,xmax,ymin,ymax in scene(frame):
            intervals=[]
            for d,lo,hi in ((dx,xmin,xmax),(dy,ymin,ymax)):
                if abs(d)<1e-12:
                    if not lo<=0<=hi:break
                    intervals.append((-np.inf,np.inf))
                else:intervals.append(tuple(sorted((lo/d,hi/d))))
            if len(intervals)!=2:continue
            entry=max(0.,intervals[0][0],intervals[1][0])
            exit=min(intervals[0][1],intervals[1][1])
            if entry<=exit and entry<=MAX_RANGE:hits.append(entry)
        if hits:out[i]=min(hits)
    return out

def observations(frame,seed=42,severity=1):
    if type(severity)!=int or severity not in (1,2,3):raise ValueError("Invalid severity")
    truth=truth_ranges(frame)
    rng=np.random.default_rng(np.random.SeedSequence([seed,frame,severity]))
    result={}
    for name,sigma,missing in (("depth",.45,.08),("lidar",.2,.10),("radar",1.0,.12)):
        reading=truth+rng.normal(0,sigma*severity,len(truth))
        reading[rng.random(len(truth))<min(.95,missing*severity)]=np.nan
        reading=np.clip(reading,0,MAX_RANGE)
        result[name]=reading
    stack=np.stack([result["depth"],result["lidar"],result["radar"]])
    weights=np.array([1/.45**2,1/.2**2,1/1.0**2])[:,None]
    valid=np.isfinite(stack)
    denom=(valid*weights).sum(axis=0)
    result["fusion"]=np.divide((np.nan_to_num(stack)*weights).sum(axis=0),denom,out=np.full(len(truth),np.nan),where=denom>0)
    return truth,result

def metric(truth,estimate):
    target=np.isfinite(truth);valid=target&np.isfinite(estimate)
    if not target.any():raise ValueError("No range targets")
    return {"coverage":float(valid.sum()/target.sum()),
            "rmse_m":float(np.sqrt(np.mean((estimate[valid]-truth[valid])**2))) if valid.any() else None,
            "mae_m":float(np.mean(np.abs(estimate[valid]-truth[valid]))) if valid.any() else None,
            "target_rays":int(target.sum()),"observed_rays":int(valid.sum())}

def benchmark(seed=42,cancel=None):
    rows=[];manifest=hashlib.sha256()
    for severity in (1,2,3):
        truths=[];readings={name:[] for name in ("depth","lidar","radar","fusion")}
        for frame in range(60):
            if cancel is not None and cancel.is_set():raise InterruptedError('Cancelled')
            truth,result=observations(frame,seed,severity)
            truths.append(truth)
            for name,values in result.items():readings[name].append(values)
            # Deterministic normalized values, with missing rays represented by -1.
            manifest.update(np.nan_to_num(truth,nan=-1).astype("<f8").tobytes())
            for name in readings:manifest.update(np.nan_to_num(result[name],nan=-1).astype("<f8").tobytes())
        for name,values in readings.items():
            rows.append(dict(metric(np.concatenate(truths),np.concatenate(values)),sensor=name,severity=severity))
    return {"mode":"toy synthetic aligned range-sensor fusion","seed":seed,"frames_per_severity":60,
            "rays_per_frame":len(ANGLES),"manifest_sha256":manifest.hexdigest(),"rows":rows,
            "limitation":"Shared ideal angular rays with independent Gaussian noise and random dropout. Not real LiDAR, radar, depth camera, CARLA, sensor calibration, physical sensor fusion or safety certification. No false returns simulated."}

def preview(frame,seed=42,severity=1):
    truth,readings=observations(frame,seed,severity)
    def points(values):
        return [(float(np.cos(a)*v),float(np.sin(a)*v)) for a,v in zip(ANGLES,values) if np.isfinite(v)]
    return {"truth":points(truth),**{name:points(v) for name,v in readings.items()}}
