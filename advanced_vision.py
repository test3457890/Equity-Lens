"""Trainable CPU convolutional classifier on synthetic annotated crops only.

No model downloads, unsafe deserialization, external datasets or road safety claim.
"""
import numpy as np
from PIL import Image
from numpy.lib.stride_tricks import sliding_window_view
import vehicle_lab

def batch(scenes,condition="Clean"):
    return np.stack([np.asarray(vehicle_lab.transform(s,condition).crop(s.box).convert("L").resize((16,16),Image.Resampling.BILINEAR),dtype=np.float32)/255 for s in scenes])

def softmax(logits):
    z=logits-logits.max(axis=1,keepdims=True)
    e=np.exp(z)
    return e/e.sum(axis=1,keepdims=True)

class CNN:
    """One learned convolution, ReLU, 2x2 average pooling and learned dense head."""
    def __init__(self,seed=42):
        rng=np.random.default_rng(seed)
        self.filters=rng.normal(0,.2,(8,3,3)).astype(np.float32)
        self.bias=np.zeros(8,dtype=np.float32)
        self.head=rng.normal(0,.05,(7*7*8,3)).astype(np.float32)
        self.offset=np.zeros(3,dtype=np.float32)

    def forward(self,x):
        windows=sliding_window_view(x,(3,3),axis=(1,2))
        z=np.einsum("nhwij,kij->nhwk",windows,self.filters,optimize=True)+self.bias
        a=np.maximum(z,0)
        pool=a.reshape(len(x),7,2,7,2,8).mean(axis=(2,4))
        flat=pool.reshape(len(x),-1)
        return flat@self.head+self.offset,(windows,z,flat)

    def fit(self,x,y,seed=42,epochs=24,cancel=None):
        rng=np.random.default_rng(seed)
        for _ in range(epochs):
            order=rng.permutation(len(x))
            for start in range(0,len(x),32):
                if cancel is not None and cancel.is_set():raise InterruptedError('Cancelled')
                ids=order[start:start+32]
                logits,(windows,z,flat)=self.forward(x[ids])
                error=softmax(logits)
                error[np.arange(len(ids)),y[ids]]-=1
                error/=len(ids)
                grad_head=flat.T@error
                grad_offset=error.sum(axis=0)
                grad_pool=(error@self.head.T).reshape(-1,7,7,8)
                grad_z=np.repeat(np.repeat(grad_pool,2,axis=1),2,axis=2)*.25*(z>0)
                grad_filters=np.einsum("nhwij,nhwk->kij",windows,grad_z,optimize=True)
                grad_bias=grad_z.sum(axis=(0,1,2))
                for param,grad in ((self.filters,grad_filters),(self.bias,grad_bias),(self.head,grad_head),(self.offset,grad_offset)):
                    param-=.08*grad

    def logits(self,x):
        return self.forward(x)[0]

class TorchCNN:
    """Optional Torch CPU runtime; training from scratch, no weight loading."""
    def __init__(self,seed=42):
        try:
            import torch
        except ImportError as exc:raise ValueError("Optional reviewed PyTorch install required") from exc
        self.torch=torch
        torch.manual_seed(seed)
        self.net=torch.nn.Sequential(torch.nn.Conv2d(1,8,3),torch.nn.ReLU(),torch.nn.AvgPool2d(2),
                                     torch.nn.Flatten(),torch.nn.Linear(8*7*7,3)).cpu()
    def fit(self,x,y,seed=42,epochs=24,cancel=None):
        torch=self.torch
        optimizer=torch.optim.SGD(self.net.parameters(),lr=.08)
        rng=np.random.default_rng(seed)
        xt=torch.from_numpy(x[:,None]);yt=torch.from_numpy(y).long()
        self.net.train()
        for _ in range(epochs):
            order=rng.permutation(len(x))
            for start in range(0,len(x),32):
                if cancel is not None and cancel.is_set():raise InterruptedError('Cancelled')
                ids=order[start:start+32]
                optimizer.zero_grad()
                loss=torch.nn.functional.cross_entropy(self.net(xt[ids]),yt[ids])
                loss.backward();optimizer.step()
    def logits(self,x):
        self.net.eval()
        with self.torch.no_grad():
            return self.net(self.torch.from_numpy(x[:,None])).numpy()

def calibration(y,prob):
    confidence=prob.max(axis=1)
    correct=prob.argmax(axis=1)==y
    ece=0.0
    for i in range(10):
        mask=(confidence>=i/10)&((confidence<(i+1)/10) if i<9 else (confidence<=1))
        if mask.any():ece+=float(mask.mean()*abs(correct[mask].mean()-confidence[mask].mean()))
    truth=np.eye(3)[y]
    return {"ece_10_bins":ece,"multiclass_brier":float(np.mean(np.sum((prob-truth)**2,axis=1))),
            "nll":float(-np.log(np.clip(prob[np.arange(len(y)),y],1e-12,1)).mean())}

def benchmark(seed=42,backend="numpy",cancel=None):
    if backend not in ("numpy","torch"):raise ValueError("Unknown CNN backend")
    train=vehicle_lab.generate(seed,"train",180)
    val=vehicle_lab.generate(seed,"validation",60)
    test=vehicle_lab.generate(seed,"test",90)
    ytrain=np.array([s.label for s in train])
    yval=np.array([s.label for s in val])
    ytest=np.array([s.label for s in test])
    model=CNN(seed) if backend=="numpy" else TorchCNN(seed)
    model.fit(batch(train),ytrain,seed,cancel=cancel)
    logits=model.logits(batch(val))
    temperature=min((.5,.75,1.,1.5,2.,3.),key=lambda t:calibration(yval,softmax(logits/t))["nll"])
    pv=softmax(logits/temperature)
    conf=pv.max(axis=1)
    candidates=[t for t in (.4,.5,.6,.7,.8,.9) if (conf>=t).mean()>=.8]
    threshold=max(candidates,default=.34)
    rows=[]
    for condition in vehicle_lab.CONDITIONS:
        if cancel is not None and cancel.is_set():raise InterruptedError('Cancelled')
        logits=model.logits(batch(test,condition))
        prob=softmax(logits/temperature)
        m=vehicle_lab.metrics(ytest,prob,threshold)
        m.update(condition=condition,calibration=calibration(ytest,prob))
        if condition=="Clean":m["uncalibrated"]=calibration(ytest,softmax(logits))
        rows.append(m)
    rng=np.random.default_rng(seed+100)
    ood=np.concatenate([np.zeros((10,16,16),dtype=np.float32),np.ones((10,16,16),dtype=np.float32),rng.random((20,16,16),dtype=np.float32)])
    confidence=softmax(model.logits(ood)/temperature).max(axis=1)
    return {"mode":"trained synthetic crop CNN","backend":backend,"seed":seed,"manifest":{k:vehicle_lab.manifest(v) for k,v in (("train",train),("validation",val),("test",test))},
            "temperature":temperature,"threshold":threshold,"rows":rows,
            "ood":{"n":len(ood),"abstention_rate":float((confidence<threshold).mean()),"mean_confidence":float(confidence.mean())},
            "limitation":"Trained convolutional crop classifier, not object detection. Temperature and threshold selected on validation only. OOD fixtures are blank, white and noise; no real-world unknown-object or safety guarantee."}
