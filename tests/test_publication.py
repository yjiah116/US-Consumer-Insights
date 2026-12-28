import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_publication import verify

class PublicationTests(unittest.TestCase):
    def test_proposed_files_and_safe_aggregates(self):
        self.assertGreater(len(verify()),50)

if __name__=='__main__': unittest.main()
