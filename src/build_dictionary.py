"""Build a traceable inventory of the selected Stata variables and codebook text."""
import json
import re
from pathlib import Path
import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
groups = {
    'identity and weights': ['shedid', 'weight', 'weight_pop'],
    'price response': ['INF4'] + [f'INF3_{c}' for c in 'abcdef'],
    'spending context': ['I20', 'I21_a', 'I21_b', 'B2'],
    'demographics': ['ppagecat', 'ppinc7', 'ppemploy', 'ppeducat', 'ppreg4'],
    'BNPL adoption': ['BNPL1'],
    'BNPL motivations': [f'BNPL4_{c}' for c in 'abcdefg'] + ['BNPL5'],
    'BNPL purchase categories': [f'BNPL6_{c}' for c in 'abcdefg'],
}
with pd.io.stata.StataReader(str(ROOT / 'data/raw/public2025.dta'), convert_categoricals=False, convert_missing=True) as r:
    df = r.read()
    labels = r.variable_labels()
    value_labels = r.value_labels()
    mappings = dict(zip(r._varlist, r._lbllist))
pages = [p.extract_text(extraction_mode='layout') for p in PdfReader(ROOT / 'data/raw/SHED_2025codebook.pdf').pages]
items = []
for group, names in groups.items():
    for name in names:
        matches = [(i + 1, re.search(r'^' + re.escape(name) + r'\s{2,}(.+)', page, re.M)) for i, page in enumerate(pages)]
        matches = [(i, m) for i, m in matches if m]
        if not matches:
            raise ValueError(f'Codebook entry not located: {name}')
        page, match = matches[0]
        text = pages[page - 1][match.start():].split('-----', 1)[0]
        description = ' '.join(text.split())[len(name):].strip()
        label_set = mappings.get(name, '')
        codes = {str(k): v for k, v in value_labels.get(label_set, {}).items()}
        eligible = 'Past-year BNPL users (BNPL1=1)' if name.startswith(('BNPL4_', 'BNPL6_')) else ('BNPL users with a valid BNPL5 value; questionnaire includes conditional display and auto-punching' if name == 'BNPL5' else 'All qualified 2025 respondents')
        items.append({'variable': name, 'research_name': name.lower(), 'research_area': group,
                      'codebook_description': description, 'codebook_pdf_page': page,
                      'stata_label': labels.get(name, ''), 'dtype_on_read': str(df[name].dtype),
                      'value_labels': codes, 'eligible_population': eligible,
                      'missing_convention': 'Stata .; determine routing or item missingness from questionnaire; do not recode to zero',
                      'weight': 'weight for cross-sectional estimates; weight_pop for population totals',
                      'transformation': 'Preserve source codes; derive analysis indicators with explicit denominators',
                      'methodological_note': 'Codebook wording and Stata labels require final manual review before analysis.'})
out = ROOT / 'docs/data_dictionary.json'
out.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding='utf-8')
lines = ['# Selected variable dictionary', '', 'Generated from the official codebook and Stata metadata. PDF page numbers are 1-based. Review questionnaire routing and text against the cited page before analysis; `.` does not identify a missingness reason.', '']
for item in items:
    lines.extend([f"## {item['variable']} — {item['research_area']}", '',
                  f"Codebook (PDF p. {item['codebook_pdf_page']}): {item['codebook_description']}", '',
                  f"Stata labels: {json.dumps(item['value_labels'], ensure_ascii=False)}. Type: {item['dtype_on_read']}.", '',
                  f"Eligibility: {item['eligible_population']}. {item['missing_convention']}.", ''])
(ROOT / 'docs/data_dictionary.md').write_text('\n'.join(lines), encoding='utf-8')
print(f'Wrote {len(items)} selected variables')
