"""Aggregate-only research demo. No individual risk scoring API or exported model."""
import argparse, json, hashlib, sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, brier_score_loss
ROOT=Path(__file__).resolve().parent
SEED=42
MIN_CELL=25

def synthetic(n=7214,seed=SEED):
    rng=np.random.default_rng(seed)
    g=rng.choice(['Group A','Group B','Group C'],n,p=[.45,.42,.13]); b=(g=='Group B').astype(float); c=(g=='Group C').astype(float)
    signal=rng.normal(size=n); extra=rng.normal(size=n)
    p=1/(1+np.exp(-(.95*signal+.45*extra-.15)))
    y=rng.binomial(1,p)
    # Simulated biased measurement, correlated with group and label; not actual criminal justice data.
    proxy=signal+1.7*b-.7*c+rng.normal(0,.7,n)
    recorded=rng.binomial(1,1/(1+np.exp(-(-.5+1.5*y+1.4*b-.6*c))))
    return pd.DataFrame({'group':g,'signal':signal,'extra':extra,'proxy':proxy,'recorded':recorded,'outcome':y})

def ratio(a,b): return float(a/b) if b else None

def wilson(k,n):
    if not n:return None
    z=1.95996398454;p=k/n; d=1+z*z/n; center=(p+z*z/(2*n))/d; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [float(max(0,center-half)),float(min(1,center+half))]

def counts(y,p):
    y=np.asarray(y);p=np.asarray(p);return {k:int(np.sum(v)) for k,v in {'tp':(y==1)&(p==1),'tn':(y==0)&(p==0),'fp':(y==0)&(p==1),'fn':(y==1)&(p==0)}.items()}

def rates(y,p):
    d=counts(y,p);tp,tn,fp,fn=[d[k] for k in ('tp','tn','fp','fn')];n=tp+tn+fp+fn
    return dict(**d,n=n,accuracy=ratio(tp+tn,n),fpr=ratio(fp,fp+tn),fnr=ratio(fn,fn+tp),selection=ratio(tp+fp,n),precision=ratio(tp,tp+fp),prevalence=ratio(tp+fn,n),fpr_ci=wilson(fp,fp+tn),fnr_ci=wilson(fn,fn+tp))

def summary(y,p,g,prob=None):
    y,p,g=map(np.asarray,(y,p,g));overall=rates(y,p); groups=[]; suppressed=0
    for label in sorted(set(g)):
        mask=g==label; yy=y[mask]; pp=p[mask]
        if min(int(sum(yy==0)),int(sum(yy==1)))<MIN_CELL:
            suppressed+=1;continue
        groups.append(dict(group=str(label),**rates(yy,pp)))
    def gap(key):
        v=[x[key] for x in groups if x[key] is not None]; return max(v)-min(v) if len(v)>=2 else None
    fpr,fnr=gap('fpr'),gap('fnr')
    return dict(overall=overall,groups=groups,suppressed=suppressed,fpr_gap=fpr,fnr_gap=fnr,eo_gap=max(fpr,fnr) if fpr is not None and fnr is not None else None,selection_gap=gap('selection'),auc=float(roc_auc_score(y,prob)) if prob is not None and len(set(y))==2 else None,brier=float(brier_score_loss(y,prob)) if prob is not None else None)

def experiment(seed=SEED):
    d=synthetic(seed=seed); train,remain=train_test_split(d,test_size=.4,random_state=seed,stratify=d['group']+'_'+d.outcome.astype(str)); val,test=train_test_split(remain,test_size=.5,random_state=seed,stratify=remain['group']+'_'+remain.outcome.astype(str))
    models=[]; curves=[]
    specs=[('Baseline logistic regression',['signal','extra','proxy','recorded'],LogisticRegression(max_iter=1000)),('Baseline random forest',['signal','extra','proxy','recorded'],RandomForestClassifier(n_estimators=100,min_samples_leaf=12,random_state=seed,n_jobs=1)),('Proxy-reduced logistic regression',['signal','extra'],LogisticRegression(max_iter=1000))]
    for name,features,model in specs:
        model.fit(train[features],train.outcome); pv=model.predict_proba(val[features])[:,1]; pt=model.predict_proba(test[features])[:,1]
        # Common threshold only; protected group membership used only for aggregate audit, not inference.
        thresholds=np.round(np.arange(.30,.701,.025),3)
        v=[(float(t),summary(val.outcome,pv>=t,val.group)) for t in thresholds]
        baseline=summary(val.outcome,pv>=.5,val.group)['overall']['accuracy']
        eligible=[(t,m) for t,m in v if m['eo_gap'] is not None and m['overall']['accuracy']>=baseline-.03 and .15<=m['overall']['selection']<=.85]
        t=min(eligible,key=lambda x:(x[1]['eo_gap'],-x[1]['overall']['accuracy'],abs(x[0]-.5)))[0] if eligible and name.startswith('Proxy') else .5
        models.append(dict(name=name,threshold=t,features=features,**summary(test.outcome,pt>=t,test.group,pt)))
        curves.append(dict(name=name,points=[dict(threshold=float(tt),**summary(test.outcome,pt>=tt,test.group,pt)) for tt in thresholds]))
    return {'mode':'synthetic','seed':seed,'n':len(d),'split':{'train':len(train),'validation':len(val),'test':len(test)},'models':models,'curves':curves,'historical':{'n':7214,'logistic_accuracy':[.65,.70],'forest_accuracy':.702,'white_fpr':.153,'black_fpr':.333,'white_fnr':.661,'black_fnr':.350},'notes':'Simulated records and artificial groups; not real defendants. Validation chooses one common threshold with a 3 percentage point within-model accuracy tolerance. Test curves are exploratory, not for threshold selection.'}

def audit_historical(path):
    required=['race','sex','age_cat','two_year_recid','decile_score','days_b_screening_arrest','is_recid','c_charge_degree','score_text']
    # Read only allowlisted columns, never names, dates of birth, or case IDs.
    path=Path(path)
    if not path.is_file() or path.stat().st_size>64*1024*1024: raise ValueError('CSV missing or exceeds 64 MiB')
    d=pd.read_csv(path,usecols=required); raw_n=len(d)
    if raw_n>250000: raise ValueError('CSV exceeds row limit')
    allowed={'race':{'African-American','Asian','Caucasian','Hispanic','Native American','Other'},'sex':{'Female','Male'},'age_cat':{'Less than 25','25 - 45','Greater than 45'}}
    for key,values in allowed.items():
        if not d[key].dropna().isin(values).all(): raise ValueError('Unexpected group category')
    for key in ['two_year_recid','decile_score','days_b_screening_arrest','is_recid']:
        d[key]=pd.to_numeric(d[key],errors='coerce')
    d=d[d.days_b_screening_arrest.between(-30,30)&(d.is_recid!=-1)&(d.c_charge_degree!='O')&(d.score_text.notna())&(d.score_text!='N/A')].copy()
    d=d[d.two_year_recid.isin([0,1])&d.decile_score.between(1,10)&d.race.notna()&d.sex.notna()&d.age_cat.notna()]; y=d.two_year_recid.to_numpy(); p=d.decile_score.to_numpy()>=5
    if not len(d): raise ValueError('No usable records after filtering')
    return {'mode':'historical','n':len(d),'raw_n':raw_n,'source_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),'models':[dict(name='Historical COMPAS score (>=5)',threshold=5,**summary(y,p,d.race))], 'dimensions':{k:summary(y,p,d[k]) for k in ['race','sex','age_cat']},'notes':'Retrospective aggregate audit of existing scores only; no model training, individual predictions, or data export. Recorded recidivism is an imperfect proxy for actual behavior.'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--historical-csv',type=Path);ap.add_argument('--seed',type=int,default=SEED);ap.add_argument('--output',type=Path,default=ROOT/'web'/'index.html');a=ap.parse_args()
    if a.historical_csv and a.output.resolve().is_relative_to(ROOT.resolve()):
        ap.error('Historical audit requires an explicit private output path outside the repository.')
    result=experiment(a.seed) if not a.historical_csv else audit_historical(a.historical_csv)
    template=(ROOT/'web'/'dashboard.html').read_text(encoding='utf-8');a.output.write_text(template.replace('__AUDIT_DATA__',json.dumps(result,allow_nan=False).replace('<','\\u003c')),encoding='utf-8'); print('Wrote',a.output)
if __name__=='__main__':main()
