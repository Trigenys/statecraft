"""Regression tests for raw proxy coefficient handling (synthetic data, no asset claim)."""
import unittest
import numpy as np
from build_hair import parse_map,transfer,checked_transfer

def proxy(row):
    return 'basemesh hm08\nobj_file candidate.obj\nverts 0\n'+row+'\n'
class ProxyMappingTests(unittest.TestCase):
    def test_exact(self):
        _,i,w=parse_map(proxy('1'),3)
        np.testing.assert_array_equal(i,[[1,1,1]])
        np.testing.assert_array_equal(w,[[1,0,0]])
    def test_signed_extrapolation(self):
        _,i,w=parse_map(proxy('0 1 2 3.2 -1.6 -0.6 0 0 0'),3)
        np.testing.assert_allclose(w,[[3.2,-1.6,-0.6]])
        delta=np.array([[.01,0,0],[.02,0,0],[.03,0,0]])
        np.testing.assert_allclose(transfer(delta,i,w),[[-.018,0,0]])
    def test_non_unit_preserved(self):
        _,_,w=parse_map(proxy('0 1 2 .3 .3 .3 0 0 0'),3)
        np.testing.assert_allclose(w,[[.3,.3,.3]])
    def test_out_of_bounds(self):
        with self.assertRaisesRegex(ValueError,'outside base'):
            parse_map(proxy('3'),3)
    def test_nonfinite(self):
        with self.assertRaisesRegex(ValueError,'Non-finite'):
            parse_map(proxy('0 1 2 nan 0 1 0 0 0'),3)
    def test_bound(self):
        _,i,w=parse_map(proxy('0 1 2 100 -99 0 0 0 0'),3)
        with self.assertRaisesRegex(ValueError,'displacement'):
            checked_transfer(np.array([[1.,0,0],[0.,0,0],[0.,0,0]]),i,w,1.)
    def test_valid_bound(self):
        _,i,w=parse_map(proxy('0 1 2 .2 .3 .5 0 0 0'),3)
        np.testing.assert_allclose(checked_transfer(np.ones((3,3))*.1,i,w,2.),[[.05,.05,.05]])
if __name__=='__main__':unittest.main()
