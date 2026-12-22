"""The visitor must look the same before and after every actor."""
import os,sys,tempfile,unittest,subprocess,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'air'))
from scene import design,L
class Independence(unittest.TestCase):
    def test_cast(self):
        start=Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                L.performer.mouth_texture()
                for actor in ['irene','tomas','bruno','nadia']:
                    for i in [119,6,119]:
                        script=design(i,144,1,2,actor)
                        self.assertIn('mat("pmaskline",color="#9a6052",roughness=0.64',script)
            finally:
                os.chdir(start)
    def test_reorder(self):
        with tempfile.TemporaryDirectory() as directory:
            d=Path(directory)
            for run,indices,threads in [('a','6,66,131',1),('b','131,66,6',3)]:
                subprocess.run([root/'bin/lemo','sequence','--frames',indices,'--width','108',
                    '--threads',str(threads),'--spp','2','--preset','deep','--out',d/run],check=True,stdout=subprocess.PIPE)
            for name in ('006.png','066.png','131.png'):
                self.assertEqual((d/'a/beauty'/name).read_bytes(),(d/'b/beauty'/name).read_bytes())
if __name__=='__main__':unittest.main()
