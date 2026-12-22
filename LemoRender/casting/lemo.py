import sys,os,re,subprocess,json,tempfile,argparse
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'actor'),str(root/'demo/model')]
from run import movie,geo,performer,at
from factory import *
from motion import act,smooth
VERSION='0.6.0'
def lens(d,t,view):
 z=d['height']*1.685
 if view=='auto':view='medio' if t<1.25 else 'retrato'
 if view=='medio':
  return (.116+.05*t,-2.02+.145*t,z-.31),(-.107,.0,z-.282),42,0
 if view=='cuerpo':return (.12,-3.28,1.22),(-.19,0,1),41,0
 if view=='ficha':return (.069,-1.28,z-.037),(-.305,-.028,z-.054),31,.002
 u=smooth((t-1.17)/1.92)
 return (.042-.132*u,-1.106+.13*u,z-.014+.029*u),(-.303-.023*u,-.037,z-.04+.012*u+(.058 if d["hair"]=="puff" else 0)),(35.5 if d["hair"]=="puff" else 31)-1.7*u,.0035
def frame(model,i,view,width,spp,threads,stem,fast,gain,keys=None,torch=True,scene_only=False):
 d=model.d; t=i/16
 lines.clear();meshes.clear()
 model.paint()
 movie.hall(t,1-.28*smooth((t-.94)/.05)*(1-smooth((t-1.01)/.097)))
 movie.visitor(.28,5.83,.32-.44*smooth((t-.88)/.86))
 c,e,eye,blink=act(d['reaction'],t,gain) if keys is None else at(keys,i)
 if not torch:c.update(codo_luz=13,hombro_luz=[-1,-2,0],muneca_luz=[3,0,0])
 start=len(lines)
 report=performer.perform(0,0,8,17,eye,blink,t,c,e,model,torch)
 scale=np.array([d['build'],(d['build']+d['height'])*.5,d['height']])
 offset=np.array([-.315,0,0])
 def place(pt):return np.asarray(pt)*scale+offset
 for j in range(start,len(lines)):
  q=lines[j]
  if q.startswith('light'):
   def translate(m):return m[1]+p(place([float(x) for x in m[2].split(',')]))
   lines[j]=re.sub(r'((?:at|look)=)\(([^)]*)\)',translate,q)
  else:lines[j]=q+' | scale'+p(scale)+' | move'+p(offset)
 report['joints_m']={k:place(v).tolist() for k,v in report['joints_m'].items()}
 cam,aim,fov,ap=lens(d,t,view)
 # Broad bounce to retain the eyes in the amber half of the face
 z=1.685*d['height']
 movie.light((.135,-.88,z+.17),(-.3,0,z),'ffd2a0',1.24 if d["reaction"]!="cautious" else 2.65,.53)
 lines.extend(['camera('+p(cam)+','+p(aim)+',fov='+f(fov)+',aperture='+f(ap)+',focus='+f(dist(cam,aim))+')',f'render(size=({width},{width*16//9}),spp={spp},bounces=2,threads={threads},ground=false,bloom=.2,lens=.16)'])
 src='\n'.join(lines)
 if scene_only:return src,report
 Path('actor.pipe').write_text(src)
 cmd=[str(root/'bin/lemo-render'),'eval','--json','--visibility']
 if not fast:cmd+=['--render',str(stem)+'.png']
 r=subprocess.run(cmd+['actor.pipe'],stdout=subprocess.PIPE)
 if r.returncode:raise RuntimeError(r.stdout[:400])
 parts=json.loads(r.stdout)['visibility']['parts']
 cells={}
 for key,name in re.findall(r'^(\w+) = load\("([^"]+).obj"',src,re.M):
  group=next((q for q in ['faceiris','facewhite','faceglint','faceskin','face','mask','legs','handR','handL','coat'] if name.startswith(q)),None)
  if group:cells[group]=cells.get(group,0)+parts[key]['visible_pixels']
 alerts=[]
 if cells.get('faceskin',0)<width*width*.001:alerts.append('rostro')
 if blink<.3 and not cells.get('facewhite',0):alerts.append('ojos')
 if report['error_mm']>.001:alerts.append('longitud local')
 report.update(actor=d['name'],frame=i,px=cells,blink=blink,eye=eye,channels=c,face=e,alerts=alerts)
 Path(str(stem)+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
 print(json.dumps(dict(frame=i,name=d['name'],eyes=cells.get('facewhite'),mask=cells.get('mask'),alerts=alerts),ensure_ascii=False),flush=True)
 return report
def main():
 p=argparse.ArgumentParser()
 p.add_argument('action',choices=['list','version','render','check','create'])
 p.add_argument('--actor',default='irene');p.add_argument('--profile',type=Path);p.add_argument('--set',type=json.loads,default={});p.add_argument('--out',type=Path,default=Path('take'))
 p.add_argument('--frames',default='32');p.add_argument('--camera',choices=['auto','medio','cuerpo','ficha','retrato'],default='auto')
 p.add_argument('--width',type=int,default=324);p.add_argument('--spp',type=int,default=5);p.add_argument('--threads',type=int,default=4)
 p.add_argument('--gain',type=float,default=1);p.add_argument('--clip',type=Path)
 p.add_argument('--atmosphere',choices=['subtle','night','deep'])
 p.add_argument('--air-set',type=json.loads,default={})
 p.add_argument('--no-torch',action='store_true',help='Mano derecha relajada sin linterna')
 a=p.parse_args()
 if a.action=='version': print('Lemo Render',VERSION,'/ airpass 0.6.0 / núcleo 0.6.0');return
 names=sorted(q.stem for q in DIR.glob('*.json'))
 if a.air_set and not a.atmosphere:p.error('--air-set requiere --atmosphere')
 if a.atmosphere and a.action!='render':p.error('Usa --atmosphere con render')
 if a.action=='list':print(json.dumps(dict(profiles=names,options=OPTIONS,ranges=LIMITS,colors=COLORS),indent=2));return
 if not a.profile and a.actor not in names:p.error('Perfil desconocido')
 if not isinstance(a.set,dict):p.error('--set debe ser un objeto JSON')
 d=validate({**json.loads((a.profile or DIR/(a.actor+'.json')).read_text()),**a.set})
 if a.action=='create':
  with a.out.open('x') as o:json.dump(d,o,indent=2,ensure_ascii=False)
  return
 model=Profile(d)
 frames=range(*map(int,a.frames.split(':'))) if ':' in a.frames else list(map(int,a.frames.split(',')))
 if not frames or min(frames)<0 or max(frames)>99999 or not .0<=a.gain<=1.35 or not 90<=a.width<=2160 or not 1<=a.spp<=512 or not 1<=a.threads<=32:p.error('Parámetros fuera de rango')
 seq=json.loads(a.clip.read_text()) if a.clip else None
 out=a.out.resolve();out.mkdir(exist_ok=True,parents=True)
 with tempfile.TemporaryDirectory() as td:
  os.chdir(td);performer.mouth_texture()
  if a.atmosphere:
   sys.path.insert(0,str(root/'air'))
   import volume
   settings=volume.controls(a.atmosphere,a.air_set)
  failed=False
  for i in frames:
   report=frame(model,i,a.camera,a.width,a.spp,a.threads,out/f'{i:03d}',a.action=='check' or bool(a.atmosphere),a.gain,seq,not a.no_torch)
   if a.atmosphere:
    volume.bake(Path('actor.pipe').read_text(),Path(td)/'bundle',settings['wet']>0)
    volume.render(Path(td)/'bundle',out/f'{i:03d}.png',i,settings,a.threads)
    report['air']=settings
    (out/f'{i:03d}.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
   failed|=bool(report['alerts'])
  if failed:sys.exit(2)
if __name__=='__main__':main()
