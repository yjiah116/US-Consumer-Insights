import sys
import unittest
from pathlib import Path
import hashlib
import json
import pandas as pd
from pandas.io.stata import StataMissingValue
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from ingest_stata import load_and_validate

class StataValidation(unittest.TestCase):
    def test_source_and_selected_fields(self):
        df, labels, values, mappings = load_and_validate()
        self.assertEqual(len(df), 12934)
        self.assertEqual(len(labels), 817)
        self.assertTrue(values)
        self.assertEqual(df.INF3_e.value_counts().to_dict(), {0: 7156, 1: 5778})

    def test_parquet_matches_stata_values_and_missing_locations(self):
        root = Path(__file__).resolve().parents[1]
        expected = pd.read_stata(root / 'data/raw/public2025.dta', convert_categoricals=False, convert_missing=False, convert_dates=False)
        actual = pd.read_parquet(root / 'data/processed/shed2025.parquet')
        pd.testing.assert_frame_equal(expected, actual, check_dtype=False)

    def test_original_source_checksums(self):
        root = Path(__file__).resolve().parents[1]
        hashes = {'data/raw/SHED_2025codebook.pdf': '3c36fefa06330c91fa946a94d61ab4906128b2eb2e26d233cface361cc769b2a',
                  'data/raw/public2025.dta': '4640b8d649a3af3660ff8b8fa73329c1eb56ae651ad5377ae0970094085e5a72'}
        for path, digest in hashes.items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), digest)

    def test_missing_tag_sidecar_matches_every_source_cell(self):
        root = Path(__file__).resolve().parents[1]
        source = pd.read_stata(root / 'data/raw/public2025.dta', convert_categoricals=False, convert_missing=True, convert_dates=False)
        parquet = pd.read_parquet(root / 'data/processed/shed2025.parquet')
        count = 0
        with (root / 'data/processed/missing_tags.jsonl').open(encoding='utf-8') as stream:
            for col in source.columns:
                if source[col].dtype != object:
                    continue
                for row, value in source[col].items():
                    if isinstance(value, StataMissingValue):
                        line = stream.readline()
                        self.assertTrue(line, 'Missing sidecar entry')
                        self.assertEqual(json.loads(line), {'row': row, 'variable': col, 'stata_missing': str(value)})
                        self.assertTrue(pd.isna(parquet.at[row, col]))
                        count += 1
            self.assertEqual(stream.readline(), '', 'Unexpected extra sidecar entries')
        self.assertEqual(count, 2563904)

if __name__ == '__main__':
    unittest.main()
