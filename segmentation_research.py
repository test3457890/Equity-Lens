"""Pixelwise learned segmentation of synthetic research scenes only."""
import numpy as np
from PIL import Image,ImageFilter
from sklearn.ensemble import RandomForestClassifier
import learned_detection as ld

LABELS=("background",)+ld.LABELS
COLORS=np.array([(33,40,46),(238,90,90),(85,150,235),(230,185,65)],dtype=np.uint8)

def features(image):
    if image.size!=ld.SIZE or image.mode!="RGB":raise ValueError("Expected bounded synthetic RGB")
    rgb=np.asarray(image,dtype=np.float32)/255
    local=np.asarray(image.filter(ImageFilter.BoxBlur(1)),dtype=np.float32)/255
    return np.concatenate((rgb,local),axis=2).reshape(-1,6)

def train(scenes,seed=42,cancel=None):
    rng=np.random.default_rng(seed)
    xs=[];ys=[]
    for s in scenes:
        if cancel is not None and cancel.is_set():raise InterruptedError("Cancelled")
        x=features(s.image);y=np.asarray(s.mask).ravel()
        for label in range(4):
            idx=np.flatnonzero(y==label)
            if len(idx):
                selected=rng.choice(idx,min(220,len(idx)),replace=False)
                xs.append(x[selected]);ys.append(y[selected])
    model=RandomForestClassifier(n_estimators=24,max_depth=9,random_state=seed,n_jobs=1)
    model.fit(np.concatenate(xs),np.concatenate(ys))
    return model

def predict(model,image):
    return model.predict(features(image)).astype(np.uint8).reshape(ld.SIZE[1],ld.SIZE[0])

def metrics(confusion):
    rows=[]
    for label,name in enumerate(LABELS):
        tp=int(confusion[label,label]);actual=int(confusion[label].sum());predicted=int(confusion[:,label].sum())
        union=actual+predicted-tp
        rows.append({"label":name,"iou":tp/union if union else None,"support":actual,"predicted":predicted})
    valid=[r["iou"] for r in rows if r["iou"] is not None]
    return {"pixel_accuracy":float(np.trace(confusion)/confusion.sum()),"mean_iou":float(np.mean(valid)),
            "per_class":rows,"confusion":confusion.tolist()}

def benchmark(seed=42,cancel=None):
    train_set=ld.generate(seed,"train",24);test=ld.generate(seed,"test",18)
    model=train(train_set,seed,cancel)
    cm=np.zeros((4,4),dtype=np.int64);preview=None
    for i,s in enumerate(test):
        if cancel is not None and cancel.is_set():raise InterruptedError("Cancelled")
        pred=predict(model,s.image);truth=np.asarray(s.mask)
        cm+=np.bincount(truth.ravel().astype(int)*4+pred.ravel(),minlength=16).reshape(4,4)
        if preview is None and s.objects:
            preview={"index":i,"mask":pred.tolist()}
    return {"mode":"synthetic supervised semantic segmentation","seed":seed,
            "manifest":{"train":ld.manifest(train_set),"test":ld.manifest(test)},
            **metrics(cm),"preview":preview,
            "limitation":"Random forest pixel classification using RGB/local mean only. Synthetic rendered masks; no external imagery, instance segmentation, or physical vehicle safety validation."}

def color_mask(mask):
    arr=np.asarray(mask)
    if arr.shape!=(ld.SIZE[1],ld.SIZE[0]) or not np.issubdtype(arr.dtype,np.integer) or arr.min()<0 or arr.max()>3:raise ValueError("Invalid synthetic mask")
    return Image.fromarray(COLORS[arr])
