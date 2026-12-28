"""Independent research reconciliation from raw Stata, not pipeline outputs."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'data/raw/public2025.dta'
EXPECTED='4640b8d649a3af3660ff8b8fa73329c1eb56ae651ad5377ae0970094085e5a72'
if hashlib.sha256(SOURCE.read_bytes()).hexdigest()!=EXPECTED:
    raise ValueError('Stata source checksum mismatch')
cols=['weight','INF3_a','INF3_b','INF3_c','INF3_e','I21_b','I20','BNPL1','BNPL4_b','BNPL4_d','BNPL4_e','BNPL5','ppagecat','ppinc7','ppeducat','ppemploy','L0_b','EF1','B2']
d=pd.read_stata(SOURCE,columns=cols,convert_categoricals=False,convert_dates=False)
if len(d)!=12934 or not d.weight.gt(0).all(): raise ValueError('Unexpected population or weight')
metrics=pd.read_csv(ROOT/'reports/consumer_insights/metrics.csv')
specs=[('Switch to cheaper','INF3_a',{1},{0,1},None,None,62),('Use less','INF3_b',{1},{0,1},None,None,60),('Reduce savings','INF3_c',{1},{0,1},None,None,41),('Delay major purchase','INF3_e',{1},{0,1},None,None,46),('Monthly spending increased','I21_b',{3},{1,2,3},None,None,None),('Monthly spending same','I21_b',{2},{1,2,3},None,None,None),('Monthly spending decreased','I21_b',{1},{1,2,3},None,None,None),('Spending exceeds income','I20',{3},{1,2,3},None,None,None),('BNPL adoption','BNPL1',{1},{0,1},None,None,16),('BNPL spread payments','BNPL4_b',{1},{0,1},'BNPL1',1,None),('BNPL convenience','BNPL4_d',{1},{0,1},'BNPL1',1,None),('BNPL only way to afford','BNPL4_e',{1},{0,1},'BNPL1',1,None),('BNPL most important spread','BNPL5',{2},set(range(1,8)),'BNPL1',1,None)]
rows=[]
for label,var,yes,valid,route,route_value,official in specs:
    pop=d if route is None else d[d[route].eq(route_value)]
    subset=pop[pop[var].isin(valid)]
    n=len(subset); n_yes=int(subset[var].isin(yes).sum()); w=subset.weight
    calc=float(100*w[subset[var].isin(yes)].sum()/w.sum())
    previous=metrics[(metrics.variable==var)&(metrics.segment_type=='Overall')]
    if len(previous)>1:
        look={'Monthly spending increased':'Monthly spending increased','Monthly spending same':'Monthly spending stayed the same','Monthly spending decreased':'Monthly spending decreased','BNPL most important spread':'Spread payments'}
        previous=previous[previous.metric.eq(look[label])]
    if len(previous)!=1: raise ValueError('Ambiguous metric '+label)
    old=float(previous.iloc[0].weighted_percent)
    rows.append({'metric':label,'variable':var,'population':'BNPL users' if route else 'All adults','eligible_n':len(pop),'valid_n':n,'missing_n':len(pop)-n,'unweighted_yes_n':n_yes,'unweighted_percent':100*n_yes/n,'weighted_numerator':float(w[subset[var].isin(yes)].sum()),'weighted_denominator':float(w.sum()),'independent_percent':calc,'existing_percent':old,'dashboard_source_percent':old,'difference_pp':calc-old,'published_whole_percent':official,'status':'PASS' if abs(calc-old)<1e-8 and (official is None or abs(calc-official)<.5) else 'INVESTIGATE'})
for col,code,label in [('ppagecat',3,'Age 35–44'),('ppagecat',7,'Age 75+'),('ppinc7',3,'Income $25,000–$49,999'),('ppinc7',7,'Income $150,000+')]:
    pop=d[d[col].eq(code)]; valid=pop[pop.INF3_e.isin([0,1])]; yes=valid.INF3_e.eq(1); w=valid.weight
    calc=float(100*w[yes].sum()/w.sum()); group='Age' if col=='ppagecat' else 'Household income'
    categories={('ppagecat',3):'35–44',('ppagecat',7):'75+',('ppinc7',3):'$25,000–$49,999',('ppinc7',7):'$150,000 or more'}
    prev=metrics[(metrics.variable=='INF3_e')&(metrics.segment_type==group)&(metrics.segment==categories[(col,code)])].iloc[0]
    rows.append({'metric':label,'variable':'INF3_e','population':group,'eligible_n':len(pop),'valid_n':len(valid),'missing_n':len(pop)-len(valid),'unweighted_yes_n':int(yes.sum()),'unweighted_percent':100*yes.mean(),'weighted_numerator':float(w[yes].sum()),'weighted_denominator':float(w.sum()),'independent_percent':calc,'existing_percent':prev.weighted_percent,'dashboard_source_percent':prev.weighted_percent,'difference_pp':calc-prev.weighted_percent,'published_whole_percent':None,'status':'PASS' if abs(calc-prev.weighted_percent)<1e-8 else 'INVESTIGATE'})
OUT=ROOT/'reports/portfolio_audit'; OUT.mkdir(parents=True,exist_ok=True)
pd.DataFrame(rows).to_csv(OUT/'metric_reconciliation.csv',index=False)

# Independent weighted maximum likelihood using SciPy and one-hot-coded matrices.
factor_levels={'ppagecat':range(1,8),'ppeducat':range(1,5),'ppinc7':range(1,8),'ppemploy':range(1,4),'L0_b':range(0,2),'EF1':range(0,2),'B2':range(1,5)}
def matrix(frame,factors):
    arrays=[np.ones((len(frame),1))]
    for col in factors:
        codes=frame[col].to_numpy()
        levels=list(factor_levels[col])
        arrays.append(np.column_stack([(codes==v).astype(float) for v in levels[1:]]))
    return np.concatenate(arrays,axis=1)

age=['ppagecat','ppeducat']; economic=age+['ppinc7','ppemploy','L0_b']; models={'M2 economic and household':economic,'M3 financial circumstances':economic+['EF1','B2']}
ref=pd.read_csv(ROOT/'reports/advanced_analysis/adjusted_probabilities.csv')
modelrows=[]
for name,factors in models.items():
    X=matrix(d,factors); y=d.INF3_e.to_numpy(); w=d.weight.to_numpy()
    def f(beta):
        z=X@beta
        return float(np.sum(w*(np.logaddexp(0,z)-y*z)))
    def grad(beta): return X.T@(w*(expit(X@beta)-y))
    result=minimize(f,np.zeros(X.shape[1]),jac=grad,method='BFGS',options={'gtol':1e-7,'maxiter':500})
    if np.max(np.abs(grad(result.x)))>1e-4: raise RuntimeError('Independent optimizer failed convergence tolerance: '+str(result.message))
    for var,code,cat in [('ppagecat',3,'35–44'),('ppagecat',7,'75+'),('ppinc7',1,'Under $10,000'),('ppinc7',7,'$150,000 or more')]:
        clone=d.copy();clone[var]=code
        calculated=float(np.average(expit(matrix(clone,factors)@result.x),weights=w)*100)
        existing=float(ref[(ref.model==name)&(ref.variable==var)&(ref.code==code)].adjusted_percent.iloc[0])
        modelrows.append({'model':name,'variable':var,'category':cat,'independent_percent':calculated,'existing_percent':existing,'difference_pp':calculated-existing,'gradient_max':float(np.max(np.abs(grad(result.x)))),'status':'PASS' if abs(calculated-existing)<1e-4 else 'INVESTIGATE'})
pd.DataFrame(modelrows).to_csv(OUT/'model_reconciliation.csv',index=False)
print('METRICS');print(pd.DataFrame(rows)[['metric','independent_percent','difference_pp','status']].to_string(index=False))
print('MODELS');print(pd.DataFrame(modelrows).to_string(index=False))
