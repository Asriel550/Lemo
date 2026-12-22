"""Bridge from the Rattle render bundle to the native participating-media pass."""
from plates import *
PRESETS={
 'subtle':dict(density=.028,ground=.105,mist=.29,shafts=.47,torch=.66,dust=.38,dirt=.58,wet=.38,grain=.011,bloom=.27,grade=.31),
 'night':dict(density=.053,ground=.225,mist=.36,shafts=.85,torch=.95,dust=.76,dirt=.84,wet=.73,grain=.017,bloom=.54,grade=.71),
 'deep':dict(density=.082,ground=.43,mist=.39,shafts=1.09,torch=1.29,dust=1.3,dirt=1.18,wet=1,grain=.022,bloom=.77,grade=1.)}
def controls(mode,mods=None):
 s=PRESETS[mode].copy()
 for key,val in (mods or {}).items():
  if key not in s or type(val) not in (int,float) or not 0<=val<=dict(density=.45,grain=.12,wet=1,grade=1).get(key,3):raise ValueError('Fuera de rango '+key)
  s[key]=val
 return s
def lightlist(src):
 for line in src.splitlines():
  if not line.startswith('light('):continue
  m=re.search(r'at='+triple(0)+r',look='+triple(0)+r',color="#(\w{6})",power=('+num+r')',line)
  if not m:continue
  vals=m.groups();pos=np.array(vals[:3],float);direction=np.array(vals[3:6],float)-pos
  col=(np.array(list(bytes.fromhex(vals[6])),float)/255.)**2
  power=float(vals[7]);x,y,z=pos
  if '"spot"' in line:
   angle=re.search(r'angle=('+num+')',line)
   yield [*pos,*direction,*col,(float(angle[1])*.5 if angle else 12),.23,power*.129,.043,4.3,1]
  elif z>2.49:
   yield [*pos,*direction,*col,30,.59,power*.102,.26,4,0]
  elif col[0]>.95 and col[1]<.06:
   yield [*pos,*direction,*col,73,.72,power*.122,.15,2.25,0]
  elif y>9:
   yield [*pos,*direction,*col,34,.62,power*.103,.61,8,0]
  elif abs(x)>.8 and power>9:
   yield [*pos,*direction,*col,31,.43,power*.169,.2,3.45,0]
  elif power>0:
   yield [*pos,*direction,*col,62,.66,power*.024,.36,1.62,0]
def render(bundle,path,idx,settings,threads=4,steps=80,seed=304,fps=16,extra=None,worker=None):
 b=Path(bundle)
 d=json.loads((b/'camera.json').read_text())
 src=(b/'shot.txt').read_text()
 def read(name):return np.array(Image.open(b/name).convert('RGB'))
 raw=read('raw.png');h,w=raw.shape[:2];ids=read('g.id.png').astype(np.uint32)
 if all(v==0 for v in settings.values()):
  import shutil
  shutil.copyfile(b/'raw.png',path);return
 ids=ids[:,:,0]*65536+ids[:,:,1]*256+ids[:,:,2]
 lut=np.zeros(int(ids.max())+1,dtype=np.uint8)
 for k,(i,mat) in d['parts'].items():
  if i<len(lut):
   lut[i]=1 if mat in ('pfloor','pink','wetfloor') else 2 if mat in ('pwall','ppaint','plaster') else 3 if mat in ('pdoor','pframe','wood') else 0
 if settings['wet'] and not d['wet'] and np.any(lut[ids]==1):
  raise ValueError('Reflejo ausente')
 rr=read('mirror.png')[::-1] if d['wet'] else raw
 data=np.dstack((raw,rr,read('g.depth.png'),lut[ids]))
 if not (1<=threads<=32 and 16<=steps<=360 and 0<=idx<1000000 and fps>0):raise ValueError('Parámetros inválidos')
 params=[w,h,idx,threads,steps,seed,idx/fps,*[settings[k] for k in PRESETS['deep']],d.get('plane',0),*d['cam']]
 lights=list(lightlist(src)) if extra is None else extra
 with tempfile.NamedTemporaryFile('w') as f:
  for row in [params]+lights:f.write(' '.join(map(str,row))+'\n')
  f.flush()
  if worker is None:
   result=sp.run([root/'bin/airpass',f.name,b/'scene.obj'],input=data.tobytes(),stdout=sp.PIPE,check=True).stdout
  else:
   obj=str(b/'scene.obj')
   if '\n' in obj:raise ValueError('Salto de línea en la ruta')
   worker.stdin.write((f.name+'\n'+obj+'\n'+str(d.get('static_parts',0))+'\n').encode())
   worker.stdin.write(data.tobytes());worker.stdin.flush()
   result=worker.stdout.read(w*h*3)
  if len(result)!=w*h*3:raise RuntimeError('Output size')
  Image.frombytes('RGB',(w,h),result).save(path,compress_level=2)
def batch(folder,seq,mode,path):
 with sp.Popen([root/'bin/airpass','--stream'],stdin=sp.PIPE,stdout=sp.PIPE) as worker:
  for i in seq:
   render(Path(folder)/f'{i:03d}',path/f'{i:03d}.png',i,controls(mode),worker=worker)
   print(i,flush=True)
  worker.stdin.close()
  if worker.wait():raise RuntimeError('Air worker stopped')
if __name__=='__main__':
 folder,which,mode,out=sys.argv[1:5];path=Path(out);path.mkdir(parents=True,exist_ok=True)
 seq=range(*map(int,which.split(':'))) if ':' in which else map(int,which.split(','))
 batch(folder,seq,mode,path)
