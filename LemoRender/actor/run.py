#!/usr/bin/env python3
import argparse,json,sys,tempfile,os,re,subprocess as sp
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root/'demo/model'))
import movie,geo,performer
from geo import *
from cues import *
from director import diagnose
def camera(i,shot):
 t=i/16
 if shot=='auto':
  shot='pasillo' if i<61 else ('cuerpo' if i<107 else 'rostro')
 if shot=='pasillo' and i<34:return (.12+.022*t,-3.26+.465*t,1.15+.127*t),(-.085,0,1.1+.123*t),46-1.1*t,0
 if shot=='pasillo':
  v=(min(i,60)-34)/16
  return (.14-.29*v,-1.021+.13*v,1.60+.045*v),(-.296-.053*v,-.029,1.618+.035*v),32,.004
 if shot=='cuerpo':return (.23,-2.76,1.32),(-.31,-.05,.956),44,0
 if shot=='medio':return (.26,-1.73,1.51),(-.30,-.09,1.36),39,.001
 return (.086,-.852,1.672),(-.318,-.042,1.66),25,.001
def shoot(i,seq,shot,w,spp,stem,original,fast,threads):
 lines.clear();meshes.clear()
 t=i/16 if shot in ('pasillo','auto') and i<61 else 2.125
 j=t*16
 close=movie.ease((t-2.75)/.72)
 twist=10-16*close+1.4*sin(t*2.45);angle=33+4*sin(t*2)-81*close
 movie.hall(t,.035 if j in [27,28,30] else 1)
 (movie.simple if shot in ('auto','pasillo') and i<61 else movie.visitor)(.28,5.83,.49-.81*movie.ease((t-1.02)/.85))
 if original:
  movie.body(-.315,0,twist,angle,4-10*movie.ease((t-2.62)/.13),max(0,1-abs(j-47)/1.65),t)
  report={}
 else:
  c,e,eyes,blink=at(seq,i)
  report=performer.perform(-.315,0,twist,angle,eyes,blink,t,c,e)
  report.update(channels=c,face=e,eyes=eyes,blink=blink)
 eye,aim,fov,ap=camera(i,shot)
 lines.extend(['camera('+p(eye)+','+p(aim)+',fov='+f(fov)+',aperture='+f(ap)+',focus='+f(dist(eye,aim))+')',f'render(size=({w},{w*16//9}),spp={spp},bounces=2,threads={threads},ground=false,bloom=.22,lens=.19)'])
 src='\n'.join(lines)
 Path('actor.pipe').write_text(src)
 cmd=[str((Path(os.environ['BOB_ORIGINAL']).resolve() if original else root/'bin/lemo-render')),'eval']
 if not original:cmd+=['--json','--visibility']
 if not fast:cmd+=['--render',str(stem)+'.png']
 result=sp.run(cmd+['actor.pipe'],stdout=sp.PIPE)
 if result.returncode:raise ValueError(result.stdout.decode()[:450])
 if original:return
 parts=json.loads(result.stdout)['visibility']['parts']
 pixels={};boxes={}
 for name,file in re.findall(r'^(\w+) = load\("([^"]+).obj"',src,re.M):
  key=next((k for k in ['faceiris','facewhite','faceinside','face','handL','handR','legs','upper','sleeve','mask','coat'] if file.startswith(k)),None)
  if key:
   pixels[key]=pixels.get(key,0)+parts[name]['visible_pixels']
   bb=parts[name]["visible_bbox_px"]
   if bb:
    x,y,r,b=boxes.get(key,bb)
    boxes[key]=[min(x,bb[0]),min(y,bb[1]),max(r,bb[2]),max(b,bb[3])]
 report['boxes']=boxes
 report['edge']=[k for k,(x,y,r,b) in boxes.items() if x==0 or y==0 or r>=w or b>=w*16//9]
 report.update(frame=i,pixels=pixels,alerts=[])
 if report["error_mm"]>.001:report['alerts'].append("longitud")
 if sum(pixels.get(k,0) for k in ['face','faceiris','facewhite'])<w*w*.002:report['alerts'].append("rostro fuera de cuadro")
 Path(str(stem)+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
 return report
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--list',action='store_true');p.add_argument('--clip',type=Path,default=here/'toma.json')
 p.add_argument('--frames',default='81');p.add_argument('--camera',choices=['auto','pasillo','cuerpo','medio','rostro'],default='auto')
 p.add_argument('--out',type=Path,default=Path('frames'));p.add_argument('--width',type=int,default=324);p.add_argument('--spp',type=int,default=5)
 p.add_argument('--original',action='store_true');p.add_argument('--check',action='store_true');p.add_argument('--threads',type=int,default=4)
 p.add_argument('--require',action='append',default=[],help="Minimum visible pixels, e.g. handL=80")
 p.add_argument('--select',action='store_true',help='Choose a single camera using --require')
 a=p.parse_args()
 if a.original:
  bob=Path(os.environ.get('BOB_ORIGINAL','')).resolve()
  if not bob.is_file() or not os.access(bob,os.X_OK):p.error('--original requiere BOB_ORIGINAL con la ruta del ejecutable de Bob 1.0.2')
  os.environ['BOB_ORIGINAL']=str(bob)
 minima={}
 for requirement in a.require:
  k,sep,n=requirement.partition("=")
  if k not in ('handR','handL','face','faceiris','facewhite','faceinside','mask','legs','coat','upper','sleeve') or not n.isdigit() or not sep:p.error("Ejemplo: --require handL=80")
  minima[k]=int(n)
 if a.original and minima:p.error("Usa --require sin --original")
 if a.list:print(json.dumps(dict(poses=list(POSES),expressions=list(FACES),controls=BASE),indent=2));return
 if a.original and a.check:p.error('El control de visibilidad requiere Lemo 0.2')
 seq=json.loads(a.clip.read_text());check(seq)
 out=a.out.resolve();out.mkdir(exist_ok=True,parents=True)
 frames=list(range(*map(int,a.frames.split(':')))) if ':' in a.frames else list(map(int,a.frames.split(',')))
 if not frames or min(frames)<0 or max(frames)>100000 or not 72<=a.width<=2160 or not 1<=a.spp<=1024:p.error('Rango incorrecto')
 if a.select:
  from framing import choose
  if a.camera!='auto' or a.original or not minima:p.error('--select requiere --require y cámara automática')
  camera_args=[v for v in sys.argv[1:] if v!='--select']
  a.camera=choose(camera_args,frames,out,minima)
  if a.camera is None:sys.exit(2)
  if a.check:return
 with tempfile.TemporaryDirectory() as td:
  os.chdir(td)
  performer.mouth_texture()
  rejected=False
  for i in frames:
   r=shoot(i,seq,a.camera,a.width,a.spp,out/('%03d'%i),a.original,a.check,a.threads)
   if r:
    summary=diagnose(r,a.width,minima)
    print(json.dumps(summary,separators=(',',':')),flush=True)
    rejected|=not summary["ok"]
  if rejected:sys.exit(2)
if __name__=='__main__':main()
