"""Bounded, offline full-frame synthetic sign localization research.

No ground-truth boxes enter the detector. Not a trained model or road detector.
"""
import hashlib
import platform
import time
import numpy as np
from PIL import Image, ImageDraw
import vehicle_lab

CONDITIONS = tuple(c for c in vehicle_lab.CONDITIONS if c not in ("Clean", "Privacy redaction")) + ("Camera noise", "Exposure")
LEVELS = (1, 2, 3)

def disturbed(scene, condition, level):
    if condition not in CONDITIONS or type(level) is not int or level not in LEVELS:
        raise ValueError("Invalid condition or severity")
    strength = level / 3
    original = scene.image
    if condition == "Camera noise":
        seed = int(hashlib.sha256(scene.ident.encode()).hexdigest()[:8], 16)
        rng = np.random.default_rng(seed)
        arr = np.asarray(original, dtype=np.float32)
        return Image.fromarray(np.clip(arr + rng.normal(0, 30 * strength, arr.shape), 0, 255).astype(np.uint8))
    if condition == "Exposure":
        return original.point(lambda v: min(255, int(v * (1 + strength))))
    # Controlled pixel blend, not a calibrated physical weather model.
    return Image.blend(original, vehicle_lab.transform(scene, condition), strength)

def detect(image):
    """Find connected components in a full-frame RGB color mask."""
    if image.size != vehicle_lab.SIZE or image.mode != "RGB":
        raise ValueError("Expected bounded synthetic RGB frame")
    a = np.asarray(image, dtype=np.int16)
    r, g, b = a.transpose(2, 0, 1)
    mask = ((r > 115) & (r-g > 60) & (r-b > 60)) | ((r > 130) & (g > 110) & (g-b > 65) & (r-b > 75)) | ((b > 105) & (b-r > 80) & (b-g > 45))
    seen = np.zeros(mask.shape, dtype=bool)
    h, w = mask.shape
    detections = []
    for y, x in np.argwhere(mask):
        y, x = int(y), int(x)
        if seen[y, x]:
            continue
        seen[y, x] = True
        todo = [(y, x)]
        left = right = x
        top = bottom = y
        count = 0
        while todo:
            cy, cx = todo.pop()
            count += 1
            left, right = min(left, cx), max(right, cx)
            top, bottom = min(top, cy), max(bottom, cy)
            for ny, nx in ((cy-1,cx),(cy+1,cx),(cy,cx-1),(cy,cx+1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny,nx] and not seen[ny,nx]:
                    seen[ny,nx] = True
                    todo.append((ny,nx))
        if count >= 24 and right-left >= 4 and bottom-top >= 4:
            box = [max(0,left-3),max(0,top-3),min(w,right+4),min(h,bottom+4)]
            score = min(1.0, count / 450)
            detections.append({"box":box,"score":score})
    return sorted(detections, key=lambda d:(-d["score"],d["box"]))[:32]

def iou(a, b):
    intersection = max(0,min(a[2],b[2])-max(a[0],b[0])) * max(0,min(a[3],b[3])-max(a[1],b[1]))
    union = (a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - intersection
    return intersection / union if union > 0 else 0.0

def evaluate(truth, predictions, threshold=.5):
    """Single-class AP with one-to-one matching and all-point precision envelope."""
    if len(truth) != len(predictions) or not 0 < threshold <= 1:
        raise ValueError("Invalid evaluation inputs")
    total = sum(len(boxes) for boxes in truth)
    ranked = sorted(((d["score"],i,j,d["box"]) for i,ds in enumerate(predictions) for j,d in enumerate(ds)),key=lambda x:(-x[0],x[1],x[2]))
    matched = set()
    tp = fp = 0
    recalls, precisions, overlaps = [], [], []
    for _, i, _, box in ranked:
        choices = [(iou(box,t),j) for j,t in enumerate(truth[i]) if (i,j) not in matched]
        overlap, j = max(choices, default=(0,-1))
        if overlap >= threshold:
            matched.add((i,j))
            tp += 1
            overlaps.append(overlap)
        else:
            fp += 1
        recalls.append(tp/total if total else 0)
        precisions.append(tp/(tp+fp))
    fn = total-tp
    precision = tp/(tp+fp) if tp+fp else 0.0
    recall = tp/total if total else None
    f1 = 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None
    ap = None
    if total:
        ap = 0.0
        ceiling = 0.0
        for i in range(len(recalls)-1,-1,-1):
            ceiling = max(ceiling,precisions[i])
            ap += (recalls[i]-(recalls[i-1] if i else 0))*ceiling
    return {"tp":tp,"fp":fp,"fn":fn,"precision":precision,"recall":recall,"f1":f1,
            "ap":ap,"mean_matched_iou":sum(overlaps)/len(overlaps) if overlaps else None}

def negative_frame(index):
    im = Image.new("RGB",vehicle_lab.SIZE,(147,180,205))
    d = ImageDraw.Draw(im)
    d.rectangle((0,60,191,127),fill=(98,125,85))
    d.polygon([(86,60),(110,60),(192,127),(0,127)],fill=(73,78,82))
    d.line((96,60,96,127),fill=(220,211,160),width=2)
    # Independent synthetic distractors; some deliberately resemble sign colors.
    if index % 2:
        d.rectangle((12+index,90,32+index,102),fill=(184,48,44))
    return im

def benchmark(seed=42,cancel=None):
    scenes = vehicle_lab.generate(seed,"test",30)
    negatives = [vehicle_lab.Scene(f"{seed}:negative:{i}",negative_frame(i),(0,0,1,1),-1) for i in range(6)]
    frames = scenes + negatives
    truth = [[s.box] for s in scenes] + [[] for _ in negatives]
    profiles = [("Clean",0)] + [(c,l) for c in CONDITIONS for l in LEVELS] + [("Privacy redaction",0)]
    rows = []
    for condition,level in profiles:
        predictions, times = [], []
        for scene in frames:
            if cancel is not None and cancel.is_set():raise InterruptedError('Cancelled')
            if condition == "Clean":
                image = scene.image
            elif condition == "Privacy redaction":
                image = vehicle_lab.transform(scene,condition)
            elif condition == "Occlusion" and scene.label == -1:
                # No annotated target on negative frames.
                image = scene.image
            else:
                image = disturbed(scene,condition,level)
            start = time.perf_counter_ns()
            found = detect(image)
            times.append((time.perf_counter_ns()-start)/1e6)
            predictions.append(found)
        m = evaluate(truth,predictions,.5)
        m75 = evaluate(truth,predictions,.75)
        rows.append(dict(m,condition=condition,severity=level,ap75=m75["ap"],
                         latency_p50_ms=float(np.percentile(times,50)),latency_p95_ms=float(np.percentile(times,95)),
                         throughput_fps=1000*len(times)/max(sum(times),1e-9),frames=len(frames)))
    return {"mode":"synthetic full-frame color-component localization","seed":seed,
            "manifest":vehicle_lab.manifest(scenes),"negative_frames":len(negatives),"rows":rows,
            "cpu":{"system":platform.system(),"machine":platform.machine(),"runtime":"Python / NumPy CPU"},
            "limitation":"Single synthetic sign class; color heuristic, uncalibrated score; AP50/AP75 not multi-class mAP. No external images, trained detector, GPU, vehicle control or safety claim. Weather severity is pixel blending; timing excludes transforms."}
