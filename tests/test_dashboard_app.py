import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from dashboard.data import load_outputs, displayable
from dashboard.charts import bar_chart, comparison_chart

PAGES=['Executive overview','Spending & inflation','Purchase behavior','Payment insights','Advanced analytics','Business implications','Methodology & trust']

class DashboardAppTests(unittest.TestCase):
    def test_all_pages_render(self):
        app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=30).run()
        for page in PAGES:
            with self.subTest(page=page):
                app.sidebar.radio[0].set_value(page).run()
                self.assertEqual(len(app.exception),0,[str(e.message) for e in app.exception])
                self.assertEqual(len(app.error),0,[str(e.value) for e in app.error])
                self.assertTrue(len(app.title)>0)

    def test_purchase_filter_and_model_controls(self):
        app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=30).run()
        app.sidebar.radio[0].set_value('Purchase behavior').run()
        app.selectbox[0].set_value('35–44').run()
        self.assertEqual(len(app.exception),0)
        self.assertTrue(any('2,207' in x.value for x in app.markdown))
        app.sidebar.radio[0].set_value('Advanced analytics').run()
        app.selectbox[0].set_value('Demographics + economic context').run()
        next(r for r in app.radio if r.label == 'Compare by').set_value('Household income').run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(len(app.error),0)
        app.selectbox[0].set_value('Demographics').run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(len(app.error),0)

    def test_chart_and_suppression(self):
        t=load_outputs()['metrics']
        rows=t[(t.variable=='BNPL5')&(t.segment_type=='Overall')]
        figure=bar_chart(displayable(rows))
        self.assertEqual(len(figure.data[0].x),5)
        self.assertEqual(len(displayable(rows)),5)
        self.assertGreater(len(figure.to_json()),1000)

    def test_accessible_table_and_bnpl_disclosure(self):
        app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=30).run()
        app.sidebar.radio[0].set_value('Payment insights').run()
        self.assertEqual(len(app.exception),0)
        text=' '.join(str(x.value) for x in app.markdown)
        captions=' '.join(str(x.value) for x in app.caption)
        self.assertIn('research-table',text)
        self.assertIn('tabindex="0"',text)
        self.assertIn('1,935 valid values',captions)
        self.assertIn('69 missing',captions)
        self.assertIn('complementary',captions)

    def test_spending_and_payment_dimension_controls(self):
        app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=30).run()
        app.sidebar.radio[0].set_value('Spending & inflation').run()
        next(r for r in app.radio if r.label == 'Comparison').set_value('Household income').run()
        next(s for s in app.selectbox if s.label == 'Measure').set_value('Spending exceeded income').run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(len(app.error),0)
        app.sidebar.radio[0].set_value('Payment insights').run()
        next(r for r in app.radio if r.label == 'Compare adoption by').set_value('Household income').run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(len(app.error),0)

    def test_historical_measure_and_income_block_tables(self):
        app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=30).run()
        app.sidebar.radio[0].set_value('Spending & inflation').run()
        next(s for s in app.selectbox if s.label=='Historical survey measure').set_value('Used BNPL in past year').run()
        self.assertEqual(len(app.exception),0)
        text=' '.join(str(x.value) for x in app.markdown)
        self.assertIn('12.1',text)
        app.sidebar.radio[0].set_value('Advanced analytics').run()
        self.assertEqual(len(app.exception),0)
        text=' '.join(str(x.value) for x in app.markdown)
        self.assertIn('M2 plus financial well-being',text)
        self.assertIn('7.4',text)

    def test_missing_file_has_actionable_error(self):
        with patch('dashboard.data.FILES',{'metrics':ROOT/'does-not-exist.csv'}):
            with self.assertRaisesRegex(FileNotFoundError,'Run the research analysis scripts'):
                load_outputs()

if __name__=='__main__': unittest.main()
