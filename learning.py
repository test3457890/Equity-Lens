"""Original educational implementations; no recovered course code or private records."""
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score, accuracy_score, brier_score_loss
import audit


def learning_labs(seed=42):
    rng=np.random.default_rng(seed)
    x=rng.uniform(-4,4,(500,1)); y=2.5*x[:,0]+1+rng.normal(0,1,500)
    xt,xv,yt,yv=train_test_split(x,y,test_size=.25,random_state=seed)
    reg=LinearRegression().fit(xt,yt); pred=reg.predict(xv)
    train=['great meal','excellent service','wonderful food','friendly service','fresh tasty meal','delicious food','pleasant staff','bad meal','terrible service','awful food','rude staff','stale meal','disappointing food','poor service']
    labels=[1]*7+[0]*7
    test=['great food','friendly staff','excellent meal','terrible food','rude service','poor meal']
    nlp=make_pipeline(CountVectorizer(),LogisticRegression()).fit(train,labels)
    imgs=rng.normal(0,.35,(500,8,8)); target=rng.integers(0,2,500)
    for i,c in enumerate(target):
        if c: imgs[i,:,3:5]+=1
        else: imgs[i,3:5,:]+=1
    it,iv,lt,lv=train_test_split(imgs.reshape(500,64),target,test_size=.25,random_state=seed,stratify=target)
    nn=MLPClassifier(hidden_layer_sizes=(16,),max_iter=400,random_state=seed,solver='lbfgs').fit(it,lt)
    # Independent binary classifier, not a model of people.
    z=rng.normal(size=(600,2)); prob=1/(1+np.exp(-(z[:,0]-z[:,1]))); label=rng.binomial(1,prob)
    a,b,c,d=train_test_split(z,label,test_size=.25,random_state=seed,stratify=label)
    logit=LogisticRegression().fit(a,c); scores=logit.predict_proba(b)[:,1]
    # Evaluate the unchanged image classifier on perturbed abstract arrays.
    noisy=iv+rng.normal(0,.75,iv.shape)
    return [
        ('Python foundations','Array operations on synthetic measurements',[('Rows',str(len(x))),('Missing',str(int(np.isnan(x).sum()))),('Mean',f'{x.mean():.3f}')]),
        ('Linear regression','500 simulated measurements; 125 held out', [('MAE',f'{mean_absolute_error(yv,pred):.3f}'),('R²',f'{r2_score(yv,pred):.3f}'),('Slope',f'{reg.coef_[0]:.3f}')]),
        ('Logistic regression','600 synthetic non-person records; 150 held out',[('Accuracy',f'{accuracy_score(d,scores>=.5):.1%}'),('Brier score',f'{brier_score_loss(d,scores):.3f}')]),
        ('Text sentiment','14 authored training sentences; 6 held out (toy exercise)', [('Accuracy',f'{accuracy_score([1,1,1,0,0,0],nlp.predict(test)):.1%}'),('Vocabulary',str(len(nlp[0].vocabulary_)))]),
        ('Neural pattern recognition','500 artificial 8×8 arrays; 125 held out; not driving AI',[('Accuracy',f'{accuracy_score(lv,nn.predict(iv)):.1%}'),('Input features','64')]),
        ('Neural robustness','Same held-out abstract patterns; additive Gaussian noise; no vehicle testing',[('Clean accuracy',f'{accuracy_score(lv,nn.predict(iv)):.1%}'),('Noisy accuracy',f'{accuracy_score(lv,nn.predict(noisy)):.1%}')])]


def stability(seeds=(42,43,44)):
    return [{'seed':s,'models':[{'name':m['name'],'accuracy':m['overall']['accuracy'],'gap':m['eo_gap']} for m in audit.experiment(s)['models']]} for s in seeds]
