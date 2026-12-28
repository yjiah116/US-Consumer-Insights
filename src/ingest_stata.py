"""Validate and ingest the official Stata file, retaining missing-value tags."""
import hashlib
import json
from pathlib import Path
import pandas as pd
from pandas.io.stata import StataMissingValue

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/raw/public2025.dta'
OUT = ROOT / 'data/processed'
EXPECTED = '4640b8d649a3af3660ff8b8fa73329c1eb56ae651ad5377ae0970094085e5a72'
REQUIRED = ['shedid', 'weight', 'weight_pop', 'INF4', 'INF3_e', 'BNPL1', 'BNPL5', 'ppagecat', 'ppinc7'] + [f'BNPL4_{x}' for x in 'abcdefg']
REQUIRED += ['B2', 'I20', 'I21_a', 'I21_b', 'ppemploy', 'ppeducat', 'ppreg4'] + [f'INF3_{x}' for x in 'abcdf'] + [f'BNPL6_{x}' for x in 'abcdefg']

def load_and_validate():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == EXPECTED, 'Unexpected source checksum'
    with pd.io.stata.StataReader(str(SOURCE), convert_categoricals=False, convert_missing=True, convert_dates=False) as reader:
        df = reader.read()
        labels, values = reader.variable_labels(), reader.value_labels()
        mappings = dict(zip(reader._varlist, reader._lbllist))
    assert df.shape == (12934, 817), f'Unexpected dimensions: {df.shape}'
    assert set(REQUIRED).issubset(df.columns), 'Required columns missing'
    assert df.shedid.notna().all() and df.shedid.astype(str).str.len().gt(0).all() and df.shedid.is_unique, 'Invalid identifiers'
    assert pd.to_numeric(df.weight, errors='coerce').gt(0).all(), 'Invalid weights'
    assert pd.to_numeric(df.weight_pop, errors='coerce').gt(0).all(), 'Invalid population weights'
    for name in REQUIRED:
        label_name = mappings.get(name)
        if label_name in values:
            observed = {v for v in df[name] if not isinstance(v, StataMissingValue)}
            assert observed <= set(values[label_name]), f'Values not in Stata label set for {name}: {observed - set(values[label_name])}'
    for name in ['INF3_e', 'BNPL1'] + [f'BNPL4_{x}' for x in 'abcdefg']:
        observed = {v for v in df[name] if not isinstance(v, StataMissingValue)}
        assert observed <= {0, 1}, f'Unexpected values in {name}: {observed}'
    for name in [f'BNPL4_{x}' for x in 'abcdefg'] + [f'BNPL6_{x}' for x in 'abcdefg']:
        miss = df[name].map(lambda x: isinstance(x, StataMissingValue))
        assert (miss == (df.BNPL1 == 0)).all(), f'Unexpected routing: {name}'
    bnpl5_missing = df.BNPL5.map(lambda x: isinstance(x, StataMissingValue))
    assert bnpl5_missing[df.BNPL1 == 0].all(), 'BNPL5 present for nonusers'
    assert (~bnpl5_missing & (df.BNPL1 == 1)).sum() == 1935, 'Unexpected BNPL5 respondent count'
    return df, labels, values, mappings

def main():
    df, labels, values, mappings = load_and_validate()
    OUT.mkdir(parents=True, exist_ok=True)
    count = 0
    with (OUT / 'missing_tags.jsonl').open('w', encoding='utf-8', newline='\n') as sidecar:
        for col in df.columns:
            if df[col].dtype == object:
                mask = df[col].map(lambda x: isinstance(x, StataMissingValue))
                if mask.any():
                    for i, value in df.loc[mask, col].items():
                        sidecar.write(json.dumps({'row': int(i), 'variable': col, 'stata_missing': str(value)}) + '\n')
                        count += 1
                    df.loc[mask, col] = None
                    df[col] = pd.to_numeric(df[col], errors='raise')
    path = OUT / 'shed2025.parquet'
    df.to_parquet(path, index=False)
    back = pd.read_parquet(path)
    pd.testing.assert_frame_equal(df, back, check_dtype=False)
    json_values = {name: {str(k): v for k, v in entries.items()} for name, entries in values.items()}
    (OUT / 'metadata.json').write_text(json.dumps({'variable_labels': labels, 'value_labels': json_values, 'variable_value_label_names': mappings, 'source_sha256': EXPECTED, 'missing_tag_file': 'missing_tags.jsonl', 'missing_tag_row_convention': 'zero-based row position in the unchanged Stata and Parquet row order; identify respondent by shedid in that row'}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Validated {len(df)} rows and {len(df.columns)} columns; {count} missing tags; Parquet round-trip passed.')

if __name__ == '__main__':
    main()
