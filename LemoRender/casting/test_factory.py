import unittest
from lemo import *
class Factory(unittest.TestCase):
 def setUp(self):self.irene=json.loads((DIR/'irene.json').read_text())
 def test_catalogue(self):
  people=[validate(json.loads(f.read_text())) for f in DIR.glob('*.json')]
  for k in ['name','hair','detail','reaction','outfit']:
   self.assertEqual(len({d[k] for d in people}),4)
 def test_swap(self):
  d=validate({**self.irene,'jaw':1.06,'hair':'beanie','detail':'hoops','outfit':'uniform'})
  self.assertEqual(d['hair'],'beanie')
 def test_limits(self):
  for k,v in [('hair','b'),('seed',.7),('build',0),('lid',8),('jaw',float('inf')),('height',-1),('eyes','broken'),('fabric',[12,13]),('xyz',1)]:
   self.assertRaises(ValueError,validate,{**self.irene,k:v})
 def test_subtle(self):
  for style in OPTIONS['reaction']:
   rows=[act(style,i/16) for i in range(46)]
   self.assertLessEqual(max(e[3] for c,e,v,b in rows),2.05)
   self.assertLess(max(abs(c['giro']) for c,e,v,b in rows),3.5)
   self.assertLess(max(abs(c['cabeza']) for c,e,v,b in rows),19)
   self.assertLess(max(abs(v) for c,e,v,b in rows),5)
   self.assertGreater(max(b for c,e,v,b in rows),.70)
 def test_eyes_lead(self):
  for style in OPTIONS['reaction']:
   c0,e0,v0,b0=act(style,.94)
   c1,e1,v1,b1=act(style,1.28)
   self.assertGreater(abs(v1-v0),5)
   self.assertLess(abs(c1['cabeza']-c0['cabeza']),2.5)
 def test_deterministic(self):
  for style in OPTIONS['reaction']:self.assertEqual(act(style,1.2),act(style,1.2))
 def test_new_profile(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'custom.json'
   sp.run([root/'bin/lemo','create','--actor','irene','--set','{"name":"Ana","hair":"beanie","outfit":"field","detail":"hoops"}','--out',path],check=True)
   self.assertEqual(json.loads(path.read_text())['name'],'Ana')
   sp.run([root/'bin/lemo','check','--profile',path,'--frames','31','--no-torch','--width','162','--out',d],check=True)
   q=json.loads((Path(d)/'031.json').read_text())
   self.assertNotIn('linterna',q['joints_m'])
   self.assertFalse(list(Path(d).glob('*.png')))
 def test_retarget(self):
  with tempfile.TemporaryDirectory() as d:
   sp.run([root/'bin/lemo','check','--actor','tomas','--clip',root/'actor/susto.json','--frames','12','--width','162','--camera','cuerpo','--out',d],check=True)
   self.assertTrue('linterna' in json.loads((Path(d)/'012.json').read_text())['joints_m'])
if __name__=='__main__':unittest.main()
