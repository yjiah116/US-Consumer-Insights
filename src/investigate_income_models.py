"""Compare pre-specified income model blocks and protected descriptive diagnostics."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from model_purchase_delay import load, fit, adjusted, FORMULAS, INCOME, AGE

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/research_extension'
BASE=FORMULAS['M2 economic and household']
FORMULAS_DIAG={
 'M2 economic and household':BASE,
 'M2 plus emergency funds':BASE+' + C(EF1, Treatment(reference=0))',
 'M2 plus financial well-being':BASE+' + C(B2, Treatment(reference=1))',
 'M3 financial circumstances':FORMULAS['M3 financial circumstances'],
}
VALUES={'EF1':{0:'No three-month emergency funds',1:'Has three-month emergency funds'},
        'B2':{1:'Finding it difficult to get by',2:'Just getting by',3:'Doing okay',4:'Living comfortably'},
        'ppagecat':AGE,'ppeducat':{1:'Less than high school',2:'High school/GED',3:'Some college/associate',4:'Bachelor or higher'},
        'ppemploy':{1:'Working full time',2:'Working part time',3:'Not working'},
        'L0_b':{0:'No child under 18 in household',1:'Child under 18 in household'}}

def main():
    d=load().dropna().copy(); OUT.mkdir(parents=True,exist_ok=True)
    if len(d)!=12934: raise ValueError('Unexpected model analysis population')
    rows=[]
    saved=pd.read_csv(ROOT/'reports/advanced_analysis/adjusted_probabilities.csv')
    for name,formula in FORMULAS_DIAG.items():
        model=fit(d,formula)
        if not model.converged: raise ValueError(f'Model failed: {name}')
        vals=adjusted(model,d,'ppinc7',{1:INCOME[1],7:INCOME[7]})
        low,high=vals[0]['adjusted_percent'],vals[1]['adjusted_percent']
        if name in ('M2 economic and household','M3 financial circumstances'):
            for code,estimate in ((1,low),(7,high)):
                original=saved[(saved.model==name)&(saved.variable=='ppinc7')&(saved.code==code)]
                if len(original)!=1 or abs(original.iloc[0].adjusted_percent-estimate)>1e-6: raise ValueError('Model reproduction mismatch')
        rows.append(dict(model=name,n=len(d),low_income_percent=low,high_income_percent=high,
                         high_minus_low_pp=high-low,standardization='Full 2025 weighted sample',converged=True))
        print(name,round(low,3),round(high,3),round(high-low,3),flush=True)
    models=pd.DataFrame(rows); models.to_csv(OUT/'income_model_blocks.csv',index=False)

    dist=[]
    for code in (1,7):
        g=d[d.ppinc7.eq(code)]
        for var,categories in VALUES.items():
            cells=[]
            for v,label in categories.items():
                sub=g[g[var].eq(v)]; cells.append(dict(income_group=INCOME[code],group_n=len(g),variable=var,
                    category=label,category_n=len(sub),weighted_percent=100*sub.weight.sum()/g.weight.sum(),suppressed=False))
            # Primary plus complementary suppression within each exhaustive distribution.
            hidden=[i for i,x in enumerate(cells) if x['category_n']<30]
            if len(hidden)==1:
                eligible=[i for i in range(len(cells)) if i not in hidden]
                hidden.append(min(eligible,key=lambda i:cells[i]['category_n']))
            for i in hidden:
                cells[i]['category_n']=None; cells[i]['weighted_percent']=None; cells[i]['suppressed']=True
            dist.extend(cells)
    pd.DataFrame(dist).to_csv(OUT/'income_group_distributions.csv',index=False)

    covariates=['ppagecat','ppeducat','ppemploy','L0_b','EF1','B2']
    low=d[d.ppinc7.eq(1)]; high=d[d.ppinc7.eq(7)]
    low_profiles=set(map(tuple,low[covariates].to_numpy())); high_profiles=set(map(tuple,high[covariates].to_numpy()))
    support=[]
    for label,group,other in [(INCOME[1],low,high_profiles),(INCOME[7],high,low_profiles)]:
        matched=np.array([tuple(x) in other for x in group[covariates].to_numpy()])
        count=int(matched.sum()); suppressed=count<30 or len(group)-count<30
        support.append(dict(income_group=label,n=len(group),matched_profile_n=None if suppressed else count,
                            matched_profile_weighted_percent=None if suppressed else 100*group.loc[matched,'weight'].sum()/group.weight.sum(),suppressed=suppressed))
    pd.DataFrame(support).to_csv(OUT/'income_profile_overlap.csv',index=False)
    print('SUPPORT',support,flush=True)

    sensitivity=pd.read_csv(ROOT/'reports/advanced_analysis/sensitivity.csv')
    sens=[]
    for scenario in ['Main weighted','Unweighted','Exclude imputed outcome','Exclude flagged survey inputs','Exclude top 1% Cook distance']:
        q=sensitivity[(sensitivity.scenario==scenario)&(sensitivity.variable=='ppinc7')].set_index('code')
        low_val=float(q.loc[1,'adjusted_percent']); high_val=float(q.loc[7,'adjusted_percent'])
        sens.append(dict(scenario=scenario,low_income_percent=low_val,high_income_percent=high_val,
                         high_minus_low_pp=high_val-low_val))
    pd.DataFrame(sens).to_csv(OUT/'income_contrast_sensitivity.csv',index=False)
    print('SENSITIVITY',sens,flush=True)
if __name__=='__main__': main()
