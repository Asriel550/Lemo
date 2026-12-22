from plates import *
sys.path.insert(0,str(root/'casting'))
import lemo as L
from geo import lines,p,f
from motion import smooth
def setcam(src,eye,aim,fov):
 return re.sub(r'^camera\(.*$',f'camera({p(eye)},{p(aim)},fov={f(fov)})',src,flags=re.M)
def design(i,w,n,threads,actor='irene'):
 # Four cuts. All comparators use the very same Pipe scene and hero pose.
 model=L.Profile(json.loads((L.DIR/(actor+'.json')).read_text()))
 if i<40:
  u=i/39
  s,_=L.frame(model,i*.78,'medio',w,n,threads,None,False,1,scene_only=True)
  # Low dolly, keep the figure in the lane to camera right.
  s=setcam(s,(.215-.16*u,-3.09+.76*u,.89+.32*u),(-.08-.044*u,0,1.05+.20*u),43-2*u)
  return s
 if i<66:
  s,_=L.frame(model,i-20,'retrato',w,n,threads,None,False,1,scene_only=True)
  return s
 lines.clear();L.meshes.clear()
 if i<104:
  u=(i-66)/37
  lights=1-.92*smooth((u-.77)/.16)
  L.movie.hall(i/16,lights)
  L.movie.visitor(.06,5.05,.31-.32*smooth(u*1.2))
  eye=(-.44+.32*u,-.22+1.12*u,.28+.20*u);aim=(.09,5.1,.48+.47*u);fov=46-2*u
 else:
  u=smooth((i-104)/27)
  L.movie.hall(i/16,.52)
  L.movie.visitor(-.475,1.31,.012+.27*smooth((i-109)/20))
  L.movie.light((-.58,.75,1.606),(-.38,1.3,1.82),'ffba7b',.55,.26)
  eye=(-.61-.08*u,-.74+.51*u,1.49+.18*u);aim=(-.086+.086*u,3.82,1.91-.034*u);fov=33-6*u
 lines.extend(['camera('+p(eye)+','+p(aim)+',fov='+f(fov)+')',f'render(size=({w},{w*16//9}),spp={n},bounces=2,threads={threads},ground=false,bloom=.2,lens=.16)'])
 return '\n'.join(lines)
def frames(seq,out,w=324,spp=5,threads=4):
 if os.getenv("LEMO_FRESH")!="1":
  from sequence import frames_cached
  return frames_cached(seq,out,design,L.performer.mouth_texture,w,spp,threads)
 out=out.resolve()
 with tempfile.TemporaryDirectory() as td:
  cwd=os.getcwd()
  try:
   os.chdir(td);L.performer.mouth_texture()
   for i in seq:
    s=design(i,w,spp,threads)
    bake(s,out/f'{i:03d}')
    print(i,flush=True)
  finally:os.chdir(cwd)
if __name__=='__main__':
 frames(range(*map(int,sys.argv[1].split(':'))) if ':' in sys.argv[1] else list(map(int,sys.argv[1].split(','))),Path(sys.argv[2]),*map(int,sys.argv[3:]))
