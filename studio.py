"""Local research desktop. No individual risk scores or operational recommendations."""
import json
import queue
import threading
import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
import audit
import learning
import inspection
import perception
import projects
import evidence_assistant

VERSION = "0.5.0-alpha"
BG, INK, NAVY = "#dbe0e5", "#202b37", "#344a60"
LABS = ["Python foundations", "Linear regression", "Logistic regression", "Text sentiment", "Neural pattern recognition", "Neural robustness"]
SECTIONS = [
    ("VALIDATION", ["Overview", "Group audit", "Threshold explorer", "Stability tests"]),
    ("LEARNING LABS", LABS),
    ("INSPECTION", ["Dataset inspector", "Model library", "Notebook inspector", "Road-symbol laboratory"]),
    ("RESEARCH RECORDS", ["Project history", "Evidence assistant", "2020 project archive", "Methodology", "Evidence export"]),
]
VISIBLE = {
    "Essential": {"Overview", "Group audit", "Dataset inspector", "Project history", "Evidence assistant", "Evidence export"},
    "Professional": {name for _, names in SECTIONS for name in names},
    "Technical": {"Overview", "Group audit", "Threshold explorer", "Stability tests", "Methodology", "Evidence export", "Neural robustness", "Dataset inspector", "Model library", "Notebook inspector", "Road-symbol laboratory", "Project history", "Evidence assistant"},
}

def fmt(value, unit="%"):
    return "N/A" if value is None else f"{100*value:.1f}{unit}"

class Studio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Equity Lens Studio | Research & Algorithm Validation")
        self.geometry("1280x820")
        self.minsize(960,650)
        self.configure(bg=BG)
        self.data = self.labs = self.stable = None
        self.scans = {}
        self.model_records = []
        self.road = None
        self.project_store = projects.ProjectStore(Path.home()/".equity-lens"/"projects.sqlite3")
        self.assistant_text = None
        self.tasks = queue.Queue()
        self.busy = False
        self.view = "Overview"
        self.mode = tk.StringVar(value="Professional")
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure(".", font=("Segoe UI",10), background=BG, foreground=INK)
        self.style.configure("TButton", padding=(9,5), borderwidth=1)
        self.style.configure("Treeview", background="white", fieldbackground="white", rowheight=28, foreground=INK)
        self.style.configure("Treeview.Heading", background="#cbd3db", font=("Segoe UI",10,"bold"))
        self.style.map("Treeview", background=[("selected",NAVY)], foreground=[("selected","white")])
        self.style.configure("Header.TLabel", font=("Segoe UI",17,"bold"), background="white")
        self.style.configure("White.TFrame", background="white")
        self.style.configure("White.TLabel", background="white")
        menu = tk.Menu(self)
        for title, items in [
            ("File", [("Run synthetic benchmark",self.run_benchmark),("Open historical CSV audit",self.open_csv),("Export aggregate JSON",self.export),("Exit",self.destroy)]),
            ("Tests", [("Run learning labs",self.run_labs),("Run stability tests",self.run_stability)]),
            ("View", [(m,lambda m=m:self.set_mode(m)) for m in VISIBLE]),
            ("Help", [("Methodology",lambda:self.open_view("Methodology"))]),
        ]:
            sub=tk.Menu(menu,tearoff=False)
            for label,command in items:sub.add_command(label=label,command=command)
            menu.add_cascade(label=title,menu=sub)
        self.config(menu=menu)
        top=tk.Frame(self,bg=NAVY);top.pack(fill="x")
        tk.Label(top,text="EQUITY LENS  /  STUDIO",fg="white",bg=NAVY,font=("Segoe UI",14,"bold"),padx=12,pady=9).pack(side="left")
        tk.Label(top,text="ALGORITHM VALIDATION  |  RESEARCH ONLY",fg="#dce6ee",bg=NAVY,padx=12).pack(side="right")
        modes=ttk.Frame(self,padding=(8,4));modes.pack(fill="x")
        for m in VISIBLE:ttk.Radiobutton(modes,text=m,variable=self.mode,value=m,command=lambda:self.set_mode(self.mode.get())).pack(side="left",padx=(0,14))
        ttk.Label(modes,text="One shared research session | LOCAL / OFFLINE").pack(side="right")
        toolbar=ttk.Frame(self,padding=(8,5));toolbar.pack(fill="x")
        self.buttons=[]
        for label,cmd in [("Run benchmark",self.run_benchmark),("Open CSV audit",self.open_csv),("Run learning labs",self.run_labs),("Stability tests",self.run_stability),("Export JSON",self.export)]:
            b=ttk.Button(toolbar,text=label,command=cmd);b.pack(side="left",padx=(0,5));self.buttons.append(b)
        body=ttk.Panedwindow(self,orient="horizontal");body.pack(fill="both",expand=True,padx=7,pady=(0,5))
        left=ttk.Frame(body,width=270);body.add(left,weight=0)
        right=ttk.Panedwindow(body,orient="vertical");body.add(right,weight=1)
        ttk.Label(left,text=" RESEARCH WORKSPACE",font=("Segoe UI",10,"bold")).pack(fill="x",pady=5)
        self.nav=ttk.Treeview(left,show="tree",selectmode="browse");scroll=ttk.Scrollbar(left,orient="vertical",command=self.nav.yview);self.nav.configure(yscrollcommand=scroll.set);scroll.pack(side="right",fill="y");self.nav.pack(fill="both",expand=True)
        self.nav.bind("<<TreeviewSelect>>",self.navigate)
        pane=ttk.Frame(right,style="White.TFrame",padding=12);right.add(pane,weight=5)
        self.heading=ttk.Label(pane,text="",style="Header.TLabel");self.heading.pack(anchor="w")
        self.subtitle=ttk.Label(pane,text="",style="White.TLabel",wraplength=820);self.subtitle.pack(anchor="w",pady=(4,10))
        self.content=ttk.Frame(pane,style="White.TFrame");self.content.pack(fill="both",expand=True)
        logs=ttk.Frame(right);right.add(logs,weight=0)
        ttk.Label(logs,text=" EVENT LOG  /  CURRENT SESSION",font=("Segoe UI",10,"bold")).pack(fill="x",pady=3)
        self.logbox=tk.Text(logs,height=6,bg="#f4f6f8",fg=INK,font=("Consolas",10),relief="sunken",borderwidth=1,state="disabled");self.logbox.pack(fill="both",expand=True)
        self.status=tk.StringVar(value="READY")
        bar=ttk.Frame(self,padding=(7,3));bar.pack(fill="x")
        ttk.Label(bar,textvariable=self.status).pack(side="left")
        ttk.Label(bar,text=f"RESEARCH ONLY  |  No telemetry  |  v{VERSION}").pack(side="right")
        self.after(100,self.poll)
        self.set_mode("Professional")
        self.run_benchmark()

    def set_mode(self,mode):
        self.mode.set(mode)
        self.nav.delete(*self.nav.get_children())
        for section,names in SECTIONS:
            allowed=[n for n in names if n in VISIBLE[mode]]
            if allowed:
                parent=self.nav.insert("","end",text=section,open=True)
                for n in allowed:self.nav.insert(parent,"end",iid=n,text=n)
        self.show(self.view if self.view in VISIBLE[mode] else "Overview")

    def open_view(self,name):
        if name not in VISIBLE[self.mode.get()]:self.set_mode("Professional")
        self.show(name)

    def log(self,msg):
        line=f'{datetime.datetime.now().strftime("%H:%M:%S")}  {msg}'
        self.logbox.configure(state="normal");self.logbox.insert("end",line+"\n");self.logbox.see("end");self.logbox.configure(state="disabled")

    def task(self,name,fn,done):
        if self.busy:return
        self.busy=True;self.status.set("RUNNING | "+name)
        for b in self.buttons:b.configure(state="disabled")
        self.log("START  "+name)
        def worker():
            try:self.tasks.put((name,done,fn(),None))
            except Exception as e:self.tasks.put((name,done,None,type(e).__name__))
        threading.Thread(target=worker,daemon=True).start()

    def poll(self):
        try:
            name,done,result,error=self.tasks.get_nowait()
            self.busy=False
            for b in self.buttons:b.configure(state="normal")
            if error:
                self.status.set("FAILED | "+name);self.log("FAIL   "+name+" ("+error+")")
                messagebox.showerror("Research task failed","Verify input and schema. No rows were exported.")
            else:
                done(result);self.status.set("READY | "+name+" completed")
                self.log("PASS   "+name+" completed (not a fairness certification)")
        except queue.Empty:pass
        self.after(100,self.poll)

    def run_benchmark(self):self.task("Synthetic model benchmark",audit.experiment,self.set_data)
    def open_csv(self):
        if self.busy:return
        p=filedialog.askopenfilename(title="Select historical COMPAS CSV",filetypes=[("CSV","*.csv")])
        if p and messagebox.askokcancel("Historical audit","Use only an authorized COMPAS dataset. This retrospective audit reads allowlisted columns and exports aggregate results only. Do not share historical results without review."):
            self.task("Historical aggregate audit",lambda:audit.audit_historical(p),self.set_data)
    def set_data(self,result):
        self.data=result;self.show("Overview");self.log(f'INFO   {result["n"]:,} records; mode={result["mode"]}; aggregate evidence only')
    def run_labs(self):self.task("Educational learning labs",learning.learning_labs,self.set_labs)
    def set_labs(self,result):self.labs=result;self.open_view("Linear regression")
    def run_stability(self):self.task("Three-seed reproducibility check",learning.stability,self.set_stable)
    def set_stable(self,result):self.stable=result;self.open_view("Stability tests")
    def navigate(self,event):
        s=self.nav.selection()
        if s and s[0] in VISIBLE[self.mode.get()] and s[0]!=self.view:self.show(s[0])

    def table(self,cols,rows,widths=None,compact=False):
        frame=ttk.Frame(self.content,style="White.TFrame");frame.pack(fill="both",expand=not compact,pady=(0,8))
        t=ttk.Treeview(frame,columns=cols,show="headings",height=4 if compact else 8)
        v=ttk.Scrollbar(frame,orient="vertical",command=t.yview);h=ttk.Scrollbar(frame,orient="horizontal",command=t.xview)
        t.configure(yscrollcommand=v.set,xscrollcommand=h.set)
        v.pack(side="right",fill="y");h.pack(side="bottom",fill="x");t.pack(fill="both",expand=True)
        for i,c in enumerate(cols):
            t.heading(c,text=c,command=lambda c=c:self.sort(t,c))
            t.column(c,width=(widths or [145]*len(cols))[i],minwidth=65,anchor="w",stretch=i==0)
        for row in rows:t.insert("","end",values=row)
        return t
    def sort(self,t,col):
        def key(i):
            s=t.set(i,col)
            try:return (0,float(s.replace("%","").replace(" pp","").replace(",","")))
            except ValueError:return (1,s.lower())
        for idx,i in enumerate(sorted(t.get_children(""),key=key)):t.move(i,"",idx)
    def note(self,text):
        ttk.Label(self.content,text=text,style="White.TLabel",wraplength=830,justify="left").pack(anchor="w",pady=7)

    def show(self,name):
        if name not in VISIBLE[self.mode.get()]:return
        self.view=name
        if self.nav.selection()!=(name,):self.nav.selection_set(name);self.nav.see(name)
        for c in self.content.winfo_children():c.destroy()
        self.heading.configure(text=name)
        self.subtitle.configure(text="Local research evidence. No decisions about individual people.")
        d=self.data
        if name in ("Dataset inspector","Model library","Notebook inspector","Road-symbol laboratory"):
            self.inspection_view(name);return
        if name=="Project history":self.project_view();return
        if name=="Evidence assistant":self.assistant_view();return
        if name=="2020 project archive":
            self.note("Inspirit AI Scholars | July 2020 | Criminal Justice group project. Original notebooks and presentations remain private; the educational modules are independent reconstructions.")
            self.table(("Historical reported metric","Value"),[("Dataset","7,214 records"),("Logistic regression accuracy","65–70%"),("Random forest accuracy","70.2%"),("White defendants FPR","15.3%"),("Black defendants FPR","33.3%"),("White defendants FNR","66.1%"),("Black defendants FNR","35.0%")],[300,180])
            self.note("Archival figures only; not independently reproduced or comparable to synthetic results.");return
        if name=="Methodology":
            self.note("Synthetic experiments and retrospective aggregate auditing of existing historical scores only. No deployment, driving control or individual scoring.")
            self.note("FPR = FP/(FP+TN); FNR = FN/(FN+TP). Equalized-odds gap = larger of the group FPR and FNR ranges. Groups with fewer than 25 positive or negative outcomes are suppressed.")
            self.note("Accuracy, error parity, calibration and privacy can conflict. Recorded outcomes may reflect institutional bias. Passing checks is not proof of fairness.");return
        if name=="Evidence export":
            self.note("Save aggregate metrics and synthetic learning/stability results as JSON. No individual records, saved models or source notebooks. Historical aggregate files need review before sharing.")
            ttk.Button(self.content,text="Save aggregate JSON",command=self.export).pack(anchor="w");return
        if name in LABS:
            self.subtitle.configure(text="Independent educational exercise using authored or simulated data.")
            if not self.labs:self.note("NOT RUN. Select Run learning labs.");return
            _,desc,rows=next(x for x in self.labs if x[0]==name)
            self.note(desc);self.table(("Metric","Observed result"),rows,[300,200]);return
        if name=="Stability tests":
            self.subtitle.configure(text="Repeated synthetic holdout benchmarks; not external validation.")
            if not self.stable:self.note("NOT RUN. Select Stability tests.");return
            self.table(("Seed","Model","Accuracy","EO gap"),[(s["seed"],m["name"],fmt(m["accuracy"]),fmt(m["gap"]," pp")) for s in self.stable for m in s["models"]],[80,300,120,120]);return
        if not d:self.note("NOT RUN. Start a synthetic benchmark or open a historical audit.");return
        self.subtitle.configure(text=("SYNTHETIC BENCHMARK" if d["mode"]=="synthetic" else "HISTORICAL AGGREGATE AUDIT")+f' | {d["n"]:,} records | Not a fairness certification')
        if name=="Overview":
            t=self.table(("Model","Accuracy","FPR gap","FNR gap","EO gap","AUC"),[(m["name"],fmt(m["overall"]["accuracy"]),fmt(m["fpr_gap"]," pp"),fmt(m["fnr_gap"]," pp"),fmt(m["eo_gap"]," pp"),"N/A" if m["auc"] is None else f'{m["auc"]:.3f}') for m in d["models"]],[270,95,100,100,100,85],True)
            self.note(d["notes"])
            lower=ttk.Frame(self.content,style="White.TFrame");lower.pack(fill="both",expand=True)
            left=ttk.LabelFrame(lower,text=" Selected model / aggregate evidence ",padding=8);left.pack(side="left",fill="both",expand=True,padx=(0,5))
            right=ttk.LabelFrame(lower,text=" Equalized-odds gap / lower is smaller ",padding=8);right.pack(side="left",fill="both",expand=True,padx=(5,0))
            details=ttk.Label(left,text="",justify="left");details.pack(anchor="w")
            canvas=tk.Canvas(right,bg="#f5f7f9",height=132,highlightthickness=0);canvas.pack(fill="both",expand=True)
            def redraw(_=None):
                canvas.delete("all");w=max(200,canvas.winfo_width());limit=max(.20,max((m["eo_gap"] or 0) for m in d["models"]));usable=max(65,w-190)
                for i,m in enumerate(d["models"]):
                    value=m["eo_gap"];y=12+i*34
                    canvas.create_text(6,y+10,text=(["Logistic","Forest","Reduced"][i] if d["mode"]=="synthetic" else "COMPAS"),anchor="w",fill=INK)
                    canvas.create_rectangle(100,y,100+usable,y+19,fill="#dce3e9",outline="")
                    if value is not None:canvas.create_rectangle(100,y,100+usable*value/limit,y+19,fill=NAVY,outline="")
                    canvas.create_text(w-5,y+10,text=fmt(value," pp"),anchor="e",fill=INK)
            def inspect(_=None):
                sel=t.selection();row=t.item(sel[0],"values") if sel else ()
                m=next((m for m in d["models"] if row and m["name"]==row[0]),d["models"][0]);o=m["overall"]
                details.configure(text=f'{m["name"]}\n\nTP  {o["tp"]:,}    TN  {o["tn"]:,}\nFP  {o["fp"]:,}    FN  {o["fn"]:,}\n\nCommon threshold: {m["threshold"]}\nEligible groups: {len(m["groups"])}\nSelection rate: {fmt(o["selection"])}')
            canvas.bind("<Configure>",redraw);t.bind("<<TreeviewSelect>>",inspect);t.selection_set(t.get_children()[0]);inspect();return
        if name=="Group audit":
            choices=list(d["dimensions"]) if d["mode"]=="historical" else [m["name"] for m in d["models"]]
            var=tk.StringVar(value=choices[0]);cb=ttk.Combobox(self.content,textvariable=var,values=choices,state="readonly",width=45);cb.pack(anchor="w",pady=(0,5))
            t=self.table(("Group","N","TP","TN","FP","FN","FPR","FNR"),[],[140,70,65,65,65,65,100,100])
            detail=ttk.Label(self.content,text="",style="White.TLabel",wraplength=800);detail.pack(anchor="w")
            def model():return d["dimensions"][var.get()] if d["mode"]=="historical" else d["models"][choices.index(var.get())]
            def update(_=None):
                m=model();t.delete(*t.get_children())
                for g in m["groups"]:t.insert("","end",values=(g["group"],g["n"],g["tp"],g["tn"],g["fp"],g["fn"],fmt(g["fpr"]),fmt(g["fnr"])))
                detail.configure(text=f'Suppressed groups: {m["suppressed"]} | EO gap: {fmt(m["eo_gap"]," pp")}')
            def inspect(_=None):
                s=t.selection()
                if not s:return
                label=t.item(s[0],"values")[0]
                g=next((g for g in model()["groups"] if g["group"]==label),None)
                if g:
                    def ci(key):return "N/A" if g[key] is None else " to ".join(fmt(z) for z in g[key])
                    detail.configure(text=f"{label} | 95% Wilson intervals: FPR {ci('fpr_ci')}; FNR {ci('fnr_ci')}")
            t.bind("<<TreeviewSelect>>",inspect);cb.bind("<<ComboboxSelected>>",update);update();return
        if name=="Threshold explorer":
            if d["mode"]!="synthetic":self.note("UNAVAILABLE. Historical auditing uses a fixed existing score threshold.");return
            choices=[m["name"] for m in d["curves"]];v=tk.StringVar(value=choices[0])
            cb=ttk.Combobox(self.content,textvariable=v,values=choices,state="readonly",width=45);cb.pack(anchor="w")
            t=self.table(("Common threshold","Accuracy","FPR gap","FNR gap","EO gap"),[],[170,125,125,125,125])
            def update(_=None):
                t.delete(*t.get_children())
                for p in d["curves"][choices.index(v.get())]["points"]:
                    t.insert("","end",values=(f'{p["threshold"]:.3f}',fmt(p["overall"]["accuracy"]),fmt(p["fpr_gap"]," pp"),fmt(p["fnr_gap"]," pp"),fmt(p["eo_gap"]," pp")))
            cb.bind("<<ComboboxSelected>>",update);update()
            self.note("Exploratory held-out synthetic sensitivity only. Do not select production thresholds from this table.")

    def inspection_view(self,name):
        self.subtitle.configure(text="Offline inspection | Metadata and aggregate evidence only")
        if name=="Road-symbol laboratory":
            self.note("Independent synthetic shape classification exercise inspired by the 2020 Conscientious Cars topics. No actual road imagery, vehicle control, or safety validation.")
            ttk.Button(self.content,text="Run road-symbol benchmark",command=lambda:self.task("Synthetic road-symbol benchmark",perception.benchmark,self.set_road)).pack(anchor="w")
            if not self.road:self.note("NOT RUN.");return
            r=self.road
            self.table(("Condition","Holdout images","Accuracy"),[(a["condition"],a["n"],fmt(a["accuracy"])) for a in r["conditions"]],[300,150,125],True)
            self.note("Rows are the same held-out synthetic symbols under distinct transformations; performance is not real-world driving accuracy.")
            self.table(("Actual class","Predicted circle","Predicted triangle","Predicted square"),[(label,*row) for label,row in zip(r["labels"],r["conditions"][0]["confusion"])],[180,150,150,150],True)
            return
        if name=="Dataset inspector":
            self.note("Bounded CSV inspection: missingness, possible sensitive headers and pattern hits. No raw values or column names retained. A zero count does not prove privacy.")
            ttk.Button(self.content,text="Inspect CSV",command=lambda:self.inspect_file(name,inspection.scan_csv,[("CSV","*.csv")])).pack(anchor="w")
        elif name=="Model library":
            self.note("Record file hashes and basic metadata of local .safetensors and .onnx files. Never deserializes or executes a model. No license, authenticity or security guarantee.")
            ttk.Button(self.content,text="Inspect model file",command=lambda:self.inspect_file(name,inspection.model_file,[("Model files",("*.safetensors","*.onnx"))])).pack(anchor="w")
            if self.model_records:
                self.table(("Format","Bytes","SHA-256","Inspection"),[(m["format"],m["bytes"],m["sha256"],m["inspection"]) for m in self.model_records],[110,100,420,220]);return
        else:
            self.note("Read notebook structure and count code, outputs and metadata without running code or retaining text. Original course materials are never bundled.")
            ttk.Button(self.content,text="Inspect notebook",command=lambda:self.inspect_file(name,inspection.notebook_file,[("Jupyter notebook","*.ipynb")])).pack(anchor="w")
        result=self.scans.get(name)
        if result is None:self.note("NOT RUN.");return
        self.table(("Inspection field","Result"),[(k,str(v)) for k,v in result.items() if not isinstance(v,list)],[285,420],True)
        if "columns" in result:
            self.table(("Column index","Missing","Sensitive header","Pattern hits"),[(c["index"],c["missing"],c["sensitive_header"],c["pattern_hits"]) for c in result["columns"]],[140,125,170,150])
    def inspect_file(self,name,fn,types):
        if self.busy:return
        p=filedialog.askopenfilename(title=name,filetypes=types)
        if p:self.task(name,lambda:fn(p),lambda r:self.set_inspection(name,r))
    def set_inspection(self,name,result):
        self.scans[name]=result
        if name=="Model library" and not any(m["sha256"]==result["sha256"] for m in self.model_records):self.model_records.append(result)
        self.open_view(name)
    def set_road(self,result):
        self.road=result;self.open_view("Road-symbol laboratory")

    def evidence(self):
        return {"version":VERSION,"audit":self.data,"learning":self.labs,"stability":self.stable,"inspections":self.scans,"model_records":self.model_records,"road_symbols":self.road}

    def project_view(self):
        self.note("Save named local research snapshots. SQLite retains aggregate evidence only; it is not encrypted and is not a secure deletion system. No automatic cloud sync.")
        ttk.Button(self.content,text="Save current snapshot",command=self.save_project).pack(anchor="w",pady=4)
        try:
            rows=self.project_store.list()
        except (OSError,ValueError,projects.StoreError):
            self.note("Project database unavailable or invalid.");return
        table=self.table(("ID","Project","UTC saved","Mode","Integrity SHA-256"),[(x["id"],x["name"],x["saved"],x["mode"],x["digest"][:16]) for x in rows],[70,210,205,110,155])
        def load():
            sel=table.selection()
            if sel and not self.busy:
                if messagebox.askokcancel("Restore snapshot","Replace current in-memory results with the saved aggregate snapshot?"):
                    self.restore_project(int(table.item(sel[0],"values")[0]))
        def remove():
            sel=table.selection()
            if sel and not self.busy and messagebox.askokcancel("Delete snapshot","Remove the selected local snapshot? This is not secure erasure."):
                try:self.project_store.delete(int(table.item(sel[0],"values")[0]));self.show("Project history")
                except (OSError,ValueError,projects.StoreError):messagebox.showerror("Delete failed","Unable to remove the selected snapshot.")
        ttk.Button(self.content,text="Restore selected",command=load).pack(side="left",padx=4)
        ttk.Button(self.content,text="Delete selected",command=remove).pack(side="left",padx=4)

    def save_project(self):
        if self.busy or not self.data:return
        if self.data["mode"]=="historical" and not messagebox.askokcancel("Save aggregate historical evidence","Save only aggregate historical metrics to the local unencrypted database? Do not share it without review."):return
        name=simpledialog.askstring("Save research snapshot","Project name (avoid personal information):",parent=self)
        if name is None:return
        try:
            self.project_store.save(name,self.evidence())
            self.log("PASS   Research snapshot saved locally");self.open_view("Project history")
        except (OSError,ValueError,projects.StoreError):messagebox.showerror("Save failed","Invalid name, evidence, or storage location.")

    def restore_project(self,ident):
        if self.busy:return
        try:
            d=self.project_store.load(ident)
            self.data=d["audit"];self.labs=d["learning"];self.stable=d["stability"];self.scans=d["inspections"];self.model_records=d["model_records"];self.road=d["road_symbols"]
            self.assistant_text=None;self.open_view("Overview");self.log("PASS   Saved aggregate snapshot restored")
        except (OSError,ValueError,projects.StoreError):messagebox.showerror("Restore failed","Snapshot missing, corrupt, or incompatible.")

    def assistant_view(self):
        self.note("Offline evidence explainer uses deterministic calculations, not a language model. Optional Ollama interpretation is limited to the numeric synthetic benchmark and requires an installed local model.")
        ttk.Button(self.content,text="Explain current evidence",command=self.explain_evidence).pack(anchor="w",pady=4)
        ttk.Button(self.content,text="Optional local Ollama explanation",command=self.ask_ollama).pack(anchor="w",pady=4)
        box=tk.Text(self.content,wrap="word",bg="#f5f7f9",fg=INK,height=16,font=("Segoe UI",10))
        box.pack(fill="both",expand=True,pady=8)
        box.insert("1.0",self.assistant_text or "No explanation yet. Run a benchmark first.")
        box.configure(state="disabled")

    def explain_evidence(self):
        if self.busy or not self.data:return
        self.assistant_text=evidence_assistant.explain(self.data)
        self.open_view("Evidence assistant")

    def ask_ollama(self):
        if self.busy or not self.data:return
        if self.data["mode"]!="synthetic":messagebox.showinfo("Unavailable","Model interpretation is limited to synthetic aggregate metrics.");return
        model=simpledialog.askstring("Local model","Installed local Ollama model tag (example: llama3.2:3b). No model is downloaded.",parent=self)
        if not model:return
        if not messagebox.askokcancel("Local service","Send only synthetic numeric benchmark metrics to the local Ollama service at 127.0.0.1:11434? Confirm the model and service are offline and locally configured."):return
        data=self.data
        self.task("Optional local model explanation",lambda:evidence_assistant.ollama(data,model),self.set_explanation)

    def set_explanation(self,text):
        self.assistant_text=text;self.open_view("Evidence assistant")

    def export(self):
        if self.busy:return
        if not self.data:messagebox.showinfo("No evidence","Run an audit first.");return
        path=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json")],initialfile="equity-lens-evidence.json")
        if path:
            try:
                if self.data["mode"]=="historical" and Path(path).resolve().is_relative_to(audit.ROOT.resolve()):raise ValueError("Historical evidence must be saved outside repository")
                digest=inspection.write_evidence(path,self.evidence())
                self.log("PASS   Aggregate JSON reopened and verified | SHA-256 "+digest[:12])
            except (OSError,ValueError):messagebox.showerror("Export failed","Unable to write the selected file.")

if __name__=="__main__":Studio().mainloop()
