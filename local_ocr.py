"""Optional local privacy tools; decoded sensitive values are never returned."""
import io
import shutil
import subprocess
import re
import inspection
import privacy_lab

PHONE=re.compile(r"(?<!\d)(?:\+1[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]\d{3}[ .-]\d{4}(?!\d)")

def summarize_text(text):
    return {"email_ssn_credential_matches":sum(len(list(p.finditer(text))) for p in inspection.PATTERNS),
            "phone_pattern_matches":len(list(PHONE.finditer(text)))}

def scan_ocr(path):
    executable=shutil.which("tesseract")
    if not executable:raise ValueError("Install reviewed local Tesseract and English language data first")
    image=privacy_lab.read_image(path)
    if image.width*image.height>4_000_000:raise ValueError("OCR input exceeds pixel limit")
    buf=io.BytesIO();image.save(buf,format="PNG")
    # Only sanitized pixels via stdin. Never pass private filenames to the external executable.
    result=subprocess.run([executable,"stdin","stdout","-l","eng","--psm","6"],input=buf.getvalue(),
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=25,check=False)
    if result.returncode!=0:raise ValueError("Local OCR failed; verify installed language data")
    if len(result.stdout)>1024*1024:raise ValueError("OCR output exceeds limit")
    text=result.stdout.decode("utf-8",errors="replace")
    return {"mode":"local Tesseract OCR count-only privacy scan","characters":len(text),
            **summarize_text(text),"limitation":"Heuristic counts only, no raw text or regions retained. No automatic redaction or privacy guarantee. Other sensitive text may be missed."}

def scan_qr(path):
    try:
        import cv2
        import numpy as np
    except ImportError as e:raise ValueError("Optional reviewed local OpenCV installation required") from e
    image=privacy_lab.read_image(path)
    if image.width*image.height>4_000_000:raise ValueError("QR input exceeds pixel limit")
    gray=np.asarray(image.convert("L"))
    detector=cv2.QRCodeDetector()
    found,points=detector.detectMulti(gray)
    count=len(points) if found and points is not None else 0
    return {"mode":"local OpenCV QR geometry scan","candidate_count":count,
            "limitation":"QR geometry only; no decoded payload, no URL opening, no barcode or automatic redaction guarantee."}


def parse_regions(tsv,width,height):
    """Return heuristic region geometry and OCR confidence, never recognized values."""
    import csv
    groups={}
    for row in csv.DictReader(io.StringIO(tsv),delimiter="\t",quoting=csv.QUOTE_NONE):
        if row.get("level")!="5" or not row.get("text","").strip():continue
        try:
            key=tuple(int(row[k]) for k in ("page_num","block_num","par_num","line_num"))
            x,y,w,h=(int(row[k]) for k in ("left","top","width","height"))
            conf=float(row["conf"])
        except (KeyError,TypeError,ValueError) as exc:
            raise ValueError("Invalid OCR geometry") from exc
        if not (0<=x<x+w<=width and 0<=y<y+h<=height and 0<=conf<=100):
            raise ValueError("Invalid OCR bounds or confidence")
        words=groups.setdefault(key,[])
        if len(words)>=500 or len(groups)>4000:raise ValueError("OCR region limit exceeded")
        words.append((row["text"],(x,y,x+w,y+h),conf))
    findings=[]
    patterns=[("email",inspection.PATTERNS[0]),("identifier pattern",inspection.PATTERNS[1]),
              ("credential pattern",inspection.PATTERNS[2]),("phone pattern",PHONE)]
    for words in groups.values():
        line="";spans=[]
        for word,box,conf in words:
            if line:line+=" "
            start=len(line);line+=word;spans.append((start,len(line),box,conf))
        for kind,pattern in patterns:
            for match in pattern.finditer(line):
                hits=[(b,c) for a,z,b,c in spans if a<match.end() and z>match.start()]
                if not hits:continue
                boxes=[b for b,c in hits]
                findings.append({"kind":kind,"box":(min(b[0] for b in boxes),min(b[1] for b in boxes),
                                 max(b[2] for b in boxes),max(b[3] for b in boxes)),
                                 "ocr_confidence":round(min(c for b,c in hits)/100,3)})
                if len(findings)>500:raise ValueError("OCR finding limit exceeded")
    return findings


def scan_regions(image):
    """Local OCR on the same oriented RGB snapshot shown in the review dialog."""
    executable=shutil.which("tesseract")
    if not executable:raise ValueError("Install reviewed local Tesseract first")
    if image.mode!="RGB" or image.width*image.height>4_000_000:
        raise ValueError("Expected bounded RGB OCR input")
    buf=io.BytesIO();image.save(buf,format="PNG")
    result=subprocess.run([executable,"stdin","stdout","-l","eng","--psm","6","tsv"],
                          input=buf.getvalue(),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                          timeout=25,check=False)
    if result.returncode or len(result.stdout)>1024*1024:raise ValueError("Local OCR region scan failed")
    return parse_regions(result.stdout.decode("utf-8",errors="strict"),*image.size)
