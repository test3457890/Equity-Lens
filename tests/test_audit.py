import audit
import pandas as pd

def test_counts_and_rates():
    m=audit.rates([0,0,1,1],[0,1,1,0]);assert (m['tp'],m['tn'],m['fp'],m['fn'])==(1,1,1,1);assert m['fpr']==m['fnr']==.5
    assert audit.rates([1,1],[1,0])['fpr'] is None

def test_suppression():
    m=audit.summary([0]*40+[1]*40+[0,1],[0]*82,['A']*80+['B']*2);assert m['suppressed']==1 and m['eo_gap'] is None

def test_synthetic_reproducibility_and_no_person_data():
    a=audit.experiment();b=audit.experiment();assert a==b
    assert sum(a['split'].values())==7214
    for m in a['models']:
        assert sum(m['overall'][k] for k in ['tp','tn','fp','fn'])==a['split']['test']
        assert m['eo_gap']==max(m['fpr_gap'],m['fnr_gap'])
        assert 0<=m['overall']['accuracy']<=1
    assert a['models'][2]['eo_gap']<a['models'][0]['eo_gap']

def test_historical_aggregate(tmp_path):
    n=120; p=tmp_path/'test.csv';pd.DataFrame({'race':['A']*60+['B']*60,'sex':['X']*120,'age_cat':['X']*120,'two_year_recid':[0,1]*60,'decile_score':[3,6,6,3]*30,'days_b_screening_arrest':[0]*120,'is_recid':[0,1]*60,'c_charge_degree':['F']*120,'score_text':['Low']*120,'name':['PRIVATE PERSON']*120}).to_csv(p,index=False)
    r=audit.audit_historical(p);assert r['n']==n and len(r['models'][0]['groups'])==2;assert 'PRIVATE PERSON' not in str(r)
    assert r['models'][0]['overall']['accuracy']==.5

def test_wilson():
    assert audit.wilson(0,0) is None
    lo,hi=audit.wilson(50,100); assert lo<.5<hi
