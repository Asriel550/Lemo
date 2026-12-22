"""Export camera-aligned colour, range, part IDs, scene mesh and planar reflection."""
import os,sys,re,subprocess as sp,tempfile,json,math
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
CORE=root/'bin/lemo-render'
num=r'[-+\d.eE]+'
def triple(k):return r'\(\s*('+num+r')\s*,\s*('+num+r')\s*,\s*('+num+r')\s*\)'
def camera(s):
 m=re.search(r'(?m)^camera\(\s*'+triple(0)+r'\s*,\s*'+triple(0)+r'.*?fov=('+num+r')',s)
 if not m:raise ValueError('Se necesita una cámara de perspectiva con posición, objetivo y fov explícitos')
 return list(map(float,m.groups()))
def fields(src):
 props={}
 for q in src.splitlines():
  m=re.search(r'^(\w+)\s*=.*?mat\("([^"]+)"',q)
  if m:props[m[1]]=m[2]
 return props
def reflect(src,cam,height,mirror_names,samples):
 # Exact plane reflection about world-space z=height. The vertical flip is done on read.
 q=[]
 for ln in src.splitlines():
  if ln.partition(' ')[0] in mirror_names:continue
  if ln.startswith('camera('):
   m=cam.copy()
   for i in [2,5]:m[i]=2*height-m[i]
   ln='camera((%g,%g,%g),(%g,%g,%g),fov=%g)'%tuple(m)
  if ln.startswith('render('):
   ln=re.sub(r'spp=\d+',f'spp={samples}',ln)
  q.append(ln)
 return '\n'.join(q)
def bake(s,out,mirror=True,plane=0,rspp=3):
 out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
 cam=camera(s)
 Path('shot.pipe').write_text(s)
 cmd=[CORE,'eval','--scene','--layers',out/'g','--render',out/'raw.png','--out',out/'scene.obj','shot.pipe']
 r=sp.run(cmd,stdout=sp.PIPE)
 if r.returncode:raise ValueError(r.stdout[:460])
 x=json.loads(r.stdout)['visibility']
 mats=fields(s)
 ids={n:[o['id'],mats.get(n,'')] for n,o in x['parts'].items()}
 # Hall tiles, their backing and plinths below the optical plane.
 names=[n for n,(idx,k) in ids.items() if k in ['pfloor','pink','wetfloor']]
 if 'm1 = box(3.0,15.0,0.11)' in s:names.append('m1')
 wet=bool(mirror and any(x['parts'][n]['visible_pixels'] for n in names))
 if wet:
  Path('mirror.pipe').write_text(reflect(s,cam,plane,names,rspp))
  sp.run([CORE,'eval','--render',out/'mirror.png','mirror.pipe'],stdout=sp.DEVNULL,check=True)
 if not wet and (out/'mirror.png').exists():(out/'mirror.png').unlink()
 (out/'shot.txt').write_text(s)
 (out/'camera.json').write_text(json.dumps(dict(cam=cam,parts=ids,wet=wet,plane=plane)))
