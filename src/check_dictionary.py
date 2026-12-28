"""Compare selected-variable observed code ranges against codebook ranges."""
import json
import re
from pathlib import Path
import pandas as pd
from pandas.io.stata import StataMissingValue
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
dictionary = json.loads((ROOT / 'docs/data_dictionary.json').read_text(encoding='utf-8'))
pdf = PdfReader(ROOT / 'data/raw/SHED_2025codebook.pdf')
pages = {n: pdf.pages[n-1].extract_text(extraction_mode='layout') for n in {item['codebook_pdf_page'] for item in dictionary}}
df = pd.read_stata(ROOT / 'data/raw/public2025.dta', convert_categoricals=False, convert_missing=True, convert_dates=False)
results = []
for item in dictionary:
    name, page = item['variable'], item['codebook_pdf_page']
    text = pages[page]
    start = re.search(r'^' + re.escape(name) + r'\s{2,}', text, re.M)
    snippet = text[start.start():] if start else ''
    if start and page < len(pdf.pages):
        snippet += '\n' + pdf.pages[page].extract_text(extraction_mode='layout')
    range_match = re.search(r'Range:\s*\[([^,]+),([^\]]+)\]', snippet)
    observed = [x for x in df[name] if not isinstance(x, StataMissingValue)]
    if not range_match:
        status, detail = 'unresolved', 'Codebook range not located on entry page; inspect continuation.'
    else:
        try:
            low, high = map(float, range_match.groups())
            nums = pd.to_numeric(pd.Series(observed), errors='raise')
            status = 'passed' if nums.min() >= low and nums.max() <= high else 'unresolved'
            detail = f'Codebook observed range [{low}, {high}]; source observed [{nums.min()}, {nums.max()}].'
        except (ValueError, TypeError):
            status, detail = 'unresolved', 'Non-numeric value or codebook range; manual review required.'
    results.append({'variable': name, 'page': page, 'definition': 'located in codebook and exported', 'code_range': status, 'range_detail': detail,
                    'routing': 'BNPL5: conditional and auto-punch; 69 missing users retained' if name == 'BNPL5' else ('BNPL1=1; source checked' if name.startswith(('BNPL4_', 'BNPL6_')) else 'All respondents; confirm questionnaire base'),
                    'coding_labels': 'Stata value-label set exported; full codebook response-label comparison pending',
                    'auto_populated': 'BNPL5: questionnaire specifies auto-punch' if name == 'BNPL5' else 'Not established; review questionnaire',
                    'missing_semantics': 'Stata . preserved; reason requires routing and flags'})
(ROOT / 'docs/verification_checklist.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
lines = ['# Selected-variable verification checklist', '', 'Programmatic codebook text and source-data comparison; this is not a human verification. A range check does not establish all response labels, routing or missing-value meanings. Full response-label and questionnaire-base review is unresolved.', '', '| Variable | PDF page | Definition | Observed range | Routing / auto-population |', '| --- | --- | --- | --- | --- |']
for item in results:
    lines.append(f"| {item['variable']} | {item['page']} | Located | {item['code_range']}: {item['range_detail']} | {item['routing']}; {item['auto_populated']} |")
(ROOT / 'docs/verification_checklist.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
print('Variables:', len(results), 'range passed:', sum(x['code_range']=='passed' for x in results), 'range unresolved:', sum(x['code_range']!='passed' for x in results))
