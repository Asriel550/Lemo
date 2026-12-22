"""Render an ordered sequence, or regrade an explicit existing plate directory."""
import argparse,json,sys,subprocess as sp,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'air'))
import scene,volume,sequence
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--out',type=Path,required=True)
 p.add_argument('--frames',help='0:132 or 6,50,79,110')
 p.add_argument('--actor',choices=sorted(x.stem for x in scene.L.DIR.glob('*.json')))
 p.add_argument('--preset',choices=list(volume.PRESETS),default='night')
 p.add_argument('--set',type=json.loads,default={})
 p.add_argument('--width',type=int);p.add_argument('--spp',type=int)
 p.add_argument('--threads',type=int,default=4)
 p.add_argument('--from-plates',type=Path,help='Read-only directory containing one bundle per frame')
 a=p.parse_args()
 frames=a.frames or '0:132'
 idx=list(range(*map(int,frames.split(':')))) if ':' in frames else list(map(int,frames.split(',')))
 if not idx or min(idx)<0 or max(idx)>131 or len(idx)!=len(set(idx)):p.error('Índices únicos entre 0 y 131')
 if a.from_plates and any(x is not None for x in (a.actor,a.width,a.spp)):p.error('Las bases ya fijan personaje y cámara')
 w=324 if a.width is None else a.width
 spp=5 if a.spp is None else a.spp
 if not 90<=w<=2160 or not 1<=spp<=512 or not 1<=a.threads<=32:p.error('Ajustes fuera de rango')
 settings=volume.controls(a.preset,a.set)
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
 bases=a.from_plates.resolve() if a.from_plates else out/'plates'
 if not a.from_plates:
  def design(i,w,n,t):return scene.design(i,w,n,t,a.actor or 'irene')
  sequence.frames_cached(idx,bases,design,scene.L.performer.mouth_texture,w,spp,a.threads)
 dest=out/'beauty';dest.mkdir()
 with sp.Popen([root/'bin/airpass','--stream'],stdin=sp.PIPE,stdout=sp.PIPE) as worker:
  for i in idx:
   b=bases/f'{i:03d}'
   volume.render(b,dest/f'{i:03d}.png',i,settings,a.threads,worker=worker)
   print('OK',i,flush=True)
  worker.stdin.close()
  if worker.wait():raise RuntimeError('Air worker stopped')
 (out/'take.json').write_text(json.dumps(dict(frames=idx,preset=a.preset,settings=settings,actor=(a.actor or 'irene') if not a.from_plates else None,source=str(a.from_plates) if a.from_plates else 'plates'),indent=2))
if __name__=='__main__':main()
