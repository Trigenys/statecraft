import unittest,tempfile
from pathlib import Path
import numpy as np
from build_wardrobe import delete_vertices,visible_bust_faces,crop_vertices,crop_residual,crop_displacement
from build_hair import verify_archive
class WardrobeTests(unittest.TestCase):
    def test_mask_ranges(self):
        self.assertEqual(delete_vertices('delete_verts\n1 - 3 5\n\nname end\n',8),{1,2,3,5})
    def test_mask_invalid(self):
        for row in ['3 - 1','3 - 9','3 -']:
            with self.assertRaises(ValueError):delete_vertices('delete_verts\n'+row,8)
    def test_bust_only_and_mask(self):
        v=np.array([[0,2,0],[1,2,0],[0,2,1],[0,1,0],[1,1,0],[0,0,0]])
        f=[[(0,0),(1,0),(2,0)],[(0,0),(3,0),(4,0)],[(3,0),(4,0),(5,0)]]
        self.assertEqual(visible_bust_faces(f,v,set(range(6)),1.5,.5,set()),[f[1]])
        self.assertEqual(visible_bust_faces(f,v,set(range(6)),1.5,.5,{3}),[])
    def test_fully_covered_bust(self):
        v=np.array([[0,2,0],[1,2,0],[0,2,1],[0,1,0],[1,1,0]])
        f=[[(0,0),(1,0),(2,0)],[(0,0),(3,0),(4,0)]]
        full=visible_bust_faces(f,v,set(range(5)),1.5,.5,set())
        self.assertEqual(len(full),1)
        self.assertEqual(visible_bust_faces(f,v,set(range(5)),1.5,.5,{3,4}),[])
    def test_crop_excludes_unused_extremes(self):
        v=np.array([[0.,2,0],[1,2,0],[0,2,1],[0,-9,0]])
        f=[[(0,0),(1,0),(2,0)],[(0,0),(1,0),(3,0)]]
        crop,used=crop_vertices(f,v,1.)
        self.assertEqual(crop,[f[0]])
        base=v.copy();base[3,1]=0
        anchor=np.repeat(np.arange(4)[:,None],3,axis=1)
        weights=np.tile([1.,0,0],(4,1))
        self.assertEqual(crop_residual(v,base,anchor,weights,used,1.),(0.,9.))
        delta=np.zeros_like(v);delta[3,1]=100.
        np.testing.assert_array_equal(crop_displacement(delta,anchor,weights,used,1.),np.zeros_like(v))
    def test_crop_keeps_retained_guard(self):
        v=np.array([[0.,2,0],[1,2,0],[0,2,1]])
        anchor=np.repeat(np.arange(3)[:,None],3,axis=1)
        weights=np.tile([1.,0,0],(3,1))
        delta=np.ones_like(v)
        with self.assertRaises(ValueError):
            crop_displacement(delta,anchor,weights,np.arange(3),1.)
    def test_unapproved_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'archive.zip';p.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'Unapproved'):verify_archive(p)
if __name__=='__main__':unittest.main()
