"""Private local UI preferences and bounded structured diagnostic events."""
import datetime
import json
import os
from pathlib import Path
import tempfile

MAX_LOG=512*1024
THEMES=("Light","Dark")
MAX_SETTINGS=4096

class LocalState:
    def __init__(self,root):
        self.root=Path(root)
        self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
        if self.root.is_symlink():raise ValueError("Local state symlink refused")

    def _path(self,name):
        p=self.root/name
        if p.is_symlink():raise ValueError("Local state symlink refused")
        return p

    def theme(self):
        try:
            p=self._path("settings.json")
            if not p.is_file() or p.stat().st_size>MAX_SETTINGS:return "Light"
            obj=json.loads(p.read_text(encoding="utf-8"))
            return obj["theme"] if obj.get("schema")==1 and obj.get("theme") in THEMES else "Light"
        except (OSError,ValueError,TypeError,AttributeError,KeyError):return "Light"

    def save_theme(self,theme):
        if theme not in THEMES:raise ValueError("Unsupported theme")
        dest=self._path("settings.json");tmp=None
        try:
            with tempfile.NamedTemporaryFile(dir=self.root,prefix=".settings-",delete=False) as f:
                tmp=Path(f.name)
                f.write(json.dumps({"schema":1,"theme":theme}).encode())
                f.flush();os.fsync(f.fileno())
            os.replace(tmp,dest)
        finally:
            if tmp is not None:tmp.unlink(missing_ok=True)

    def record(self,event,message):
        # Only call with fixed internal messages and aggregate status values.
        if event not in ("START","PASS","FAIL","INFO","BACKUP","RECOVERY","CANCEL","UI"):
            raise ValueError("Unknown event")
        if not isinstance(message,str) or len(message)>240 or any(ord(c)<32 for c in message):
            raise ValueError("Invalid diagnostic")
        p=self._path("diagnostics.jsonl")
        data=(json.dumps({"utc":datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                          "event":event,"message":message},ensure_ascii=True)+"\n").encode()
        if p.exists() and p.stat().st_size+len(data)>MAX_LOG:
            os.replace(p,self._path("diagnostics.previous.jsonl"))
        flags=os.O_WRONLY|os.O_CREAT|os.O_APPEND|getattr(os,"O_NOFOLLOW",0)
        fd=os.open(p,flags,0o600)
        with os.fdopen(fd,"ab") as f:f.write(data)
