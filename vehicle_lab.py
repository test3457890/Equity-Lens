"""Offline synthetic scene classification. Ground-truth crops, not object detection or driving."""
from dataclasses import dataclass
import hashlib
import io
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support
from audit import wilson

LABELS=("circle","triangle","square")
SIZE=(192,128)
PATCH=(4,104,61,123) # explicitly planted, non-person test marker
CONDITIONS=("Clean","Low light","Fog","Glare","Motion blur","Rain","Occlusion","Low resolution","JPEG compression","Privacy redaction")

@dataclass
class Scene:
    ident: str
    image: Image.Image
    box: tuple
    label: int

def generate(seed=42,split="test",n=150):
    if split not in {"train","validation","test"} or not 3<=n<=1200:raise ValueError("Unsupported split")
    rng=np.random.default_rng(np.random.SeedSequence([seed,{"train":0,"validation":1,"test":2}[split]]))
    labels=np.arange(n)%3;rng.shuffle(labels)
    result=[]
    for i,label in enumerate(labels):
        im=Image.new("RGB",SIZE,(147,180,205));d=ImageDraw.Draw(im)
        horizon=int(rng.integers(53,70));d.rectangle((0,horizon,191,127),fill=(98,125,85))
        d.polygon([(86,horizon),(110,horizon),(192,127),(0,127)],fill=(73,78,82))
        d.line((96,horizon,96,127),fill=(220,211,160),width=2)
        for _ in range(3):
            x=int(rng.integers(5,185));y=int(rng.integers(horizon-10,horizon+8))
            d.ellipse((x-5,y-10,x+5,y+7),fill=(80,110,75))
        cx=int(rng.integers(25,166));cy=int(rng.integers(20,57));radius=int(rng.integers(11,19))
        box=(cx-radius-2,cy-radius-2,cx+radius+3,cy+radius+3)
        d.line((cx,cy+radius,cx,horizon+25),fill=(70,72,74),width=3)
        color=[(184,48,44),(223,190,55),(49,94,167)][int(rng.integers(0,3))]
        if label==0:d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=color,outline=(245,245,238),width=2)
        elif label==1:d.polygon([(cx,cy-radius),(cx-radius,cy+radius),(cx+radius,cy+radius)],fill=color,outline=(245,245,238),width=2)
        else:d.rectangle((cx-radius,cy-radius,cx+radius,cy+radius),fill=color,outline=(245,245,238),width=2)
        d.rectangle(PATCH,fill=(246,244,233));d.text((7,109),"DEMO",fill=(36,43,50))
        result.append(Scene(f"{seed}:{split}:{i:04d}",im,box,int(label)))
    return result

def manifest(scenes):
    h=hashlib.sha256()
    for s in scenes:
        h.update(json.dumps([s.ident,s.box,s.label],separators=(",",":")).encode());h.update(s.image.tobytes())
    return {"count":len(scenes),"sha256":h.hexdigest(),"first_id":scenes[0].ident,"last_id":scenes[-1].ident}

def transform(s,condition):
    im=s.image.copy();w,h=im.size;rng=np.random.default_rng(int(hashlib.sha256(s.ident.encode()).hexdigest()[:8],16))
    if condition=="Clean":return im
    if condition=="Low light":return im.point(lambda x:int(x*.38))
    if condition=="Fog":return Image.blend(im,Image.new("RGB",im.size,(218,222,222)),.48)
    if condition=="Glare":
        x,y=np.meshgrid(np.arange(w),np.arange(h));a=np.clip(1-np.hypot(x-100,y-31)/65,0,1)[...,None]*.8
        return Image.fromarray(np.uint8(np.asarray(im)*(1-a)+255*a))
    if condition=="Motion blur":
        arr=np.asarray(im,dtype=np.float32);shift=np.pad(arr,((0,0),(3,3),(0,0)),mode="edge")
        return Image.fromarray(np.uint8(sum(shift[:,i:i+w] for i in range(7))/7))
    if condition=="Rain":
        d=ImageDraw.Draw(im)
        for _ in range(100):
            x,y=map(int,[rng.integers(0,w),rng.integers(0,h)])
            d.line((x,y,x-3,y+9),fill=(160,180,200),width=1)
        return im
    if condition=="Occlusion":
        a,b,c,d=s.box;ImageDraw.Draw(im).rectangle((a,b,(a+c)//2,d-1),fill=(86,91,95));return im
    if condition=="Low resolution":return im.resize((w//4,h//4),Image.Resampling.BILINEAR).resize(im.size,Image.Resampling.BILINEAR)
    if condition=="JPEG compression":
        buf=io.BytesIO();im.save(buf,format="JPEG",quality=12);buf.seek(0)
        with Image.open(buf) as decoded:return decoded.convert("RGB")
    if condition=="Privacy redaction":
        ImageDraw.Draw(im).rectangle(PATCH,fill=(0,0,0));return im
    raise ValueError("Unknown test condition")

def features(s,condition="Clean"):
    # Classification from annotated crops. This deliberately does NOT measure localization.
    crop=transform(s,condition).crop(s.box).convert("L").resize((20,20),Image.Resampling.BILINEAR)
    return np.asarray(crop,dtype=np.float32).ravel()/255

def matrix(scenes,condition="Clean"):return np.stack([features(s,condition) for s in scenes])

def metrics(y,prob,threshold):
    p=prob.argmax(axis=1);conf=prob.max(axis=1);accepted=conf>=threshold;n=len(y);hits=int(np.sum(p==y))
    pre,rec,f1,support=precision_recall_fscore_support(y,p,labels=[0,1,2],zero_division=0)
    return {"n":n,"accuracy":hits/n,"accuracy_ci":wilson(hits,n),"macro_f1":float(f1_score(y,p,average="macro")),"coverage":float(np.mean(accepted)),"accepted_accuracy":float(np.mean(p[accepted]==y[accepted])) if accepted.any() else None,
            "confusion":confusion_matrix(y,p,labels=[0,1,2]).tolist(),"per_class":[{"label":LABELS[i],"precision":float(pre[i]),"recall":float(rec[i]),"f1":float(f1[i]),"n":int(support[i])} for i in range(3)]}

def benchmark(seed=42):
    sets={k:generate(seed,k,n) for k,n in (("train",360),("validation",90),("test",150))}
    train,val,test=[sets[k] for k in ("train","validation","test")]
    xt=matrix(train);xv=matrix(val);yt=np.array([s.label for s in train]);yv=np.array([s.label for s in val]);y=np.array([s.label for s in test])
    batches={condition:matrix(test,condition) for condition in CONDITIONS}
    # Fixed models; abstention threshold selected on validation only, never on held-out tests.
    specs=[("Logistic baseline",LogisticRegression(max_iter=400,random_state=seed)),("Neural MLP",MLPClassifier(hidden_layer_sizes=(24,),solver="lbfgs",max_iter=200,random_state=seed))]
    output=[]
    for name,model in specs:
        model.fit(xt,yt);pv=model.predict_proba(xv);conf=pv.max(axis=1);pred=pv.argmax(axis=1)
        candidates=[]
        for t in (.5,.6,.7,.8,.9):
            mask=conf>=t
            if mask.mean()>=.8:candidates.append((float(np.mean(pred[mask]==yv[mask])),float(mask.mean()),-t))
        threshold=-max(candidates)[2] if candidates else .5
        rows=[]
        for condition in CONDITIONS:
            prob=model.predict_proba(batches[condition]);m=metrics(y,prob,threshold);m["condition"]=condition
            # Synthetic preview, always the fixed first test scene; no private input.
            m["preview"]={"prediction":LABELS[int(prob[0].argmax())],"confidence":float(prob[0].max()),"accepted":bool(prob[0].max()>=threshold)}
            rows.append(m)
        output.append({"name":name,"threshold":threshold,"conditions":rows,"privacy_accuracy_delta":rows[-1]["accuracy"]-rows[0]["accuracy"]})
    return {"mode":"synthetic scene crop classification","seed":seed,"manifest":{k:manifest(v) for k,v in sets.items()},"labels":list(LABELS),"preview_truth":LABELS[test[0].label],"models":output,
            "limitation":"Synthetic scenes and annotated sign crops only. No localization, CNN, external road imagery, live vehicle control or driving safety claim."}
