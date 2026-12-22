from volume import *
import unittest
class AirTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory()
  cls.d=Path(cls.tmp.name);cls.b=cls.d/'bundle'
  sp.run([root/'bin/lemo','air','--sample','6','--preset','deep','--width','144','--spp','2','--threads','3','--out',cls.d/'demo.png','--save-bundle',cls.b],check=True)
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def compute(self,idx=6,mods=None,threads=2):
  target=self.d/'processed.png'
  render(self.b,target,idx,controls('deep',mods),threads=threads)
  return np.array(Image.open(target))
 def test_controls(self):
  for k,v in [('wet',2),('grain',.33),('density',float('nan')),('torch',True),('bad',0)]:
   with self.assertRaises(ValueError):controls('night',{k:v})
  self.assertEqual(controls('deep',{'wet':0})['wet'],0)
  self.assertEqual(controls('deep')['wet'],1)
 def test_bundle(self):
  d=json.loads((self.b/'camera.json').read_text())
  self.assertTrue(d['wet'])
  self.assertGreater(len(d['parts']),15)
  self.assertGreater(np.asarray(Image.open(self.b/'mirror.png')).std(),5)
  self.assertGreater((self.b/'scene.obj').stat().st_size,10000)
  self.assertTrue(any(l[-1] for l in lightlist((self.b/'shot.txt').read_text())))
 def test_thread_replay(self):
  np.testing.assert_array_equal(self.compute(threads=1),np.array(Image.open(self.d/'demo.png')))
 def test_off(self):
  np.testing.assert_array_equal(self.compute(mods=dict.fromkeys(PRESETS['deep'],0)),np.array(Image.open(self.b/'raw.png').convert('RGB')))
 def test_effects(self):
  ref=self.compute()
  for key in PRESETS['deep']:
   with self.subTest(effect=key):self.assertTrue(np.any(ref!=self.compute(mods={key:0})))
 def test_motion(self):
  self.assertTrue(np.any(self.compute(6,{'grain':0})!=self.compute(16,{'grain':0})))
if __name__=='__main__':unittest.main(verbosity=2)
