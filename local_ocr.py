"""Optional local privacy tools; decoded sensitive values are never returned."""
import io
import shutil
import subprocess
import tempfile
from pathlib import Path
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
    with tempfile.TemporaryFile() as output:
        result=subprocess.run([executable,"stdin","stdout","-l","eng","--psm","6"],input=buf.getvalue(),
                              stdout=output,stderr=subprocess.DEVNULL,timeout=25,check=False)
        if result.returncode!=0:raise ValueError("Local OCR failed; verify installed language data")
        if output.tell()>1024*1024:raise ValueError("OCR output exceeds limit")
        output.seek(0)
        text=output.read().decode("utf-8",errors="replace")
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
