"""Fail closed when the source cannot be parsed as standard CSV."""
import csv
import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/raw/public2025.csv'

@unittest.skipUnless(DATA.exists(), 'Optional official CSV was not supplied; Stata is the primary source')
class SourceValidation(unittest.TestCase):
    def test_source_checksum(self):
        self.assertEqual(hashlib.sha256(DATA.read_bytes()).hexdigest(), 'd8f67a75f7e584cec5ed34727f83369b964871e6c7cf311ddebde5c2f2a238c4')

    def test_known_strict_csv_quoting_error(self):
        with DATA.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            header = next(reader)
            self.assertEqual(len(header), 817)
            with self.assertRaises(csv.Error):
                for _ in reader:
                    pass

if __name__ == '__main__':
    unittest.main()
