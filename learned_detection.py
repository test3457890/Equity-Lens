"""Offline synthetic multi-class learned sliding-window object detection.

Ground-truth annotations label training windows and score evaluation; inference
receives RGB frames only. No physical vehicle control or real road benchmark.
"""
import hashlib
import json
import time
from dataclasses import dataclass
import numpy as np
from PIL import Image, ImageDraw
from sklearn.linear_model import LogisticRegression
from localization_lab import iou,evaluate

SIZE=(128,96)
LABELS=("sign","vehicle","barrier")
WINDOWS=((16,16),(24,24),(24,16),(32,24))
STRIDE=8

@dataclass
class Scene:
    ident:str
    image:Image.Image
    objects:list
    mask:Image.Image|None=None

def generate(seed=42,split="test",n=24):
    if split not in ("train","validation","test") or type(n)!=int or not 3<=n<=200:raise ValueError("Invalid synthetic split")
    rng=np.random.default_rng(np.random.SeedSequence([seed,{"train":11,"validation":12,"test":13}[split]]))
    result=[]
    for i in range(n):
        im=Image.new("RGB",SIZE,(145,179,202));d=ImageDraw.Draw(im)
        mask=Image.new("L",SIZE,0);md=ImageDraw.Draw(mask)
        horizon=int(rng.integers(26,39))
        d.rectangle((0,horizon,127,95),fill=(95,122,81))
        d.polygon([(49,horizon),(80,horizon),(127,95),(0,95)],fill=(69,73,77))
        d.line((64,horizon,64,95),fill=(204,200,151),width=2)
        for _ in range(3):
            x=int(rng.integers(3,115));y=int(rng.integers(0,25))
            d.rectangle((x,y,x+8,y+5),fill=(int(rng.integers(90,155)),120,105))
        objs=[]
        classes=[] if i%6==0 else ([i%3] if i%3==0 else [0,1,2])
        rng.shuffle(classes)
        for label in classes:
            for _ in range(60):
                w,h=WINDOWS[int(rng.integers(0,2))] if label==0 else WINDOWS[int(rng.integers(2,4))]
                x=int(rng.integers(1,(128-w)//8))*8;y=int(rng.integers(3,(96-h)//8+1))*8
                box=(x,y,x+w,y+h)
                if all(iou(box,o["box"])==0 for o in objs):break
            else:continue
            if label==0:
                d.ellipse((x+1,y+1,x+w-2,y+h-2),fill=(200,42,44),outline=(245,240,225),width=2)
                md.ellipse((x+1,y+1,x+w-2,y+h-2),fill=label+1)
                d.rectangle((x+w//2-2,y+4,x+w//2+2,y+h-5),fill=(243,231,211))
            elif label==1:
                d.rounded_rectangle((x+1,y+3,x+w-2,y+h-4),radius=3,fill=(42,91,180),outline=(20,38,70))
                md.rounded_rectangle((x+1,y+3,x+w-2,y+h-4),radius=3,fill=label+1)
                d.rectangle((x+w//3,y+4,x+2*w//3,y+h//2),fill=(180,221,230))
                for xx in (x+4,x+w-7):
                    d.rectangle((xx,y+h-5,xx+3,y+h-2),fill=(22,22,26));md.rectangle((xx,y+h-5,xx+3,y+h-2),fill=label+1)
            else:
                d.rectangle((x+1,y+2,x+w-2,y+h-3),fill=(225,147,38),outline=(85,62,32),width=1)
                md.rectangle((x+1,y+2,x+w-2,y+h-3),fill=label+1)
                for xx in range(x+4,x+w-3,7):d.line((xx,y+3,xx,y+h-4),fill=(240,239,218),width=2)
            objs.append({"label":label,"box":box})
        # Negative scenes include an independent distracting colored patch.
        if not objs:d.rectangle((12,58,19,64),fill=(180,51,52))
        result.append(Scene(f"{seed}:{split}:{i}",im,objs,mask))
    return result

def manifest(scenes):
    h=hashlib.sha256()
    for s in scenes:
        h.update(json.dumps([s.ident,s.objects],sort_keys=True,separators=(",",":")).encode())
        h.update(s.image.tobytes())
        if s.mask is not None:h.update(s.mask.tobytes())
    return {"scenes":len(scenes),"objects":sum(len(s.objects) for s in scenes),"sha256":h.hexdigest()}

def windows():
    return [(x,y,x+w,y+h) for w,h in WINDOWS for y in range(0,SIZE[1]-h+1,STRIDE) for x in range(0,SIZE[0]-w+1,STRIDE)]

BOXES=windows()

def features(image):
    if image.size!=SIZE or image.mode!="RGB":raise ValueError("Expected bounded RGB synthetic frame")
    # Spatial color descriptors; learned classifier, not hard-coded color decisions.
    return np.stack([np.asarray(image.crop(b).resize((8,8),Image.Resampling.BILINEAR),dtype=np.float32).ravel()/255 for b in BOXES])

def train(scenes,seed=42,cancel=None):
    rng=np.random.default_rng(seed)
    batches=[];labels=[]
    for s in scenes:
        if cancel is not None and cancel.is_set():raise InterruptedError("Cancelled")
        positives=[];negative=[];targets=[]
        for i,box in enumerate(BOXES):
            best=max(((iou(box,o["box"]),o["label"]) for o in s.objects),default=(0,-1))
            if best[0]>=.5:positives.append(i);targets.append(best[1]+1)
            elif best[0]<=.12:negative.append(i)
        chosen=rng.choice(negative,size=min(32,len(negative)),replace=False).tolist()
        ids=positives+chosen
        batches.append(features(s.image)[ids]);labels.extend(targets+[0]*len(chosen))
    model=LogisticRegression(max_iter=250,class_weight="balanced",random_state=seed)
    model.fit(np.concatenate(batches),np.asarray(labels))
    if list(model.classes_)!=[0,1,2,3]:raise ValueError("Training split lacks a class")
    return model

def nms(detections,threshold=.35):
    kept=[]
    for candidate in sorted(detections,key=lambda x:(-x["score"],x["label"],x["box"])):
        if any(candidate["label"]==other["label"] and iou(candidate["box"],other["box"])>threshold for other in kept):continue
        kept.append(candidate)
        if len(kept)>=64:break
    return kept

def detect(model,image,threshold=.25):
    if not .0<threshold<=1:raise ValueError("Invalid threshold")
    prob=model.predict_proba(features(image))
    cls=prob.argmax(axis=1)
    rows=[]
    for idx in np.flatnonzero((cls>0)&(prob.max(axis=1)>=threshold)):
        rows.append({"box":BOXES[int(idx)],"label":int(cls[idx])-1,"score":float(prob[idx,cls[idx]])})
    return nms(rows)

def score(scenes,predictions,threshold=.5):
    per=[]
    for label,name in enumerate(LABELS):
        truth=[[o["box"] for o in s.objects if o["label"]==label] for s in scenes]
        pred=[[o for o in p if o["label"]==label] for p in predictions]
        per.append(dict(evaluate(truth,pred,threshold),label=name))
    ap=[r["ap"] for r in per if r["ap"] is not None]
    return {"per_class":per,"map":float(np.mean(ap)) if ap else None,
            "macro_f1":float(np.mean([r["f1"] or 0 for r in per])),
            "tp":sum(r["tp"] for r in per),"fp":sum(r["fp"] for r in per),"fn":sum(r["fn"] for r in per)}

def benchmark(seed=42,cancel=None):
    train_set=generate(seed,"train",48);val=generate(seed,"validation",18);test=generate(seed,"test",30)
    model=train(train_set,seed,cancel)
    def infer(scenes):
        predictions=[];times=[]
        for s in scenes:
            if cancel is not None and cancel.is_set():raise InterruptedError("Cancelled")
            start=time.perf_counter_ns();predictions.append(detect(model,s.image))
            times.append((time.perf_counter_ns()-start)/1e6)
        return predictions,times
    pv,_=infer(val)
    def selected(rows,t):return [[p for p in scene if p["score"]>=t] for scene in rows]
    threshold=max((.25,.4,.55,.7,.85),key=lambda t:(score(val,selected(pv,t))["macro_f1"],t))
    pt,times=infer(test)
    at50=score(test,pt,.5);at75=score(test,pt,.75)
    operating=score(test,selected(pt,threshold),.5)
    preview_index=next(i for i,s in enumerate(test) if s.objects)
    return {"mode":"trained synthetic multi-class sliding-window detection","seed":seed,
            "manifests":{k:manifest(v) for k,v in (("train",train_set),("validation",val),("test",test))},
            "threshold":threshold,"map50":at50["map"],"map75":at75["map"],"ap_candidate_floor":.25,
            "per_class":operating["per_class"],"tp":operating["tp"],"fp":operating["fp"],"fn":operating["fn"],
            "latency_p50_ms":float(np.percentile(times,50)),"latency_p95_ms":float(np.percentile(times,95)),
            "preview_index":preview_index,"preview_predictions":selected(pt,threshold)[preview_index],
            "limitation":"Synthetic signs, vehicle-shaped blocks and barriers only. Learned window classifier with NMS, fixed sizes/stride; mAP over retained candidates above 0.25, not a COCO benchmark. No real road imagery or safety claim."}


# Separate experiment: retain the original detector and its original benchmark.
def comparison_scenes(seed,split,n):
    """Disjoint generated scenes with deterministic off-grid translations."""
    scenes=generate(seed,split,n)
    rng=np.random.default_rng(np.random.SeedSequence([seed,{"train":71,"validation":72,"test":73}[split]]))
    result=[]
    for scene in scenes:
        dx,dy=(int(v) for v in rng.integers(-3,4,size=2))
        # Edge padding avoids wraparound artifacts and preserves all annotated objects.
        pixels=np.asarray(scene.image)
        padded=np.pad(pixels,((3,3),(3,3),(0,0)),mode="edge")
        image=Image.fromarray(padded[3-dy:3-dy+SIZE[1],3-dx:3-dx+SIZE[0]].copy())
        objects=[]
        for obj in scene.objects:
            x1,y1,x2,y2=obj["box"]
            box=(max(0,x1+dx),max(0,y1+dy),min(SIZE[0],x2+dx),min(SIZE[1],y2+dy))
            if box[0]<box[2] and box[1]<box[3]:objects.append({"box":box,"label":obj["label"]})
        result.append(Scene(scene.ident+":translated",image,objects))
    return result


def box_offsets(proposal,target):
    x,y,r,b=proposal;w=r-x;h=b-y
    a,c,d,e=target
    return np.array([(a-x)/w,(c-y)/h,(d-r)/w,(e-b)/h],dtype=np.float32)


def apply_offsets(proposal,offset):
    x,y,r,b=proposal;w=r-x;h=b-y
    v=np.clip(np.asarray(offset,dtype=float),-.75,.75)
    if v.shape!=(4,) or not np.isfinite(v).all():raise ValueError("Invalid learned offsets")
    q=(max(0,min(SIZE[0],round(x+w*v[0]))),max(0,min(SIZE[1],round(y+h*v[1]))),
       max(0,min(SIZE[0],round(r+w*v[2]))),max(0,min(SIZE[1],round(b+h*v[3]))))
    return q if q[0]<q[2] and q[1]<q[3] else proposal


def train_refiners(scenes,cancel=None):
    from sklearn.linear_model import Ridge
    xs=[[] for _ in LABELS];ys=[[] for _ in LABELS]
    for scene in scenes:
        if cancel is not None and cancel.is_set():raise InterruptedError("Cancelled")
        f=features(scene.image)
        for i,box in enumerate(BOXES):
            if not scene.objects:continue
            obj=max(scene.objects,key=lambda o:iou(box,o["box"]))
            if iou(box,obj["box"])<.45:continue
            label=obj["label"];xs[label].append(f[i]);ys[label].append(box_offsets(box,obj["box"]))
    if any(len(x)<8 for x in xs):raise ValueError("Insufficient box regression training samples")
    return [Ridge(alpha=2.).fit(np.asarray(x),np.asarray(y)) for x,y in zip(xs,ys)]


def refined_candidates(model,refiners,image):
    f=features(image);prob=model.predict_proba(f);cls=prob.argmax(axis=1)
    base=[];refined=[]
    for label in range(3):
        ids=np.flatnonzero((cls==label+1)&(prob[:,label+1]>=.25))
        if not len(ids):continue
        offsets=refiners[label].predict(f[ids])
        for i,offset in zip(ids,offsets):
            box=BOXES[int(i)];row={"box":box,"label":label,"score":float(prob[i,label+1])}
            base.append(row);refined.append(dict(row,box=apply_offsets(box,offset)))
    return base,refined


def refinement_benchmark(seed=20261129,cancel=None):
    """Train/validation selection only, then compare both models on a fresh held-out split."""
    tr=comparison_scenes(seed,"train",48);va=comparison_scenes(seed,"validation",18)
    classifier=train(tr,seed,cancel);refiners=train_refiners(tr,cancel)
    def raw(scenes):
        rows=[];times=[]
        for s in scenes:
            if cancel is not None and cancel.is_set():raise InterruptedError("Cancelled")
            start=time.perf_counter_ns();rows.append(refined_candidates(classifier,refiners,s.image))
            times.append((time.perf_counter_ns()-start)/1e6)
        return rows,times
    def retained(rows,which,nms_threshold):
        return [nms(x[which],nms_threshold) for x in rows]
    def selected(rows,t):
        return [[p for p in scene if p["score"]>=t] for scene in rows]
    val,_=raw(va)
    # Fixed search space; choose parameters on validation only, AP75 first.
    options=(.25,.35,.45,.55)
    best_nms=max(options,key=lambda t:(score(va,retained(val,1,t),.75)["map"] or 0,-abs(t-.35)))
    operating={}
    for k,nt in ((0,.35),(1,best_nms)):
        p=retained(val,k,nt)
        operating[k]=max((.25,.4,.55,.7,.85),key=lambda t:(score(va,selected(p,t))["macro_f1"],t))
    # Test generation and evaluation occur only after validation choices are fixed.
    te=comparison_scenes(seed,"test",30);test,times=raw(te)
    rows=[]
    for k,nt in ((0,.35),(1,best_nms)):
        pred=retained(test,k,nt);p=selected(pred,operating[k])
        ap50=score(te,pred,.5);ap75=score(te,pred,.75);op=score(te,p,.5)
        rows.append({"name":("Original classifier / fixed windows","Learned box regression")[k],
                     "map50":ap50["map"],"map75":ap75["map"],"threshold":operating[k],
                     "nms_threshold":nt,"tp":op["tp"],"fp":op["fp"],"fn":op["fn"],
                     "per_class":op["per_class"]})
    refined=rows[1];index=next(i for i,s in enumerate(te) if s.objects)
    p=selected(retained(test,1,best_nms),operating[1])
    return dict(refined,mode="synthetic off-grid box refinement comparison",seed=seed,refinement=True,
                manifests={k:manifest(v) for k,v in (("train",tr),("validation",va),("test",te))},
                comparison=rows,ap_candidate_floor=.25,preview_index=index,preview_predictions=p[index],
                latency_p50_ms=float(np.percentile(times,50)),latency_p95_ms=float(np.percentile(times,95)),
                limitation="Synthetic translated scenes only. Both variants share a trained classifier; latency includes both candidate paths. AP is over retained candidates above .25, not COCO mAP. No real imagery or safety claim.")
