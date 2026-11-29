import learning

def test_learning_labs():
    a=learning.learning_labs(); assert a==learning.learning_labs(); assert len(a)==6
    assert float(dict(a[1][2])['R²'])>.8
    assert {x[0] for x in a}=={'Python foundations','Linear regression','Logistic regression','Text sentiment','Neural pattern recognition','Neural robustness'}

def test_stability():
    r=learning.stability((42,43));assert len(r)==2 and all(len(s['models'])==3 for s in r)
    assert all(0<=m['accuracy']<=1 for s in r for m in s['models'])
