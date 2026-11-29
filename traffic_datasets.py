"""Local-only benchmark annotation inspection; no download or redistribution."""
import csv
import hashlib
import json
import re
from pathlib import Path
from PIL import Image
import numpy as np
import inspection

GTSRB_FIELDS=("Filename","Width","Height","ROI.x1","ROI.y1","ROI.x2","ROI.y2","ClassId")
MAX_RECORDS=60000
MAX_IMAGE_BYTES=16*1024*1024
MAX_PIXELS=4_000_000
MAX_TOTAL_BYTES=8*1024*1024*1024

def _local(root,name):
    if not re.fullmatch(r"[0-9_]+\.ppm",name,re.I):raise ValueError("Unsafe or unsupported benchmark filename")
    p=root/name
    if p.is_symlink() or not p.is_file():raise ValueError("Missing image or symlink refused")
    if not p.resolve().is_relative_to(root.resolve()):raise ValueError("Image outside approved directory")
    return p

def _image(root,name):
    p=_local(root,name)
    size=p.stat().st_size
    if size>MAX_IMAGE_BYTES:raise ValueError("Image size limit exceeded")
    with Image.open(p,formats=["PPM"]) as im:
        if im.format!="PPM" or im.width*im.height>MAX_PIXELS:raise ValueError("Expected bounded PPM image")
        im.load()
        rgb=im.convert("RGB")
        small=np.asarray(rgb.convert("L").resize((9,8),Image.Resampling.BILINEAR))
        bits=(small[:,1:]>small[:,:-1]).ravel()
        dhash=np.packbits(bits).tobytes().hex()
        pixels=hashlib.sha256(str(rgb.size).encode()+rgb.tobytes()).hexdigest()
        return rgb.size,pixels,dhash,size

def _integer(value):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9]{1,7}",value.strip()):raise ValueError("Invalid integer annotation")
    return int(value)

def _validate_box(box,w,h):
    x1,y1,x2,y2=box
    if not 0<=x1<=x2<w or not 0<=y1<=y2<h:raise ValueError("Annotation outside image")

def _csv_rows(path):
    p=inspection.bounded(path)
    if p.is_symlink():raise ValueError("Annotation symlink refused")
    with p.open("r",encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f,delimiter=";",strict=True)
        if tuple(reader.fieldnames or ())!=GTSRB_FIELDS:raise ValueError("Unexpected GTSRB annotation columns")
        for row in reader:
            if None in row or any(v is None for v in row.values()):raise ValueError("Malformed annotation row")
            name=row["Filename"]
            w,h,x1,y1,x2,y2,label=(_integer(row[k]) for k in GTSRB_FIELDS[1:])
            if not 0<=label<=42:raise ValueError("Unsupported sign class")
            yield name,w,h,(x1,y1,x2,y2),label

def _split_gtsrb(root,split,seen_pixels,seen_dhash,seen_tracks):
    folder=root/split
    if folder.is_symlink() or not folder.is_dir():raise ValueError("Expected separate split folders")
    manifests=[]
    for p in sorted(folder.iterdir()):
        if p.is_symlink():raise ValueError("Dataset symlink refused")
        if p.is_file() and re.fullmatch(r"GT[-_].*\.csv",p.name,re.I):manifests.append(p)
        elif p.is_dir() and re.fullmatch(r"\d{5}",p.name):
            q=p/("GT-"+p.name+".csv")
            if not q.is_file() or q.is_symlink():raise ValueError("Missing class annotation")
            manifests.append(q)
    if not manifests:raise ValueError("Missing split annotations")
    counts=[0]*43;images=0;total=0;duplicates=0;cross=0;similar=0;track_cross=0
    source_ids=set();h=hashlib.sha256()
    for csv_path in manifests:
        for name,w,hgt,box,label in _csv_rows(csv_path):
            images+=1
            if images>MAX_RECORDS:raise ValueError("Record limit exceeded")
            if csv_path.parent!=folder and int(csv_path.parent.name)!=label:raise ValueError("Class folder mismatch")
            source_key=(csv_path.parent.relative_to(folder).as_posix(),name)
            if source_key in source_ids:raise ValueError("Repeated annotation")
            source_ids.add(source_key)
            size,digest,dhash,nbytes=_image(csv_path.parent,name);total+=nbytes
            if total>MAX_TOTAL_BYTES:raise ValueError("Dataset byte limit exceeded")
            if size!=(w,hgt):raise ValueError("Declared dimensions mismatch")
            _validate_box(box,w,hgt)
            if digest in seen_pixels:
                duplicates+=1
                if any(s!=split for s in seen_pixels[digest]):cross+=1
            seen_pixels.setdefault(digest,set()).add(split)
            if any(s!=split for s in seen_dhash.get(dhash,set())):similar+=1
            seen_dhash.setdefault(dhash,set()).add(split)
            if split in ("train","validation"):
                match=re.fullmatch(r"(\d+)_(\d+)\.ppm",name,re.I)
                if not match:raise ValueError("Training and validation require track-based filenames")
                track=(label,match.group(1))
                if any(s!=split for s in seen_tracks.get(track,set())):track_cross+=1
                seen_tracks.setdefault(track,set()).add(split)
            h.update(json.dumps([name,label,w,hgt,box,digest],separators=(",",":")).encode())
            counts[label]+=1
    if not images:raise ValueError("Empty split")
    return {"split":split,"images":images,"class_counts":counts,"bytes":total,"manifest_sha256":h.hexdigest(),
            "duplicate_pixels":duplicates,"cross_split_duplicate_pixels":cross,
            "cross_split_equal_dhash_candidates":similar,"cross_split_track_rows":track_cross}

def inspect_gtsrb(path):
    """Inspect normalized local splits. No filenames or images in result."""
    root=Path(path)
    if root.is_symlink() or not root.is_dir():raise ValueError("Expected authorized local dataset directory")
    pixels={};similar={};tracks={}
    rows=[_split_gtsrb(root,s,pixels,similar,tracks) for s in ("train","validation","test")]
    leak=sum(x["cross_split_duplicate_pixels"]+x["cross_split_track_rows"] for x in rows)
    return {"mode":"GTSRB-format local split inspection","splits":rows,"leakage_check":"FAIL" if leak else "No exact pixel or train/validation track overlap detected",
            "license":"User must verify dataset terms; not redistributed",
            "limitation":"Identical dHash is a candidate similarity signal, not proof of duplicate content. No training or official benchmark claim."}

def inspect_gtsdb(path):
    """Inspect original six-column annotation text and local PPM images."""
    p=inspection.bounded(path)
    if p.is_symlink():raise ValueError("Annotation symlink refused")
    by={};counts=[0]*43;manifest=hashlib.sha256();seen=set();duplicate_boxes=0
    with p.open("r",encoding="utf-8-sig",newline="") as f:
        for row in csv.reader(f,delimiter=";",strict=True):
            if len(row)!=6:raise ValueError("Expected GTSDB six-column annotation")
            name=row[0];x1,y1,x2,y2,label=(_integer(v) for v in row[1:])
            if not 0<=label<=42:raise ValueError("Unsupported class")
            if name not in by:
                if len(by)>=2000:raise ValueError("Image limit exceeded")
                size,digest,_,nbytes=_image(p.parent,name)
                by[name]=(size,digest)
            size,digest=by[name]
            box=(x1,y1,x2,y2);_validate_box(box,*size)
            key=(name,box,label)
            if key in seen:duplicate_boxes+=1
            seen.add(key)
            counts[label]+=1
            if sum(counts)>MAX_RECORDS:raise ValueError("Annotation limit exceeded")
            manifest.update(json.dumps([name,box,label,digest],separators=(",",":")).encode())
    if not by:raise ValueError("Empty annotation file")
    return {"mode":"GTSDB-format local annotation inspection","annotated_images":len(by),"annotations":sum(counts),
            "class_counts":counts,"duplicate_annotations":duplicate_boxes,"manifest_sha256":manifest.hexdigest(),
            "license":"User must verify dataset terms; not redistributed",
            "limitation":"Only images referenced by annotations are inspected; no unannotated negatives, official split validation or trained detection."}
