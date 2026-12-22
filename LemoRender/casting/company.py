"""Stage several independently dressed instances in one 3D scene, with shared lighting."""
from lemo import *
import math
DEFAULT=[
 {"actor":"tomas","at":[-.755,1.10],"heading":12,"gaze":10,"frame":37},
 {"actor":"irene","torch":True,"at":[-.336,-.025],"heading":-2,"gaze":22,"frame":34},
 {"actor":"nadia","at":[.285,.395],"heading":-8,"gaze":-9,"frame":39},
 {"actor":"bruno","at":[.753,1.20],"heading":-26,"gaze":-30,"frame":37}]
def ensemble(cfg,target,width,spp,threads):
 movie.hall(.35)
 movie.visitor(.0,4.6,-.18)
 registry=[]
 for i,slot in enumerate(cfg):
  if 'profile' not in slot and slot.get('actor') not in {p.stem for p in DIR.glob('*.json')}:raise ValueError('Perfil sin registrar')
  if len(slot['at'])!=2 or not all(math.isfinite(v) for v in [*slot['at'],slot['frame'],slot['heading'],slot['gaze']]):raise ValueError('Posición o gesto')
  data=slot['profile'] if 'profile' in slot else json.loads((DIR/(slot['actor']+'.json')).read_text())
  model=Profile(data);model.paint()
  k=slot['frame']/16;c,e,eye,blink=act(data['reaction'],k,.60)
  torch=slot.get("torch",False)
  if not torch:c.update(codo_luz=13,hombro_luz=[-1,-2,0],muneca_luz=[3,0,0])
  start=len(lines);prefix='cast'+str(i)+'_'
  a=performer.perform(0,0,slot['heading'],slot['gaze'],eye,blink,k,c,e,model,torch)
  size=np.array([data['build'],(data['build']+data['height'])/2,data['height']]);T=np.array([*slot['at'],0])
  for j in range(start,len(lines)):
   ln=lines[j]
   if ln.startswith('light'):
    def atpoint(m):return m[1]+p(np.array([float(x) for x in m[2].split(',')])*size+T)
    lines[j]=re.sub(r'((?:at|look)=)\(([^)]*)\)',atpoint,ln)
   else:
    match=re.search(r'load\("(\w+\.obj)"',ln)
    if match:
     path=match[1];Path(path).rename(prefix+path);ln=ln.replace(path,prefix+path)
    ln=ln.replace('mat("','mat("'+prefix)
    lines[j]=ln+' | scale'+p(size)+' | move'+p(T)
  registry.append(dict(name=data['name'],prefix=prefix,head=(np.array(a['joints_m']['cabeza'])*size+T).tolist()))
 movie.light((.08,-1.18,2.01),(0,.02,1.5),'ffca90',7,1.08)
 movie.light((.79,1.95,2.17),(.21,.36,1.63),'74d7ed',8,.62)
 movie.light((-.67,1.88,2.02),(-.55,.4,1.51),'ff9857',5,.7)
 lines.append('camera((0,-2.53,1.50),(0,.29,1.395),fov=27.5)')
 lines.append(f'render(size=({width},{width*5//8}),spp={spp},bounces=2,threads={threads},ground=false,bloom=.16,lens=.13)')
 src='\n'.join(lines)
 Path('set.pipe').write_text(src)
 r=sp.run([root/'bin/lemo-render','eval','--json','--visibility','--render',str(target)+'.png','set.pipe'],stdout=sp.PIPE)
 if r.returncode:raise RuntimeError(r.stdout[:500])
 v=json.loads(r.stdout)['visibility']['parts']
 for d in registry:
  keys=re.findall(r'^(\w+) = load\("'+d['prefix']+'faceskin.obj"',src,re.M)
  d['face_px']=sum(v[k]['visible_pixels'] for k in keys)
 Path(str(target)+'.json').write_text(json.dumps(registry,indent=1,ensure_ascii=False))
 print(json.dumps(registry,ensure_ascii=False))
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--cast',type=Path);parser.add_argument('--out',type=Path,default=Path('Reparto'))
 parser.add_argument('--width',type=int,default=960);parser.add_argument('--spp',type=int,default=5);parser.add_argument('--threads',type=int,default=4)
 a=parser.parse_args();cfg=json.loads(a.cast.read_text()) if a.cast else DEFAULT
 target=a.out.resolve();target.parent.mkdir(exist_ok=True,parents=True)
 with tempfile.TemporaryDirectory() as td:
  os.chdir(td);performer.mouth_texture();ensemble(cfg,target,a.width,a.spp,a.threads)
