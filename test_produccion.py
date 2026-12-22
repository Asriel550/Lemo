"""Local production contract. Never consumes API requests."""
import unittest,sys,json,shutil,os,tempfile,copy
from unittest.mock import patch
from pathlib import Path
from core import plan,visual,speech,subs
ROOT=Path(__file__).resolve().parent
class Contract(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);self.f=Path(d.name)
        self.src=ROOT/'proyectos/304';self.m=plan.load(self.src)
    def bad(self):
        (self.f/'montaje.json').write_text(json.dumps(self.m))
        with self.assertRaises(ValueError):plan.load(self.f)
    def test_clock(self):
        self.assertEqual([k['source'] for k in visual.timeline(self.m)],list(range(132)))
        self.assertEqual(subs.clock(7.12,True),'00:00:07,120')
        self.assertEqual(subs.clock(61.12),'0:01:01.12')
    def test_gap(self):
        self.m['shots'][1]['in']+=1;self.bad()
    def test_max(self):
        self.m['guion'][1]['sub']=['Solo se mueve cuando cierras los ojos'];self.bad()
    def test_clean(self):
        self.m['guion'][2]['sub']=['No parpadees.'];self.bad()
    def test_mix(self):
        self.m['guion'][2]['start']=2;self.bad()
    def test_match(self):
        self.m['guion'][2]['sub']=['No pestañees'];self.bad()
    def test_voice(self):
        shutil.copytree(self.src/'tomas',self.f/'tomas')
        with patch.object(speech.narrar,'load_key',side_effect=AssertionError('unexpected network')):
            p,meta,hit=speech.narration(self.f,self.m)
            self.assertTrue(hit);self.assertEqual(meta['sha256'],visual.digest(p))
            p.write_bytes(b'bad')
            with self.assertRaises(AssertionError):speech.narration(self.f,self.m)
    def test_variant(self):
        m=copy.deepcopy(self.m);m['guion'][2]['texto']='Míralo.'
        self.assertNotEqual(speech.request(m),speech.request(self.m))
        self.assertEqual(visual.timeline(m),visual.timeline(self.m))
    def test_doble_cadencia(self):
        import subprocess
        from core.director import regional
        film=self.f/'duplicado.mkv'
        tl=self.f/'movimiento.json'
        tl.write_text(json.dumps({'fps':16,'stride':2,'shots':[{'id':'a','in':0,'out':8}]}))
        raw=b''.join(bytes([x])*90*160*2 for x in range(0,160,20))
        subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','gray','-s','90x160',
                        '-r','32','-i','pipe:0','-c:v','ffv1',film],input=raw,check=True)
        qc=regional.scan(film,tl)
        self.assertEqual(qc['frames'],8)
        self.assertFalse(qc['issues'])
    def test_cache(self):
        with self.assertRaises(RuntimeError):visual.run(self.m,self.f,only_cache=True)
if __name__=='__main__':unittest.main()
