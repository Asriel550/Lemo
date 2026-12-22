"""Render small independent samples using the real tracer and compare their RGB."""
import os, pathlib, unittest, tempfile, subprocess, hashlib, json
P=pathlib.Path
root=P(__file__).resolve().parents[1]
def fixtures():
 for mat in ['mat("paint",color="#ba6447")','mat("glass")','mat("veil",alpha=.4)','mat("plastic",roughness=.12)']:
  for style in ['"area",size=1.1','"point",radius=.07','"spot",angle=88']:
   yield mat+' '+style, f'''floor=box(6,6,.15)|move(0,0,-.075)
orb=sphere(.54,segs=18,rings=10,at=(0,.1,.57))|{mat}
bar=box(.25,.5,1.4)|move(-.74,.21,.7)
light({style},at=(1.6,-1,3),look=(0,0,0),power=65)
camera((1.6,-4,2.4),(0,0,.3),fov=45)
render(size=(96,80),ground=false,seed=26,spp=5,bounces=3,threads=2,denoise=false)
'''
def capture(binary):
 out={}
 with tempfile.TemporaryDirectory() as td:
  d=P(td)
  for i,(title,source) in enumerate(fixtures()):
   (d/'sample.pipe').write_text(source)
   file=d/f'{i}.png'
   r=subprocess.run([binary,'render','-q','--out',file.name,'sample.pipe'],capture_output=True,cwd=d)
   if r.returncode:raise RuntimeError(r.stderr.decode())
   out[title]=hashlib.sha256(file.read_bytes()).hexdigest()
 return out
class Shadows(unittest.TestCase):
 def test_reference(self):
  expected=json.loads((root/'reuse/shadows05.json').read_text())
  self.assertEqual(len(expected),12)
  self.assertGreaterEqual(len(set(expected.values())),9)
  self.assertEqual(capture(root/'bin/lemo-render'),expected)
if __name__=='__main__':unittest.main()
