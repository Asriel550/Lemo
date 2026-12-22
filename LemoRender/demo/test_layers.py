import subprocess,sys,os,json,unittest,tempfile
from pathlib import Path
from PIL import Image
import numpy as np
bin=Path(__file__).resolve().parents[1]/'bin/lemo-render'
src='''panel=box(2,.2,2)
chip=box(.25,.1,.25)|move(0,1,0)
camera((0,-5,0),(0,0,0),fov=40)
render(size=(81,65),ground=false)
'''
def channel(file):
 a=np.asarray(Image.open(file)).astype(np.uint32)
 return (a @ np.array([65536,256,1],dtype='uint32'))
class Lemo(unittest.TestCase):
 def invoke(self,scene=src,flags=()):
  with tempfile.TemporaryDirectory() as td:
   r=subprocess.run([bin,'eval','--layers','shot',*flags,'-'],input=scene,text=True,capture_output=True,cwd=td)
   if r.returncode: return r.returncode
   return json.loads(r.stdout)['visibility']['parts'],channel(Path(td)/'shot.id.png'),channel(Path(td)/'shot.depth.png')
 def test_hidden(self):
  p,i,z=self.invoke()
  self.assertEqual(p['chip']['visible_pixels'],0)
  self.assertEqual(i[32,40],p['panel']['id'])
  self.assertEqual(z[32,40],4900)
  self.assertEqual(z[0,0],0)
  self.assertEqual(i[0,0],0)
  self.assertTrue(z[39,40]>4900)
 def test_in_front(self):
  p,i,z=self.invoke(src.replace('0,1,0','0,-1,0'))
  self.assertEqual(i[32,40],p['chip']['id'])
  self.assertEqual(z[32,40],3950)
  self.assertEqual(p['chip']['visible_pixels'],(i==p['chip']['id']).sum())
 def test_ortho(self):
  p,i,z=self.invoke(src.replace('fov=40','fov=40,ortho=true'))
  self.assertTrue((z[i==1]==4900).all())
 def test_three_bytes(self):
  p,i,z=self.invoke(src.replace('-5,0','-82,0'))
  self.assertEqual(z[32,40],81900)
 def test_size(self):
  p,i,z=self.invoke(flags=['--size','300x200'])
  self.assertEqual(z.shape,(200,300))
 def test_batch_has_no_side_effects(self):
  with tempfile.TemporaryDirectory() as td:
   for name in ('one.pipe','two.pipe'): (Path(td)/name).write_text(src)
   res=subprocess.run([bin,'eval','--layers','test','one.pipe','two.pipe'],cwd=td,capture_output=True)
   self.assertNotEqual(res.returncode,0)
   self.assertEqual(list(Path(td).glob('*.png')),[])
 def test_reject(self):
  for opts in [['--quiet'],['--frames','2'],['--size','8192x8192']]:
   self.assertNotEqual(self.invoke(flags=opts),0)
   self.assertIsInstance(self.invoke(flags=opts),int)
if __name__=='__main__': unittest.main()
