from run import *
from director import diagnose
import unittest
class Tests(unittest.TestCase):
 def mesh(self,op,ok=True):
  src='a=box(1,1,1)|move(2,0,0)|'+op
  r=sp.run([root/'bin/lemo-render','eval','--json','-'],input=src.encode(),stdout=sp.PIPE)
  self.assertEqual(r.returncode==0,ok)
  if ok:return json.loads(r.stdout)['parts']['a']
 def test_about_pivot(self):
  p=self.mesh('joint((1,0,0),(0,0,90),(0,0,0),(0,0,90))')
  self.assertEqual(p['bbox_min'],[.5,.5,-.5])
  self.assertEqual(p['volume'],1)
 def test_limit(self):
  self.mesh('joint((1,0,0),(0,0,91),(0,0,0),(0,0,90))',False)
 def test_missing(self):
  self.mesh('joint((1,0,0),(0,0,0))',False)
 def test_nested(self):
  p=self.mesh('joint((1,0,0),(0,0,90),(0,0,0),(0,0,90))|joint((0,0,0),(0,0,90),(0,0,0),(0,0,90))')
  self.assertEqual(p['bbox_max'],[-.5,1.5,.5])
 def test_bad_json(self):
  for k in [{'pose':'aparecer'},{'ojos':10},{'ajustes':{'bajar':-2}},{'ajustes':{'giro':[0,1,0]}}]:
   self.assertRaises(ValueError,check,[{'f':0,'pose':'reposo','cara':'alarma',**k}])
 def test_all_frames(self):
  seq=json.loads((here/'toma.json').read_text())
  for i in range(144):
   c,e,v,b=at(seq,i)
   self.assertTrue(0<=b<=1 and -9<=v<=9)
   for s in (-1,1):
    a,k,h,l1,l2=performer.leg(s,c['bajar'],c['lado'])
    self.assertAlmostEqual(dist(a,k),l1)
    self.assertAlmostEqual(dist(h,k),l2)
 def test_blink(self):
  keys=json.loads((here/'toma.json').read_text())
  self.assertEqual(at(keys,121)[-1],1)
  self.assertEqual(at(keys,125)[-1],0)
 def test_need(self):
  self.assertFalse(diagnose(dict(frame=4,pixels={},alerts=[],error_mm=0),144,{'handL':1})['ok'])
 def test_camera_check(self):
  with tempfile.TemporaryDirectory() as td:
   r=sp.run([root/'bin/lemo-actor','--check','--camera','rostro','--frames','125','--require','handL=30','--out',td,'--width','144'],stdout=sp.PIPE)
   self.assertEqual(r.returncode,2)
   self.assertFalse(list(Path(td).glob('*.png')))
   self.assertFalse(json.loads(r.stdout)['ok'])
if __name__=='__main__':unittest.main()
