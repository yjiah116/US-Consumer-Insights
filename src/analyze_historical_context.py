"""Validate annual SHED items and produce aggregate economic context only."""
from pathlib import Path
from io import BytesIO
import hashlib
import json
import zipfile
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/extension'
OUT=ROOT/'reports/research_extension'
METRICS={'INF3_a':'Switched to cheaper products','INF3_b':'Used less or stopped using',
         'INF3_e':'Delayed a major purchase','BNPL1':'Used BNPL in past year'}
EXPECTED_N={2022:11667,2023:11400,2024:12295,2025:12934}
CODEBOOK_YES={2022:[7390,7745,5645,1279],2023:[7208,7022,5424,1455],
              2024:[7720,7487,5566,1670],2025:[8054,7720,5778,2004]}
BENCHMARK={(2022,'INF3_a'):64,(2022,'INF3_b'):66,(2022,'INF3_e'):49,(2022,'BNPL1'):12,
           (2023,'INF3_a'):62,(2023,'INF3_b'):61,(2023,'INF3_e'):48,(2023,'BNPL1'):14,
           (2024,'INF3_a'):63,(2024,'INF3_b'):61,(2024,'INF3_e'):46,
           (2024,'BNPL1'):15,(2025,'INF3_a'):62,(2025,'INF3_b'):60,(2025,'INF3_e'):46,(2025,'BNPL1'):16}

def verify_sources():
    manifest=json.loads((RAW/'download_manifest.json').read_text(encoding='utf-8'))
    byname={x['file']:x for x in manifest}
    pinned_path=OUT/'source_manifest.csv'
    if not pinned_path.exists(): raise FileNotFoundError('The published extension source manifest is required to verify data versions.')
    pinned=pd.read_csv(pinned_path).set_index('file').sha256.to_dict()
    if len(byname)!=len(manifest) or set(byname)!=set(pinned): raise ValueError('Source manifest entries do not match the published set')
    for item in manifest:
        p=RAW/item['file']
        if hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']: raise ValueError(f'Source checksum changed: {p.name}')
        if item['sha256']!=pinned[item['file']]: raise ValueError(f'Source differs from published version: {p.name}')
    original=ROOT/'data/raw/public2025.dta'
    if hashlib.sha256(original.read_bytes()).hexdigest()!='4640b8d649a3af3660ff8b8fa73329c1eb56ae651ad5377ae0970094085e5a72': raise ValueError('2025 source checksum changed')
    return manifest,byname

def load_year(year):
    columns=['shedid','weight']+list(METRICS)+[v+'_iflag' for v in METRICS]
    if year==2025:
        return pd.read_stata(ROOT/'data/raw/public2025.dta',columns=columns,convert_categoricals=False)
    with zipfile.ZipFile(RAW/f'shed_{year}_stata.zip') as archive:
        payload=archive.read(f'public{year}.dta')
    return pd.read_stata(BytesIO(payload),columns=columns,convert_categoricals=False)

def shed_summary():
    rows=[]
    for year in EXPECTED_N:
        d=load_year(year)
        if len(d)!=EXPECTED_N[year] or d.shedid.isna().any() or not d.shedid.is_unique:
            raise ValueError(f'Identifier or respondent-count check failed for {year}')
        if d.weight.isna().any() or not np.isfinite(d.weight).all() or not d.weight.gt(0).all():
            raise ValueError(f'Invalid weight for {year}')
        for i,(var,label) in enumerate(METRICS.items()):
            if d[var].isna().any() or not set(d[var].unique()).issubset({0,1}):
                raise ValueError(f'Unexpected response or missing value: {year} {var}')
            flag=var+'_iflag'
            if d[flag].isna().any() or not set(d[flag].unique()).issubset({0,1}):
                raise ValueError(f'Unexpected imputation flag: {year} {var}')
            yes=int(d[var].eq(1).sum())
            if yes!=CODEBOOK_YES[year][i]: raise ValueError(f'Codebook count mismatch: {year} {var}: {yes}')
            numerator=float(d.loc[d[var].eq(1),'weight'].sum()); denominator=float(d.weight.sum())
            rate=100*numerator/denominator; benchmark=BENCHMARK.get((year,var))
            if benchmark is not None and round(rate)!=benchmark: raise ValueError(f'Published benchmark mismatch: {year} {var}: {rate}')
            nonimputed=d[d[flag].eq(0)]
            sensitivity=100*nonimputed.loc[nonimputed[var].eq(1),'weight'].sum()/nonimputed.weight.sum()
            rows.append(dict(year=year,variable=var,metric=label,eligible_n=len(d),valid_n=len(d),missing_n=0,
                             yes_n=yes,weight_numerator=numerator,weight_denominator=denominator,
                             effective_n_weight_only=float(denominator**2/(d.weight**2).sum()),
                             weighted_percent=rate,unweighted_percent=100*yes/len(d),
                             imputed_n=int(d[flag].sum()),nonimputed_valid_n=len(nonimputed),nonimputed_weighted_percent=sensitivity,
                             official_rounded_percent=benchmark))
    return pd.DataFrame(rows)

def cpi_summary():
    rows=[]
    for filename,geography,series in [('bls_cpi_us.json','U.S. city average','CUUR0000SA0'),('bls_cpi_washington.json','Washington-Arlington-Alexandria metro','CUURS35ASA0')]:
        payload=json.loads((RAW/filename).read_text()); block=payload['Results']['series'][0]
        if payload['status']!='REQUEST_SUCCEEDED' or block['seriesID']!=series: raise ValueError('Unexpected CPI series')
        for x in block['data']:
            if x['period'] in ('M13','S01','S02'): continue
            index=pd.to_numeric(x['value'],errors='coerce')
            if pd.isna(index) and x['value']!='-': raise ValueError(f'Unexpected CPI missing code: {x["value"]}')
            rows.append(dict(geography=geography,series_id=series,year=int(x['year']),month=int(x['period'][1:]),
                             cpi_index=index,source_value=x['value'],seasonal_adjustment='Not seasonally adjusted',base='1982–84=100'))
    df=pd.DataFrame(rows).sort_values(['series_id','year','month']).reset_index(drop=True)
    if df.duplicated(['series_id','year','month']).any(): raise ValueError('Duplicate CPI period')
    return df

def rpp_summary():
    rows=[]
    for archive_name,member,geos,unit in [('bea_sarpp.zip','SARPP_STATE_2008_2025.csv',['Arkansas','Virginia'],'State'),
                              ('bea_marpp.zip','MARPP_MSA_2008_2025.csv',['Washington-Arlington-Alexandria, DC-VA-MD-WV (Metropolitan Statistical Area)'],'Metro')]:
        with zipfile.ZipFile(RAW/archive_name) as z, z.open(member) as f:
            d=pd.read_csv(f,encoding='latin1',dtype=str)
        for name in geos:
            row=d[(d.GeoName==name)&(d.Description.str.strip()=='RPPs: All items')]
            if len(row)!=1: raise ValueError(f'Ambiguous RPP: {name}')
            row=row.iloc[0]
            for year in range(2022,2026):
                rows.append(dict(geography=name,geography_type=unit,geo_fips=row.GeoFIPS.strip(' "'),year=year,
                                 rpp_all_items=float(row[str(year)]),base='U.S. all items=100',table=row.TableName))
    r=pd.DataFrame(rows)
    ar=r[(r.geography=='Arkansas')&(r.year==2025)].iloc[0].rpp_all_items
    va=r[(r.geography=='Virginia')&(r.year==2025)].iloc[0].rpp_all_items
    if round(ar,1)!=86.1 or round(va,1)!=99.3: raise ValueError('RPP mismatch vs BEA 2025 release')
    return r

def main():
    manifest,_=verify_sources(); OUT.mkdir(parents=True,exist_ok=True)
    shed=shed_summary(); cpi=cpi_summary(); rpp=rpp_summary()
    existing=pd.read_csv(ROOT/'reports/consumer_insights/metrics.csv')
    for var in METRICS:
        baseline=existing[(existing.variable==var)&(existing.segment_type=='Overall')]
        current=shed[(shed.year==2025)&(shed.variable==var)].iloc[0]
        if len(baseline)!=1 or abs(baseline.iloc[0].weighted_percent-current.weighted_percent)>1e-8: raise ValueError(f'2025 baseline mismatch {var}')
    shed.to_csv(OUT/'shed_trends.csv',index=False)
    cpi.to_csv(OUT/'cpi_context.csv',index=False)
    rpp.to_csv(OUT/'rpp_context.csv',index=False)
    pd.DataFrame(manifest).to_csv(OUT/'source_manifest.csv',index=False)
    print('SHED RESULTS'); print(shed[['year','variable','yes_n','valid_n','weighted_percent','official_rounded_percent']].to_string(index=False))
    print('RPP 2025'); print(rpp[rpp.year.eq(2025)].to_string(index=False))
    for series in cpi.series_id.unique():
        group=cpi[cpi.series_id.eq(series)]
        first=group[(group.year==2022)&(group.month==1)].iloc[0]
        last=group[(group.year==2026)&(group.month==11)].iloc[0]
        print(series,'2022-01',first.cpi_index,'2026-11',last.cpi_index,'change %',100*(last.cpi_index/first.cpi_index-1))
if __name__=='__main__': main()
