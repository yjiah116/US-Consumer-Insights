"""Download official extension source files into ignored data/raw/extension/.

Existing files are never overwritten. CSV tables may include respondent-level
information only in official Stata ZIPs, which must remain outside Git.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/raw/extension'
SOURCES={
 'shed_2022_stata.zip':'https://www.federalreserve.gov/consumerscommunities/files/SHED_public_use_data_2022_%28Stata%29.zip',
 'shed_2023_stata.zip':'https://www.federalreserve.gov/consumerscommunities/files/SHED_public_use_data_2023_%28STATA%29.zip',
 'shed_2024_stata.zip':'https://www.federalreserve.gov/consumerscommunities/files/SHED_public_use_data_2024_%28STATA%29.zip',
 **{f'shed_{y}_codebook.pdf':f'https://www.federalreserve.gov/consumerscommunities/files/SHED_{y}codebook.pdf' for y in (2022,2023,2024)},
 'bea_sarpp.zip':'https://apps.bea.gov/regional/zip/SARPP.zip',
 'bea_marpp.zip':'https://apps.bea.gov/regional/zip/MARPP.zip',
 'bls_cpi_us.json':'https://api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SA0?startyear=2022&endyear=2026',
 'bls_cpi_washington.json':'https://api.bls.gov/publicAPI/v2/timeseries/data/CUURS35ASA0?startyear=2022&endyear=2026',
}
def main():
 OUT.mkdir(parents=True,exist_ok=True); manifest=OUT/'download_manifest.json'
 records=json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else []
 for name,url in SOURCES.items():
  path=OUT/name
  if path.exists():
   print('Existing source preserved:',name)
   digest=hashlib.sha256(path.read_bytes()).hexdigest()
   old=next((r for r in records if r['file']==name),None)
   if old and old['sha256']!=digest: raise ValueError(f'Existing source checksum changed: {name}')
   if not old: records.append(dict(file=name,url=url,sha256=digest,bytes=path.stat().st_size,downloaded_utc=None,status='existing; original download date not asserted'))
   continue
  response=requests.get(url,timeout=180,headers={'User-Agent':'ConsumerInsightsResearch/1.0 contact: public research project'})
  response.raise_for_status()
  body=response.content
  if name.endswith('.zip') and not body.startswith(b'PK'): raise ValueError(f'Unexpected ZIP response: {name}')
  if name.endswith('.pdf') and not body.startswith(b'%PDF'): raise ValueError(f'Unexpected PDF response: {name}')
  if name.endswith('.json') and response.json().get('status')!='REQUEST_SUCCEEDED': raise ValueError(f'Unexpected BLS API response: {name}')
  path.write_bytes(body)
  records.append(dict(file=name,url=url,sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),downloaded_utc=datetime.now(timezone.utc).isoformat(),last_modified=response.headers.get('Last-Modified'),status='downloaded'))
  manifest.write_text(json.dumps(records,indent=2),encoding='utf-8')
  print('Downloaded:',name,len(body),flush=True)
 manifest.write_text(json.dumps(records,indent=2),encoding='utf-8')
if __name__=='__main__': main()
