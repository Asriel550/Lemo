"""Cold reference, invalidation, empty-wet region, worker state and relighting."""
import unittest, tempfile, sys, os, json, subprocess as sp
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'air'))
import scene,volume,sequence
class Reuse(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory()
  cls.d=Path(cls.tmp.name)
  cls.indices=[6,7,50,79,102,110]
  # Include a new lighting state in 102 and reset the state in 110.
  base=[sys.executable,root/'air/scene.py',','.join(map(str,cls.indices))]
  for mode in ['base','new']:
   r=sp.run(base+[cls.d/mode,'90','1','3'],env=dict(os.environ,LEMO_FRESH='1' if mode=='base' else '0'),stdout=sp.PIPE,text=True,check=True)
   cls.log=r.stdout
  for mode in ['base','new']:
   out=cls.d/(mode+'vol');out.mkdir()
   if mode=='base':
    for i in cls.indices:volume.render(cls.d/mode/f'{i:03d}',out/f'{i:03d}.png',i,volume.controls('deep'),threads=1)
   else:volume.batch(cls.d/mode,cls.indices,'deep',out)
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def test_native_hits(self):
  self.assertIn('/007 cached=654 ',self.log)
  self.assertIn('/102 cached=0 ',self.log)
  self.assertIn('/110 cached=0 ',self.log)
 def test_buffers(self):
  for i in self.indices:
   for n in ['raw.png','scene.obj','g.id.png','g.depth.png','shot.txt']:
    p=Path(f'{i:03d}')/n
    self.assertTrue((self.d/'base'/p).read_bytes()==(self.d/'new'/p).read_bytes(),p)
 def test_pixels(self):
  for i in self.indices:
   f=f'{i:03d}.png'
   self.assertTrue((self.d/'basevol'/f).read_bytes()==(self.d/'newvol'/f).read_bytes(),i)
 def test_reflections(self):
  meta=lambda i:json.loads((self.d/'new'/f'{i:03d}'/'camera.json').read_text())
  self.assertFalse(meta(50)['wet'])
  self.assertGreater(meta(6)['mirror_rows'],0)
  self.assertLess(meta(110)['mirror_rows'],160)
 def test_unsafe_prefix(self):
  with self.assertRaises(ValueError):sequence.split_scene('a = load("x.obj")')
 def test_invalid_asset(self):
  with self.assertRaises(FileExistsError):sequence.stage('',self.d/'new',self.d)
if __name__=='__main__':unittest.main(verbosity=2)
