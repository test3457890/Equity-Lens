"""Synthetic road-symbol pattern classification; not a vehicle perception or control system."""
import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
LABELS=["circle","triangle","square"]
def fixture(seed,n):
    r=np.random.default_rng(seed);labels=np.arange(n)%3;r.shuffle(labels)
    xx,yy=np.meshgrid(np.arange(24),np.arange(24));images=[]
    for c in labels:
        x=xx-11.5-r.uniform(-2.0,2.0);y=yy-11.5-r.uniform(-2.0,2.0);s=r.uniform(5.5,8.0)
        if c==0:mask=x*x+y*y<=s*s
        elif c==1:mask=(y>=-s)&(y<=s)&(np.abs(x)<=(y+s)*.56)
        else:mask=(np.abs(x)<=s)&(np.abs(y)<=s)
        im=np.clip(mask.astype(float)*r.uniform(.65,1.0)+r.normal(.10,.07,(24,24)),0,1)
        images.append(im)
    return np.asarray(images),labels
def benchmark(seed=42):
    train,y=fixture(seed,900);test,t=fixture(seed+1,300);rng=np.random.default_rng(seed+2)
    model=MLPClassifier(hidden_layer_sizes=(24,),max_iter=250,solver="lbfgs",random_state=seed)
    model.fit(train.reshape(len(train),-1),y)
    obscured=test.copy();obscured[:,8:15,8:16]=.1
    conditions=[("Clean synthetic",test),("Low illumination",test*.48),("Gaussian noise",np.clip(test+rng.normal(0,.22,test.shape),0,1)),("Center occlusion",obscured)]
    result=[]
    for name,images in conditions:
        p=model.predict(images.reshape(len(images),-1))
        result.append({"condition":name,"n":len(t),"accuracy":float(accuracy_score(t,p)),"confusion":confusion_matrix(t,p,labels=[0,1,2]).tolist()})
    return {"mode":"synthetic road-symbol benchmark","seed":seed,"train":len(y),"test":len(t),"labels":LABELS,"conditions":result,"limitation":"Abstract shapes only. No actual roadway, vehicle, sign interpretation, driving decisions or safety claim."}
