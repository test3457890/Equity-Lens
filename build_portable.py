"""Development-only native package builder. Run on the target operating system."""
import hashlib
import json
import os
import platform
from pathlib import Path
import shutil
import subprocess
import sys
from version import VERSION

def main():
    root=Path(__file__).resolve().parent
    os.chdir(root)
    system=platform.system()
    name="EquityLensStudio"
    args=[sys.executable,"-m","PyInstaller","--noconfirm","--clean","--onedir","--name",name,
          "--exclude-module","torch","--exclude-module","cv2"]
    if system=="Darwin":args.append("--windowed")
    subprocess.run(args+["studio.py"],check=True)
    dist=root/"dist"
    if system=="Darwin":
        target=dist/(name+".app")
        executable=target/"Contents"/"MacOS"/name
    else:
        target=dist/name
        executable=target/(name+".exe" if system=="Windows" else name)
    subprocess.run([str(executable),"--self-check"],check=True,timeout=180)
    if system=="Linux":
        subprocess.run(["xvfb-run","-a",str(executable),"--gui-smoke"],check=True,timeout=180)
    output=root/"portable-output";output.mkdir(exist_ok=True)
    base=output/f"EquityLensStudio-{VERSION}-{system.lower()}-{platform.machine().lower()}"
    archive=Path(shutil.make_archive(str(base),"zip" if system=="Windows" else "gztar",root_dir=dist,base_dir=target.name))
    checksum=hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()
    (output/"SHA256SUMS.txt").write_text(f"{checksum}  {archive.name}\n",encoding="utf-8")
    (output/"build-info.json").write_text(json.dumps({"version":VERSION,"system":system,"machine":platform.machine(),"python":platform.python_version(),
        "commit":os.environ.get("GITHUB_SHA","local"),"archive":archive.name,"sha256":checksum,
        "runtime_self_check":"passed","gui_smoke":"passed under Xvfb" if system=="Linux" else "not run",
        "signing":"No trusted publisher signing or notarization claimed","optional_python_runtimes":"PyTorch and OpenCV excluded"},indent=2),encoding="utf-8")
    (output/"dependencies.txt").write_text(subprocess.check_output([sys.executable,"-m","pip","freeze"],text=True),encoding="utf-8")
    (output/"README.txt").write_text("Extract the entire archive, then launch EquityLensStudio (.exe on Windows, .app on macOS). Unsigned development preview; no installer, physical OS validation or publisher notarization. Keep the bundled directory intact. Optional PyTorch and OpenCV are source-run only. Use only for offline research.\n",encoding="utf-8")
if __name__=="__main__":main()
