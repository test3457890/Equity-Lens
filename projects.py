"""Local, explicitly saved aggregate research snapshots. Not an encrypted vault."""
import sqlite3
from contextlib import contextmanager
import json
import hashlib
import datetime
import os
from pathlib import Path
MAX_BYTES=8*1024*1024
KEYS={"version","audit","learning","stability","inspections","model_records","road_symbols"}
class StoreError(Exception): pass

def encode(evidence):
    if not isinstance(evidence,dict) or set(evidence)!=KEYS or not isinstance(evidence["audit"],dict):raise ValueError("Unsupported snapshot")
    a=evidence["audit"]
    if a.get("mode") not in {"synthetic","historical"} or not isinstance(a.get("models"),list) or not a["models"]:raise ValueError("Unsupported audit")
    if not isinstance(evidence["inspections"],dict) or not isinstance(evidence["model_records"],list):raise ValueError("Unsupported inspection data")
    data=json.dumps(evidence,allow_nan=False,sort_keys=True,separators=(",",":")).encode("utf-8")
    if len(data)>MAX_BYTES:raise ValueError("Snapshot too large")
    return data

class ProjectStore:
    def __init__(self,path):
        self.path=Path(path)
    @contextmanager
    def connect(self):
        self.path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        if self.path.is_symlink():raise ValueError("Database symlink refused")
        if not self.path.exists():
            try:
                fd=os.open(self.path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
            except FileExistsError:pass
        db=sqlite3.connect(self.path,timeout=5)
        try:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("CREATE TABLE IF NOT EXISTS snapshots (id INTEGER PRIMARY KEY, name TEXT NOT NULL, saved TEXT NOT NULL, mode TEXT NOT NULL, digest TEXT NOT NULL, payload BLOB NOT NULL)")
            with db:yield db
        finally:db.close()
    def save(self,name,evidence):
        name=name.strip()
        if not 1<=len(name)<=80 or any(ord(c)<32 for c in name):raise ValueError("Invalid project name")
        payload=encode(evidence);digest=hashlib.sha256(payload).hexdigest()
        try:
            with self.connect() as db:
                n=db.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0]
                if n>=500:raise ValueError("Snapshot limit reached")
                cur=db.execute("INSERT INTO snapshots(name,saved,mode,digest,payload) VALUES(?,?,?,?,?)",(name,datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),evidence["audit"]["mode"],digest,payload))
                return cur.lastrowid
        except sqlite3.Error as e:raise StoreError("Storage failed") from e
    def list(self):
        try:
            with self.connect() as db:
                rows=db.execute("SELECT id,name,saved,mode,digest FROM snapshots ORDER BY id DESC LIMIT 500").fetchall()
            return [dict(zip(("id","name","saved","mode","digest"),r)) for r in rows]
        except sqlite3.Error as e:raise StoreError("Storage failed") from e
    def load(self,ident):
        try:
            with self.connect() as db:
                r=db.execute("SELECT digest,payload FROM snapshots WHERE id=? AND length(payload)<=?",(int(ident),MAX_BYTES)).fetchone()
            if r is None or hashlib.sha256(r[1]).hexdigest()!=r[0]:raise ValueError("Missing or corrupt snapshot")
            data=json.loads(r[1]);encode(data);return data
        except sqlite3.Error as e:raise StoreError("Storage failed") from e
    def delete(self,ident):
        try:
            with self.connect() as db:db.execute("DELETE FROM snapshots WHERE id=?",(int(ident),))
        except sqlite3.Error as e:raise StoreError("Storage failed") from e
