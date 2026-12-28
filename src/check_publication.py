"""Validate the explicit proposed publication set without staging any files."""
from pathlib import Path
import re
import sys
import zipfile
import pandas as pd
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from dashboard.data import load_outputs

FORBIDDEN_ROOTS=('data/raw/','data/processed/','data/interim/','reports/interview_preparation.md','.agents/','.codex/','.impeccable/','.venv/','.audit-venv/','.audit-run/','.audit-dashboard/','.lock-verification/','.lock-run/','.lock-dashboard/','.extension-repro/','.dashboard-browser-profile/','.dashboard-tools/')
FORBIDDEN_COLUMNS={'shedid','bk58','stata_missing','row'}
SECRET_PATTERN=re.compile(r'ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
LOCAL_USER_PATH=re.compile(r'C:\\Users\\[^\\\s]+',re.I)

def verify():
    items=[x.strip() for x in (ROOT/'publication_manifest.txt').read_text(encoding='utf-8').splitlines() if x.strip() and not x.startswith('#')]
    if len(items)!=len(set(items)): raise ValueError('Duplicate manifest entries')
    for name in items:
        path=(ROOT/name).resolve()
        if not path.is_relative_to(ROOT.resolve()) or name.startswith(FORBIDDEN_ROOTS): raise ValueError(f'Forbidden publication path: {name}')
        if not path.is_file(): raise FileNotFoundError(f'Manifest file missing: {name}')
        if path.suffix.lower()=='.csv':
            frame=pd.read_csv(path)
            if FORBIDDEN_COLUMNS.intersection(str(c).casefold() for c in frame.columns): raise ValueError(f'Respondent-linked or unapproved field in {name}')
            if frame.astype(str).apply(lambda c:c.str.contains('BK58',case=False,regex=False)).any().any():
                raise ValueError(f'Unapproved variable appears in aggregate {name}')
        if path.suffix.lower() in {'.py','.md','.txt','.toml','.sql','.json'}:
            text=path.read_text(encoding='utf-8')
            # This scanner has to describe the patterns it checks. Do not scan its own source.
            if path.name!='check_publication.py' and (SECRET_PATTERN.search(text) or LOCAL_USER_PATH.search(text)):
                raise ValueError(f'Potential secret or user-specific path in {name}; inspect privately')
        if path.suffix.lower()=='.pdf':
            document=PdfReader(path)
            text='\n'.join(page.extract_text() or '' for page in document.pages)
            if SECRET_PATTERN.search(text) or LOCAL_USER_PATH.search(text):
                raise ValueError(f'Potential secret or user-specific path in {name}; inspect privately')
        if path.suffix.lower()=='.pptx':
            with zipfile.ZipFile(path) as presentation:
                for member in presentation.namelist():
                    if member.endswith(('.xml','.rels')):
                        text=presentation.read(member).decode('utf-8',errors='replace')
                        if SECRET_PATTERN.search(text) or LOCAL_USER_PATH.search(text):
                            raise ValueError(f'Potential secret or user-specific path in {name}; inspect privately')
    data=load_outputs()
    metrics=data['metrics']
    reasons=metrics[(metrics.variable=='BNPL5')&(metrics.segment_type=='Overall')]
    hidden=reasons[reasons.suppressed.astype(bool)]
    protected=['yes_n','weight_numerator','weighted_percent','unweighted_percent','national_weighted_percent','difference_from_national_pp']
    if len(hidden)<2 or hidden[protected].notna().any().any():
        raise ValueError('BNPL single-choice reporting requires primary and complementary masking')
    distribution=pd.read_csv(ROOT/'reports/research_extension/income_group_distributions.csv')
    hidden=distribution[distribution.suppressed]
    if hidden[['category_n','weighted_percent']].notna().any().any():
        raise ValueError('Suppressed income diagnostics contain protected values')
    if any(int(group.suppressed.sum())==1 for _,group in distribution.groupby(['income_group','variable'])):
        raise ValueError('Income diagnostics require complementary masking')
    return items

if __name__=='__main__':
    files=verify()
    print(f'PASS: {len(files)} explicit proposed files; aggregate schemas and suppression checks passed. No files staged.')
