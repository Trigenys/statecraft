import unittest
from household_controls import parse,select
class TestControls(unittest.TestCase):
    def row(self,year=2020):
        return dict(iso3='ZZZ',year=year,source='synthetic test only',one=20,two_three=40,four_five=25,six_plus=15)
    def test_as_of_and_no_fallback(self):
        rows=[parse(self.row(2020)),parse(self.row(2025))]
        self.assertEqual(select(rows,'ZZZ',2023).year,2020)
        self.assertIsNone(select(rows,'CMR',2023));self.assertIsNone(select(rows,'ZZZ',2010))
        with self.assertRaises(ValueError):select(rows+[rows[0]],'ZZZ',2023)
    def test_validation(self):
        for v in ['NaN',-1,70]:
            r=self.row();r['one']=v
            with self.assertRaises(ValueError):parse(r)
if __name__=='__main__':unittest.main()
