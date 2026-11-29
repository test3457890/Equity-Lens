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
import vehicle_lab
import localization_lab
import advanced_vision
import local_ocr
import traffic_datasets
import sensor_research
import learned_detection
import segmentation_research
import ui_state
import privacy_lab
import media_privacy
from PIL import Image, ImageDraw, ImageTk

from version import VERSION
BG, INK, NAVY = "#dbe0e5", "#202b37", "#344a60"
LABS = ["Python foundations", "Linear regression", "Logistic regression", "Text sentiment", "Neural pattern recognition", "Neural robustness"]
SECTIONS = [
    ("VALIDATION", ["Overview", "Group audit", "Threshold explorer", "Stability tests"]),
    ("LEARNING LABS", LABS),
    ("INSPECTION", ["Dataset inspector", "Model library", "Notebook inspector", "Road-symbol laboratory"]),
    ("VEHICLE PERCEPTION", ["Vehicle perception lab", "Synthetic localization", "CNN research", "Traffic dataset inspection", "Synthetic sensor research", "Learned detection", "Segmentation research"]),
    ("PRIVACY LAB", ["Privacy laboratory", "Dataset minimization", "Artifact privacy"]),
    ("RESEARCH RECORDS", ["Project history", "Evidence assistant", "2020 project archive", "Methodology", "Evidence export"]),
]
VISIBLE = {
    "Essential": {"Overview", "Group audit", "Dataset inspector", "Project history", "Evidence assistant", "Evidence export", "Vehicle perception lab", "Privacy laboratory"},
    "Professional": {name for _, names in SECTIONS for name in names},
    "Technical": {"Overview", "Group audit", "Threshold explorer", "Stability tests", "Methodology", "Evidence export", "Neural robustness", "Dataset inspector", "Model library", "Notebook inspector", "Road-symbol laboratory", "Project history", "Evidence assistant", "Vehicle perception lab", "Privacy laboratory", "Dataset minimization", "Artifact privacy", "Synthetic localization", "CNN research", "Traffic dataset inspection", "Synthetic sensor research", "Learned detection", "Segmentation research"},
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
        self.local_state=None
        try:self.local_state=ui_state.LocalState(Path.home()/".equity-lens")
        except (OSError,ValueError):pass
        self.theme_name=self.local_state.theme() if self.local_state else "Light"
        self.palette={"surface":"white","ink":INK,"base":BG,"panel":"#f5f7f9","heading":"#cbd3db","bar":"#dce3e9"}
        self.data = self.labs = self.stable = None
        self.scans = {}
        self.model_records = []
        self.road = None
        self.project_store = projects.ProjectStore(Path.home()/".equity-lens"/"projects.sqlite3")
        self.assistant_text = None
        self.local_models = []
        self.local_model_choice = tk.StringVar(value="")
        self.tasks = queue.Queue()
        self.busy = False
        self.cancel_event=None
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
            ("File", [("Run synthetic benchmark",self.run_benchmark),("Open historical CSV audit",self.open_csv),("Export aggregate JSON",self.export),("Exit",self.close_app)]),
            ("Tests", [("Run learning labs",self.run_labs),("Run stability tests",self.run_stability)]),
            ("View", [(m,lambda m=m:self.set_mode(m)) for m in VISIBLE]+[("Light theme",lambda:self.set_theme("Light")),("Dark theme",lambda:self.set_theme("Dark"))]),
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
        self.cancel_button=ttk.Button(toolbar,text="Cancel task",command=self.cancel_active,state="disabled");self.cancel_button.pack(side="left",padx=5)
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
        self.protocol("WM_DELETE_WINDOW",self.close_app)
        self.bind("<Control-e>",lambda e:self.export())
        self.bind("<Control-s>",lambda e:self.save_project())
        self.bind("<Escape>",lambda e:self.cancel_active())
        self.apply_theme()
        self.after(100,self.poll)
        self.set_mode("Professional")
        self.run_benchmark()

    def apply_theme(self):
        dark=self.theme_name=="Dark"
        p={"surface":"#24313c","ink":"#e3ebf1","base":"#18232d","panel":"#1d2934","heading":"#344a60","bar":"#3b4d5d"} if dark else {"surface":"white","ink":INK,"base":BG,"panel":"#f5f7f9","heading":"#cbd3db","bar":"#dce3e9"}
        self.palette=p
        self.configure(bg=p["base"])
        self.style.configure(".",background=p["base"],foreground=p["ink"],fieldbackground=p["surface"])
        self.style.configure("Treeview",background=p["surface"],fieldbackground=p["surface"],foreground=p["ink"])
        self.style.configure("Treeview.Heading",background=p["heading"],foreground=p["ink"])
        self.style.configure("Header.TLabel",background=p["surface"],foreground=p["ink"])
        self.style.configure("White.TFrame",background=p["surface"])
        self.style.configure("White.TLabel",background=p["surface"],foreground=p["ink"])
        self.style.configure("TCombobox",fieldbackground=p["surface"],foreground=p["ink"])
        self.style.map("TCombobox",fieldbackground=[("readonly",p["surface"])],foreground=[("readonly",p["ink"])])
        self.style.map("TButton",background=[("active",p["heading"])],foreground=[("disabled","#89939c")])
        self.logbox.configure(bg=p["panel"],fg=p["ink"])

    def set_theme(self,theme):
        if theme not in ui_state.THEMES:return
        self.theme_name=theme
        self.apply_theme()
        self.open_view(self.view)
        if self.local_state:
            try:self.local_state.save_theme(theme)
            except (OSError,ValueError):self.log("FAIL   Local theme preference not saved")
        self.log("UI   Theme changed")

    def close_app(self):
        if self.busy:
            messagebox.showinfo("Research task active","Wait for the active task to finish or cancel it if supported. This prevents interruption of verified exports.")
            return
        self.destroy()

    def cancel_active(self):
        if self.cancel_event is not None:
            self.cancel_event.set()
            self.cancel_button.configure(state="disabled")
            self.status.set("CANCEL REQUESTED | waiting for safe checkpoint")
            self.log("CANCEL   Requested at next safe checkpoint")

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
        if self.local_state:
            event,_,message=msg.partition(" ")
            try:self.local_state.record(event,message.strip())
            except (OSError,ValueError):pass

    def task(self,name,fn,done,cancellable=False):
        if self.busy:return
        self.busy=True;self.status.set("RUNNING | "+name)
        self.cancel_event=threading.Event() if cancellable else None
        event=self.cancel_event
        self.cancel_button.configure(state="normal" if event is not None else "disabled")
        for b in self.buttons:b.configure(state="disabled")
        self.log("START  "+name)
        def worker():
            try:
                result=fn(event) if event is not None else fn()
                self.tasks.put((name,done,result,"Cancelled" if event is not None and event.is_set() else None))
            except InterruptedError:self.tasks.put((name,done,None,"Cancelled"))
            except Exception as e:self.tasks.put((name,done,None,type(e).__name__))
        threading.Thread(target=worker,daemon=True).start()

    def poll(self):
        try:
            name,done,result,error=self.tasks.get_nowait()
            self.busy=False
            if self.cancel_event is not None and self.cancel_event.is_set():error="Cancelled"
            self.cancel_event=None
            self.cancel_button.configure(state="disabled")
            for b in self.buttons:b.configure(state="normal")
            if error=="Cancelled":
                self.status.set("READY | research task cancelled");self.log("CANCEL   Research results discarded")
            elif error:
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
        if name=="Vehicle perception lab":self.vehicle_view();return
        if name=="Synthetic localization":self.localization_view();return
        if name=="CNN research":self.cnn_view();return
        if name=="Traffic dataset inspection":self.traffic_dataset_view();return
        if name=="Synthetic sensor research":self.sensor_view();return
        if name=="Learned detection":self.learned_detection_view();return
        if name=="Segmentation research":self.segmentation_view();return
        if name in ("Privacy laboratory","Dataset minimization","Artifact privacy"):self.privacy_view(name);return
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
            canvas=tk.Canvas(right,bg=self.palette["panel"],height=132,highlightthickness=0);canvas.pack(fill="both",expand=True)
            def redraw(_=None):
                canvas.delete("all");w=max(200,canvas.winfo_width());limit=max(.20,max((m["eo_gap"] or 0) for m in d["models"]));usable=max(65,w-190)
                for i,m in enumerate(d["models"]):
                    value=m["eo_gap"];y=12+i*34
                    canvas.create_text(6,y+10,text=(["Logistic","Forest","Reduced"][i] if d["mode"]=="synthetic" else "COMPAS"),anchor="w",fill=self.palette["ink"])
                    canvas.create_rectangle(100,y,100+usable,y+19,fill=self.palette["bar"],outline="")
                    if value is not None:canvas.create_rectangle(100,y,100+usable*value/limit,y+19,fill=NAVY,outline="")
                    canvas.create_text(w-5,y+10,text=fmt(value," pp"),anchor="e",fill=self.palette["ink"])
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

    def vehicle_view(self):
        self.subtitle.configure(text="Synthetic scenes | Annotated sign crops | Offline research only")
        controls=ttk.Frame(self.content,style="White.TFrame");controls.pack(fill="x",pady=(0,5))
        ttk.Button(controls,text="Run scene benchmark",command=lambda:self.task("Vehicle scene benchmark",vehicle_lab.benchmark,lambda r:self.set_inspection("Vehicle perception lab",r))).pack(side="left")
        r=self.scans.get("Vehicle perception lab")
        if not r:
            self.note("NOT RUN. Generates non-person synthetic scenes with disjoint train, validation and test splits; tests classification on annotated crops. Not object detection or driving.")
            return
        models=r["models"]
        mv=tk.StringVar(value=models[0]["name"]);cv=tk.StringVar(value="Clean")
        mc=ttk.Combobox(controls,textvariable=mv,values=[m["name"] for m in models],state="readonly",width=22);mc.pack(side="left",padx=5)
        cc=ttk.Combobox(controls,textvariable=cv,values=vehicle_lab.CONDITIONS,state="readonly",width=20);cc.pack(side="left",padx=5)
        upper=ttk.Frame(self.content,style="White.TFrame");upper.pack(fill="x")
        view=ttk.Label(upper,background=self.palette["surface"]);view.pack(side="left",padx=(0,12),pady=5)
        detail=ttk.Label(upper,text="",justify="left",style="White.TLabel",wraplength=380);detail.pack(side="left",anchor="n",pady=5)
        table=self.table(("Condition","Accuracy","Macro F1","Coverage","Accepted acc."),[],[180,105,105,105,125])
        sample=vehicle_lab.generate(r["seed"],"test",r["manifest"]["test"]["count"])[0]
        def current():return next(m for m in models if m["name"]==mv.get())
        def render():
            m=current();row=next(z for z in m["conditions"] if z["condition"]==cv.get());p=row["preview"]
            im=vehicle_lab.transform(sample,cv.get())
            draw=ImageDraw.Draw(im);draw.rectangle(sample.box,outline=(255,220,80),width=2)
            pic=ImageTk.PhotoImage(im.resize((288,192),Image.Resampling.NEAREST));view.configure(image=pic);view.image=pic
            ci=row["accuracy_ci"]
            detail.configure(text=f'FIXED SYNTHETIC TEST SCENE\n{sample.ident}\n\nGround truth: {r["preview_truth"]}\nCrop prediction: {p["prediction"]}\nModel confidence: {fmt(p["confidence"])} (not calibrated)\nDecision: {"ACCEPTED" if p["accepted"] else "ABSTAINED"}\nValidation threshold: {m["threshold"]:.2f}\n95% accuracy interval: {fmt(ci[0])} to {fmt(ci[1])}\n\nTrain / validation / test: 360 / 90 / 150')
        def refresh(_=None):
            table.delete(*table.get_children())
            for z in current()["conditions"]:
                table.insert("","end",iid=z["condition"],values=(z["condition"],fmt(z["accuracy"]),fmt(z["macro_f1"]),fmt(z["coverage"]),fmt(z["accepted_accuracy"])))
            table.selection_set(cv.get());render()
        def select(_=None):
            chosen=table.selection()
            if chosen:cv.set(chosen[0]);render()
        def choose(_=None):
            if table.selection()!=(cv.get(),):table.selection_set(cv.get())
            render()
        mc.bind("<<ComboboxSelected>>",refresh);cc.bind("<<ComboboxSelected>>",choose);table.bind("<<TreeviewSelect>>",select)
        refresh()
        self.note("Ground-truth boxes are supplied to classifiers. No localization, live video, physical vehicle control or safety certification.")

    def segmentation_view(self):
        name="Segmentation research"
        self.subtitle.configure(text="Supervised pixel classification | Synthetic semantic masks")
        ttk.Button(self.content,text="Train and test segmentation",command=lambda:self.task("Segmentation research",lambda event:segmentation_research.benchmark(cancel=event),lambda r:self.set_inspection(name,r),cancellable=True)).pack(anchor="w")
        result=self.scans.get(name)
        if not result:self.note("NOT RUN. Model receives RGB images; synthetic ground truth is used for training and scoring only.");return
        prev=result["preview"]
        scene=learned_detection.generate(result["seed"],"test",18)[prev["index"]]
        panels=ttk.Frame(self.content,style="White.TFrame");panels.pack(fill="x",pady=5)
        for label,image in (("RGB",scene.image),("Ground truth",segmentation_research.color_mask(scene.mask)),("Prediction",segmentation_research.color_mask(prev["mask"]))):
            pic=ImageTk.PhotoImage(image.resize((210,158),Image.Resampling.NEAREST))
            widget=ttk.Label(panels,image=pic,text=label,compound="top",style="White.TLabel");widget.image=pic;widget.pack(side="left",padx=3)
        self.note("Mean IoU "+fmt(result["mean_iou"])+" | Pixel accuracy "+fmt(result["pixel_accuracy"]))
        self.table(("Class","IoU","Ground truth pixels","Predicted pixels"),[(x["label"],fmt(x["iou"]),x["support"],x["predicted"]) for x in result["per_class"]],[120,100,140,140],True)
        self.note(result["limitation"])

    def learned_detection_view(self):
        name="Learned detection"
        self.subtitle.configure(text="Trainable full-frame multiclass detector | Synthetic signs, vehicles and barriers")
        controls=ttk.Frame(self.content,style="White.TFrame");controls.pack(fill="x",pady=4)
        ttk.Button(controls,text="Train and evaluate detector",command=lambda:self.task("Learned detection",lambda event:learned_detection.benchmark(cancel=event),lambda r:self.set_inspection(name,r),cancellable=True)).pack(side="left")
        ttk.Button(controls,text="Compare learned box refinement",command=lambda:self.task("Box refinement comparison",lambda event:learned_detection.refinement_benchmark(cancel=event),lambda r:self.set_inspection(name,r),cancellable=True)).pack(side="left",padx=5)
        result=self.scans.get(name)
        if not result:self.note("NOT RUN. Uses training windows labeled from synthetic annotations; the detector receives full RGB frames only at inference.");return
        generate=learned_detection.comparison_scenes if result.get("refinement") else learned_detection.generate
        scene=generate(result["seed"],"test",30)[result["preview_index"]]
        if result.get("refinement"):
            comparison=self.table(("Variant","mAP50","mAP75","FP","FN"),[(x["name"],fmt(x["map50"]),fmt(x["map75"]),x["fp"],x["fn"]) for x in result["comparison"]],[245,95,95,65,65],True)
            comparison.configure(height=2)
        panels=ttk.Frame(self.content,style="White.TFrame");panels.pack(fill="x",pady=5)
        colors=["#ff6666","#6bb5ff","#ffcf60"]
        for label,objects in (("Ground truth",scene.objects),("Learned detections",result["preview_predictions"])):
            im=scene.image.copy();draw=ImageDraw.Draw(im)
            for obj in objects:
                x1,y1,x2,y2=obj["box"];draw.rectangle((x1,y1,x2-1,y2-1),outline=colors[obj["label"]],width=2)
            pic=ImageTk.PhotoImage(im.resize((256,192)))
            widget=ttk.Label(panels,image=pic,text=label,compound="top",style="White.TLabel");widget.image=pic;widget.pack(side="left",padx=5)
        self.note("Colors: red sign | blue vehicle | amber barrier. mAP50 "+fmt(result["map50"])+" | mAP75 "+fmt(result["map75"])+f' | CPU p95 {result["latency_p95_ms"]:.1f} ms')
        self.table(("Class","Precision","Recall","F1","TP","FP","FN"),[(x["label"],fmt(x["precision"]),fmt(x["recall"]),fmt(x["f1"]),x["tp"],x["fp"],x["fn"]) for x in result["per_class"]],[120,90,90,80,70,70,70],True)
        self.note(result["limitation"])

    def sensor_view(self):
        name="Synthetic sensor research"
        self.subtitle.configure(text="Offline toy range simulation | Depth / LiDAR / radar analogues | No vehicle control")
        controls=ttk.Frame(self.content,style="White.TFrame");controls.pack(fill="x")
        ttk.Button(controls,text="Run repeatable sensor benchmark",command=lambda:self.task("Synthetic sensor fusion",lambda event:sensor_research.benchmark(cancel=event),lambda r:self.set_inspection(name,r),cancellable=True)).pack(side="left")
        level=tk.StringVar(value="1")
        frame=tk.StringVar(value="0")
        ttk.Label(controls,text="Severity").pack(side="left",padx=5)
        severity=ttk.Combobox(controls,textvariable=level,values=("1","2","3"),state="readonly",width=4);severity.pack(side="left")
        ttk.Label(controls,text="Frame").pack(side="left",padx=5)
        frames=ttk.Combobox(controls,textvariable=frame,values=tuple(map(str,range(60))),state="readonly",width=5);frames.pack(side="left")
        canvas=tk.Canvas(self.content,width=540,height=230,bg="#18232d",highlightthickness=0);canvas.pack(anchor="w",pady=5)
        def draw(event=None):
            canvas.delete("all")
            palette={"truth":"white","depth":"#55bfff","lidar":"#5dd69a","radar":"#e6b96e","fusion":"#ee79cc"}
            canvas.create_line(24,115,510,115,fill="#526272")
            for name_,points in sensor_research.preview(int(frame.get()),severity=int(level.get())).items():
                for x,y in points:
                    a,b=24+x*8,115-y*12
                    canvas.create_oval(a-2,b-2,a+2,b+2,fill=palette[name_],outline="")
            for i,(key,color) in enumerate(palette.items()):
                canvas.create_text(50+i*100,15,text=key,fill=color)
        severity.bind("<<ComboboxSelected>>",draw);frames.bind("<<ComboboxSelected>>",draw);draw()
        result=self.scans.get(name)
        if not result:self.note("NOT RUN. The preview is deterministic generated range data, not a recording from physical hardware.");return
        self.table(("Sensor","Severity","Coverage","RMSE m","MAE m","Rays"),[(x["sensor"],x["severity"],fmt(x["coverage"]),str(round(x["rmse_m"],3)) if x["rmse_m"] is not None else "N/A",str(round(x["mae_m"],3)) if x["mae_m"] is not None else "N/A",x["target_rays"]) for x in result["rows"]],[95,75,90,90,90,95])
        self.note(result["limitation"])

    def traffic_dataset_view(self):
        name="Traffic dataset inspection"
        self.subtitle.configure(text="Authorized local GTSRB / GTSDB annotation and integrity inspection")
        controls=ttk.Frame(self.content,style="White.TFrame");controls.pack(fill="x")
        def gtsrb():
            if self.busy:return
            folder=filedialog.askdirectory(title="Choose normalized GTSRB split directory")
            if not folder or not messagebox.askokcancel("Authorized dataset","Confirm local research rights and that this directory is suitable for private offline inspection. No data is uploaded."):return
            self.task("GTSRB split validation",lambda:traffic_datasets.inspect_gtsrb(folder),lambda r:self.set_inspection(name,r))
        def gtsdb():
            if self.busy:return
            source=filedialog.askopenfilename(title="Choose local GTSDB annotation file",filetypes=[("Annotation file",("*.txt","*.csv"))])
            if not source or not messagebox.askokcancel("Authorized dataset","Confirm research rights and privacy review of local road imagery. Only annotation-referenced images are decoded."):return
            self.task("GTSDB annotation validation",lambda:traffic_datasets.inspect_gtsdb(source),lambda r:self.set_inspection(name,r))
        ttk.Button(controls,text="Inspect normalized GTSRB splits",command=gtsrb).pack(side="left")
        ttk.Button(controls,text="Inspect GTSDB annotations",command=gtsdb).pack(side="left",padx=5)
        self.note("No dataset downloads or redistribution. GTSRB root requires separate train, validation and test folders; train/validation track IDs must not cross.")
        result=self.scans.get(name)
        if not result:self.note("NOT RUN. Only authorized datasets; no external training or benchmark claims.");return
        if "splits" in result:
            self.note("Leakage: "+result["leakage_check"])
            self.table(("Split","Images","Duplicates","Cross-split pixels","dHash candidates","Track overlap"),[(x["split"],x["images"],x["duplicate_pixels"],x["cross_split_duplicate_pixels"],x["cross_split_equal_dhash_candidates"],x["cross_split_track_rows"]) for x in result["splits"]],[100,85,90,120,120,100])
        else:
            self.table(("Metric","Result"),[(k,str(result[k])) for k in ("annotated_images","annotations","duplicate_annotations","manifest_sha256")],[220,400],True)
        self.note(result["limitation"])

    def cnn_view(self):
        name="CNN research"
        self.subtitle.configure(text="Learned convolutional filters | Synthetic sign crops | CPU")
        controls=ttk.Frame(self.content,style="White.TFrame");controls.pack(fill="x")
        ttk.Button(controls,text="Train NumPy CNN",command=lambda:self.task("CNN research",lambda event:advanced_vision.benchmark(cancel=event),lambda r:self.set_inspection(name,r),cancellable=True)).pack(side="left")
        ttk.Button(controls,text="Train optional PyTorch CNN",command=lambda:self.task("PyTorch CNN research",lambda event:advanced_vision.benchmark(backend="torch",cancel=event),lambda r:self.set_inspection(name,r),cancellable=True)).pack(side="left",padx=5)
        result=self.scans.get(name)
        if not result:self.note("NOT RUN. Trains from scratch using disjoint synthetic training, validation and test scenes. No model download.");return
        self.note("Backend: "+result.get("backend","numpy"))
        self.note(f'Validation temperature: {result["temperature"]:.2f} | Abstention threshold: {result["threshold"]:.2f} | OOD fixture abstention: '+fmt(result["ood"]["abstention_rate"]))
        self.table(("Condition","Accuracy","F1","Coverage","ECE","Brier","NLL"),[(x["condition"],fmt(x["accuracy"]),fmt(x["macro_f1"]),fmt(x["coverage"]),fmt(x["calibration"]["ece_10_bins"]),f'{x["calibration"]["multiclass_brier"]:.3f}',f'{x["calibration"]["nll"]:.3f}') for x in result["rows"]],[150,85,80,85,75,80,80])
        self.note(result["limitation"])

    def localization_view(self):
        name="Synthetic localization"
        self.subtitle.configure(text="Full-frame synthetic sign localization | CPU only | Untrained color heuristic")
        ttk.Button(self.content,text="Run localization and robustness sweep",command=lambda:self.task("Synthetic localization",lambda event:localization_lab.benchmark(cancel=event),lambda r:self.set_inspection(name,r),cancellable=True)).pack(anchor="w")
        controls=ttk.Frame(self.content,style="White.TFrame");controls.pack(fill="x",pady=4)
        condition=tk.StringVar(value="Clean");level=tk.StringVar(value="3")
        cc=ttk.Combobox(controls,textvariable=condition,values=("Clean",)+localization_lab.CONDITIONS+("Privacy redaction",),state="readonly",width=24);cc.pack(side="left")
        lc=ttk.Combobox(controls,textvariable=level,values=("1","2","3"),state="readonly",width=4);lc.pack(side="left",padx=6)
        ttk.Label(controls,text="Severity (ignored for clean/redaction)",style="White.TLabel").pack(side="left")
        panel=ttk.Frame(self.content,style="White.TFrame");panel.pack(fill="x")
        left=ttk.Label(panel,background=self.palette["surface"]);left.pack(side="left",padx=4)
        right=ttk.Label(panel,background=self.palette["surface"]);right.pack(side="left",padx=4)
        scene=vehicle_lab.generate(42,"test",30)[0]
        def preview(_=None):
            selected=condition.get()
            image=scene.image.copy() if selected=="Clean" else vehicle_lab.transform(scene,selected) if selected=="Privacy redaction" else localization_lab.disturbed(scene,selected,int(level.get()))
            actual=image.copy()
            ImageDraw.Draw(actual).rectangle((scene.box[0],scene.box[1],scene.box[2]-1,scene.box[3]-1),outline=(255,255,255),width=2)
            predicted=image.copy()
            for d in localization_lab.detect(image):
                x1,y1,x2,y2=d["box"];ImageDraw.Draw(predicted).rectangle((x1,y1,x2-1,y2-1),outline=(0,255,255),width=2)
            for widget,im,label in ((left,actual,"Ground truth"),(right,predicted,"Full-frame predictions")):
                pic=ImageTk.PhotoImage(im.resize((230,153)));widget.configure(image=pic,text=label,compound="top");widget.image=pic
        cc.bind("<<ComboboxSelected>>",preview);lc.bind("<<ComboboxSelected>>",preview);preview()
        result=self.scans.get(name)
        if not result:self.note("NOT RUN. Preview uses synthetic imagery; run the benchmark to record aggregate evidence.");return
        self.table(("Condition","Level","TP","FP","FN","F1","AP50","AP75","p95 ms","FPS"),[(x["condition"],x["severity"],x["tp"],x["fp"],x["fn"],fmt(x["f1"]),fmt(x["ap"]),fmt(x["ap75"]),f'{x["latency_p95_ms"]:.2f}',f'{x["throughput_fps"]:.1f}') for x in result["rows"]],[150,65,65,65,65,65,70,70,80,70])
        self.note(result["limitation"])

    def privacy_view(self,name):
        self.subtitle.configure(text="Offline privacy research | Review outputs before sharing")
        if name=="Privacy laboratory":
            ttk.Button(self.content,text="Run synthetic privacy verification",command=lambda:self.task("Privacy verification",privacy_lab.benchmark,lambda r:self.set_inspection(name,r))).pack(anchor="w")
            before,after=privacy_lab.fixture_image()
            pictures=ttk.Frame(self.content,style="White.TFrame");pictures.pack(fill="x",pady=6)
            for caption,im in [("Before | planted test marker",before),("After | opaque selected region",after)]:
                panel=ttk.Frame(pictures,style="White.TFrame");panel.pack(side="left",padx=(0,12))
                ttk.Label(panel,text=caption,style="White.TLabel").pack(anchor="w")
                pic=ImageTk.PhotoImage(im.resize((230,153)));label=ttk.Label(panel,image=pic,background=self.palette["surface"]);label.image=pic;label.pack()
            r=self.scans.get(name)
            if r:
                self.table(("Fixture check","Observed result"),[("Detected planted strings",r["tp"]),("Missed planted strings",r["fn"]),("False-positive toy strings",r["fp"]),("True negative toy strings",r["tn"]),("PNG pixel/chunk verification","PASS" if r["png_verified"] else "FAIL")],[300,200],True)
                q=r.get("image_quality")
                if q:
                    self.note(f'Pixel quality: RGB MSE {q["rgb_mse"]:.2f} | PSNR {q["psnr_db"]:.2f} dB | Changed pixels {q["changed_pixels"]:,} | Nonblack selected pixels {q["nonopaque_selected_pixels"]} | Changed unselected pixels {q["changed_unselected_pixels"]}')
            else:self.note("NOT RUN. The before/after preview is generated, not real user data.")
            v=self.scans.get("Vehicle perception lab")
            if v:self.note("Cross-lab utility: "+ "; ".join(m["name"]+": "+fmt(m["privacy_accuracy_delta"]," pp")+" accuracy change" for m in v["models"])+". Marker is outside the annotated sign crop; this does not establish utility for arbitrary redaction.")
            loc=self.scans.get("Synthetic localization")
            if loc:
                rows={x["condition"]:x for x in loc["rows"]}
                self.note("Full-frame sign localization AP50 after marker redaction: "+fmt(rows["Privacy redaction"]["ap"]-rows["Clean"]["ap"]," pp")+" change; synthetic marker only.")
            self.note("Eight authored toy strings and one synthetic image. No guarantee of privacy, anonymity or automatic detection.")
            return
        if name=="Dataset minimization":
            buttons=ttk.Frame(self.content,style="White.TFrame");buttons.pack(fill="x")
            ttk.Button(buttons,text="Inspect CSV schema",command=lambda:self.inspect_file(name,privacy_lab.schema,[("CSV","*.csv")])).pack(side="left",padx=(0,5))
            ttk.Button(buttons,text="Aggregate selected numeric columns",command=self.minimize_csv).pack(side="left")
            ttk.Button(buttons,text="Compare disclosure risk",command=self.disclosure_csv).pack(side="left",padx=5)
            self.note("Select one-based column indices explicitly. Only numeric non-sensitive columns with at least 25 nonmissing values qualify. Outputs contain counts only, not row values, means or names.")
            r=self.scans.get(name)
            if not r:self.note("NOT RUN.");return
            if "comparison" in r:
                self.note(f'Complete rows: {r["complete_rows"]:,} | Missing rows excluded: {r["excluded_missing_rows"]:,} | Minimum group: {r["minimum_group_size"]}')
                self.table(("Profile","Groups","Singletons","Small groups","Rows at risk","Fraction"),[(x["name"],x["groups"],x["singleton_rows"],x["small_groups"],x["rows_in_small_groups"],fmt(x["small_row_fraction"])) for x in r["comparison"]],[185,80,90,95,100,90],True)
            elif "columns" in r:
                self.note(f'Rows: {r["rows"]:,} | Duplicate rows beyond first: {r["duplicate_rows"]:,} | Columns: {r["column_count"]}')
                self.table(("Column","Missing","Numeric","Text","Mixed","Sensitive header","Pattern hits"),[(c["index"],c["missing"],c["numeric"],c["text"],c["mixed_type"],c["sensitive_header"],c["pattern_hits"]) for c in r["columns"]],[65,85,80,65,75,130,100])
            else:
                self.note(f'Selected columns: {r["selected_columns"]} | Excluded: {r["excluded_columns"]}')
                self.table(("Column index","Nonmissing count","Missing count"),[(c["column_index"],c["nonmissing_count"],c["missing_count"]) for c in r["counts"]],[160,200,200])
            self.note(r["limitation"]);return
        buttons=ttk.Frame(self.content,style="White.TFrame");buttons.pack(fill="x")
        ttk.Button(buttons,text="Clean notebook copy",command=self.clean_notebook).pack(side="left",padx=(0,5))
        ttk.Button(buttons,text="Verified PNG copy",command=self.clean_image).pack(side="left")
        ttk.Button(buttons,text="Inspect PCM WAV",command=lambda:self.inspect_file(name,media_privacy.inspect_wav,[("PCM WAV","*.wav")])).pack(side="left",padx=5)
        ttk.Button(buttons,text="Mute reviewed WAV ranges",command=self.clean_audio).pack(side="left")
        scans=ttk.Frame(self.content,style="White.TFrame");scans.pack(fill="x",pady=4)
        ttk.Button(scans,text="Optional local OCR scan",command=lambda:self.inspect_file(name,local_ocr.scan_ocr,[("JPEG or PNG",("*.jpg","*.jpeg","*.png"))])).pack(side="left")
        ttk.Button(scans,text="Optional QR geometry scan",command=lambda:self.inspect_file(name,local_ocr.scan_qr,[("JPEG or PNG",("*.jpg","*.jpeg","*.png"))])).pack(side="left",padx=5)
        ttk.Button(scans,text="Review OCR redaction candidates",command=lambda:self.clean_image(True)).pack(side="left",padx=5)
        self.note("OCR and QR adapters require separately installed reviewed local runtimes. Count scans remain available; OCR region review is transient and retains no recognized text.")
        self.note("Notebook cleaning removes outputs and metadata but retains source. Review code and markdown for private content. PNG export re-encodes oriented RGB pixels, optionally applying explicit opaque rectangles. No OCR, QR, face or object detection; unselected pixels may be sensitive.")
        r=self.scans.get(name)
        if r:self.table(("Output evidence","Result"),[(k,str(v)) for k,v in r.items() if k!="limitation"],[230,440]);self.note(r["limitation"])
        else:self.note("NOT RUN. Outputs require a new destination outside the repository. Originals are never overwritten.")

    def minimize_csv(self):
        if self.busy:return
        source=filedialog.askopenfilename(title="Select CSV for local count-only minimization",filetypes=[("CSV","*.csv")])
        if not source:return
        value=simpledialog.askstring("Numeric allowlist","One-based column indices separated by commas (example: 2,4):",parent=self)
        if value is None:return
        try:indices=[int(x.strip()) for x in value.split(",")]
        except ValueError:messagebox.showerror("Invalid input","Enter numeric column indices.");return
        self.task("Count-only minimization",lambda:privacy_lab.minimize(source,indices),lambda r:self.set_inspection("Dataset minimization",r))

    def disclosure_csv(self):
        if self.busy:return
        source=filedialog.askopenfilename(title="Select authorized local CSV",filetypes=[("CSV","*.csv")])
        if not source:return
        raw=simpledialog.askstring("Explicit numeric allowlist","Enter one-based column:bin-width pairs (example: 2:10,4:5). No sensitive columns.",parent=self)
        if raw is None:return
        minimum=simpledialog.askinteger("Minimum group size","Small-group threshold (2-1000):",initialvalue=25,minvalue=2,maxvalue=1000,parent=self)
        if minimum is None:return
        try:
            pairs=[v.strip().split(":") for v in raw.split(",")]
            if any(len(p)!=2 for p in pairs):raise ValueError()
            indices=[int(p[0]) for p in pairs];widths=[p[1] for p in pairs]
        except ValueError:messagebox.showerror("Invalid profile","Enter numeric column:width pairs.");return
        self.task("Aggregate disclosure-risk comparison",lambda:privacy_lab.disclosure_report(source,indices,widths,minimum),lambda r:self.set_inspection("Dataset minimization",r))

    def artifact_destination(self,suffix):
        dest=filedialog.asksaveasfilename(defaultextension=suffix,filetypes=[("New copy","*"+suffix)])
        if dest and Path(dest).resolve().is_relative_to(audit.ROOT.resolve()):
            messagebox.showerror("Choose private destination","Save transformed user inputs outside the repository.");return None
        return dest

    def clean_audio(self):
        if self.busy:return
        src=filedialog.askopenfilename(filetypes=[("PCM WAV","*.wav")])
        if not src:return
        try:info=media_privacy.inspect_wav(src)
        except Exception:messagebox.showerror("Invalid audio","Only bounded uncompressed PCM WAV is supported.");return
        raw=simpledialog.askstring("Reviewed mute ranges",f'Duration: {info["duration_seconds"]:.3f} seconds. Enter reviewed start,end ranges in seconds, separated by semicolons. Example: 0.5,1.2. Review source audio separately first.',parent=self)
        if not raw:return
        try:ranges=[tuple(float(v.strip()) for v in p.split(",")) for p in raw.split(";")]
        except ValueError:messagebox.showerror("Invalid ranges","Enter numeric start,end pairs.");return
        if not messagebox.askokcancel("Confirm audio copy","Mute only the specified intervals, preserving all other audio. No speech detection or guarantee of privacy. Review the output before sharing."):return
        dest=self.artifact_destination(".wav")
        if dest:self.task("Verified PCM WAV export",lambda:media_privacy.mute_wav(src,dest,ranges),lambda r:self.set_inspection("Artifact privacy",r))

    def clean_notebook(self):
        if self.busy:return
        src=filedialog.askopenfilename(filetypes=[("Notebook","*.ipynb")])
        if not src or not messagebox.askokcancel("Review required","Remove outputs and metadata only? Source code and text may retain sensitive content. No code will be executed."):return
        dest=self.artifact_destination(".ipynb")
        if dest:self.task("Notebook copy verification",lambda:privacy_lab.notebook_copy(src,dest),lambda r:self.set_inspection("Artifact privacy",r))

    def clean_image(self,ocr=False):
        if self.busy:return
        src=filedialog.askopenfilename(filetypes=[("JPEG or PNG",("*.jpg","*.jpeg","*.png"))])
        if not src:return
        try:im=privacy_lab.read_image(src)
        except Exception:messagebox.showerror("Invalid image","Only bounded single-frame JPEG or PNG supported.");return
        if ocr:
            self.task("Local OCR region proposal",lambda:local_ocr.scan_regions(im),
                      lambda findings:self.review_image(src,im,findings))
        else:self.review_image(src,im,[])

    def review_image(self,src,im,findings):
        # Findings and original pixels are transient, never stored in project evidence.
        fingerprint=privacy_lab.image_fingerprint(im)
        dlg=tk.Toplevel(self);dlg.title("Local image review");dlg.transient(self);dlg.grab_set()
        preview=im.copy();preview.thumbnail((650,400))
        pw,ph=preview.size
        photo=ImageTk.PhotoImage(preview)
        canvas=tk.Canvas(dlg,width=pw,height=ph,highlightthickness=0)
        canvas.create_image(0,0,anchor="nw",image=photo);canvas.image=photo
        canvas.pack(padx=8,pady=8)
        ttk.Label(dlg,text=f"Oriented source: {im.width} x {im.height}. Drag to select; orange = unselected OCR proposal, red = selected. OCR confidence is not privacy confidence.",wraplength=640).pack(padx=8)
        entry=ttk.Entry(dlg,width=82);entry.pack(padx=8,pady=5)
        status=ttk.Label(dlg,text=f"{len(findings)} proposed regions. None selected automatically.")
        status.pack()
        def rects():
            value=entry.get().strip()
            rows=[tuple(int(v.strip()) for v in p.split(",")) for p in value.split(";")] if value else []
            if len(rows)>500:raise ValueError("Too many rectangles")
            for row in rows:
                if len(row)!=4:raise ValueError("Invalid rectangle")
                a,b,c,d=row
                if not 0<=a<c<=im.width or not 0<=b<d<=im.height:raise ValueError("Invalid rectangle")
            return rows
        def draw():
            canvas.delete("region")
            def outline(box,color):
                a,b,c,d=box
                canvas.create_rectangle(a*pw/im.width,b*ph/im.height,c*pw/im.width,d*ph/im.height,
                                        outline=color,width=2,tags="region")
            for f in findings:outline(f["box"],"#ffad30")
            try:
                for box in rects():outline(box,"#ff3030")
            except ValueError:pass
        def set_rows(rows):
            entry.delete(0,"end")
            entry.insert(0,";".join(",".join(map(str,r)) for r in rows));draw()
        def add_all():
            try:rows=rects()
            except ValueError:return
            rows=list(dict.fromkeys(rows+[tuple(f["box"]) for f in findings]))
            if len(rows)>500:return
            set_rows(rows)
        origin=[]
        def press(event):origin[:]=[event.x,event.y]
        def release(event):
            if not origin:return
            import math
            x,y=origin;origin.clear()
            a=max(0,min(x,event.x));b=max(0,min(y,event.y))
            c=min(pw,max(x,event.x));d=min(ph,max(y,event.y))
            if c<=a or d<=b:return
            try:rows=rects()
            except ValueError:return
            if len(rows)>=500:return
            rows.append((int(a*im.width/pw),int(b*im.height/ph),
                         math.ceil(c*im.width/pw),math.ceil(d*im.height/ph)))
            set_rows(rows)
        canvas.bind("<ButtonPress-1>",press);canvas.bind("<ButtonRelease-1>",release)
        entry.bind("<KeyRelease>",lambda event:draw())
        if findings:
            listing=tk.Listbox(dlg,height=min(5,len(findings)),width=76,exportselection=False)
            for f in findings:listing.insert("end",f'{f["kind"]}: OCR confidence {f["ocr_confidence"]:.0%}, {f["box"]}')
            listing.pack(padx=8)
            def add_selected():
                try:rows=rects()
                except ValueError:return
                rows=list(dict.fromkeys(rows+[tuple(findings[i]["box"]) for i in listing.curselection()]))
                if len(rows)<=500:set_rows(rows)
            ttk.Button(dlg,text="Select highlighted proposal",command=add_selected).pack()
            ttk.Button(dlg,text="Select all proposed regions",command=add_all).pack()
        ttk.Button(dlg,text="Clear selections",command=lambda:set_rows([])).pack()
        draw()
        def confirm():
            try:rows=rects()
            except ValueError:messagebox.showerror("Invalid rectangle","Review valid source pixel rectangles.",parent=dlg);return
            if not messagebox.askokcancel("Confirm reviewed output",f"Apply {len(rows)} selected opaque rectangles and remove PNG ancillary metadata? Unselected pixels may still be sensitive.",parent=dlg):return
            dlg.destroy();dest=self.artifact_destination(".png")
            if dest:self.task("Verified PNG copy",lambda:privacy_lab.image_export(src,dest,rows,expected_pixels=fingerprint),lambda r:self.set_inspection("Artifact privacy",r))
        ttk.Button(dlg,text="Review and choose new output",command=confirm).pack(pady=5)
        ttk.Button(dlg,text="Cancel",command=dlg.destroy).pack(pady=(0,5))

    def evidence(self):
        return {"version":VERSION,"audit":self.data,"learning":self.labs,"stability":self.stable,"inspections":self.scans,"model_records":self.model_records,"road_symbols":self.road}

    def project_view(self):
        self.note("Save named local research snapshots. SQLite retains aggregate evidence only; it is not encrypted and is not a secure deletion system. No automatic cloud sync.")
        controls=ttk.Frame(self.content,style="White.TFrame");controls.pack(fill="x",pady=4)
        ttk.Button(controls,text="Save current snapshot",command=self.save_project).pack(side="left",padx=4)
        ttk.Button(controls,text="Backup snapshots",command=self.backup_projects).pack(side="left",padx=4)
        ttk.Button(controls,text="Import trusted backup",command=self.import_projects).pack(side="left",padx=4)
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

    def backup_projects(self):
        if self.busy:return
        if not messagebox.askokcancel("Private backup","Back up all saved aggregate snapshots and project names to a new unencrypted local JSON file? Keep it private."):return
        dest=self.artifact_destination(".json")
        if dest:self.task("Research backup",lambda:self.project_store.backup(dest),lambda r:self.log("BACKUP | "+str(r["count"])+" snapshots | SHA-256 "+r["sha256"][:12]))

    def import_projects(self):
        if self.busy:return
        source=filedialog.askopenfilename(filetypes=[("Trusted Studio backup","*.json")])
        if not source or not messagebox.askokcancel("Import backup","Only import a backup you created and trust. Checksums detect corruption, not malicious modification. Existing records will not be replaced."):return
        def done(r):
            self.log("RECOVERY | "+str(r["imported"])+" imported | "+str(r["skipped"])+" duplicates skipped")
            self.open_view("Project history")
        self.task("Research backup import",lambda:self.project_store.import_backup(source),done)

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
        controls=ttk.Frame(self.content,style="White.TFrame");controls.pack(fill="x",pady=4)
        ttk.Button(controls,text="Discover installed models",command=self.discover_local_models).pack(side="left",padx=4)
        ttk.Combobox(controls,textvariable=self.local_model_choice,values=[m["name"] for m in self.local_models],state="readonly",width=26).pack(side="left",padx=4)
        ttk.Button(controls,text="Optional local Ollama explanation",command=self.ask_ollama).pack(side="left",padx=4)
        if self.local_models:
            self.table(("Local tag","Service-reported digest","License"),[(m["name"],m["reported_digest"] or "Unavailable",m["license"]) for m in self.local_models],[160,350,100],True)
            self.note("Digest reported by the service, not independently verified. Review model license and local service configuration before use.")
        box=tk.Text(self.content,wrap="word",bg=self.palette["panel"],fg=self.palette["ink"],height=16,font=("Segoe UI",10))
        box.pack(fill="both",expand=True,pady=8)
        box.insert("1.0",self.assistant_text or "No explanation yet. Run a benchmark first.")
        box.configure(state="disabled")

    def explain_evidence(self):
        if self.busy or not self.data:return
        self.assistant_text=evidence_assistant.explain(self.data)
        self.open_view("Evidence assistant")

    def discover_local_models(self):
        if self.busy:return
        if not messagebox.askokcancel("Local discovery","Query only the loopback Ollama model list? No datasets or prompts are sent."):return
        def done(records):
            self.local_models=records
            self.local_model_choice.set("")
            self.open_view("Evidence assistant")
            if not records:messagebox.showinfo("Local models","No eligible installed local tags returned.")
        self.task("Discover local model tags",evidence_assistant.installed_models,done)

    def ask_ollama(self):
        if self.busy or not self.data:return
        if self.data["mode"]!="synthetic":messagebox.showinfo("Unavailable","Model interpretation is limited to synthetic aggregate metrics.");return
        model=self.local_model_choice.get() or simpledialog.askstring("Local model","Installed local Ollama model tag (example: llama3.2:3b). No model is downloaded.",parent=self)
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

if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--self-check"]:
        assert len(vehicle_lab.generate(42,"test",3))==3
        assert sensor_research.benchmark()["frames_per_severity"]==60
        assert privacy_lab.benchmark()["png_verified"]
        print("Equity Lens Studio",VERSION,"packaged runtime check passed")
    elif sys.argv[1:]==["--gui-smoke"]:
        app=Studio()
        def stop_when_ready():
            if app.busy:app.after(100,stop_when_ready)
            else:app.destroy()
        app.after(100,stop_when_ready)
        app.mainloop()
        if not app.data:raise RuntimeError("Startup benchmark failed")
    else:Studio().mainloop()
