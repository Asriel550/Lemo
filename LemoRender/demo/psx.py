from PIL import Image,ImageDraw,ImageFilter,ImageChops
from math import *
from functools import lru_cache as memo
import random,sys,numpy as np
from pathlib import Path
W,H=720,1280
WH=(W,H)
@memo(16)
def src(name,i=0):
 return Image.open(f'renders/{name}{i:03}.png').convert('RGB')
@memo(20)
def flare(side,col):
 g=Image.radial_gradient('L').resize((side,side)).point(lambda n:round(255*(1-min(n/184,1))**2.45))
 a=Image.new('RGB',(side,side),col);a.putalpha(g);return a
def shine(m,x,y,n,col):
 b=flare(n,col);j=int(x-n/2);k=int(y-n/2)
 b=Image.composite(b.convert('RGB'),Image.new('RGB',b.size),b.getchannel('A'))
 m.paste(ImageChops.screen(m.crop((j,k,j+n,k+n)),b),(j,k))
def camproj(cam):
 pos,aim,fov=cam;pos=np.array(pos);v=np.array(aim)-pos;v=v/np.linalg.norm(v)
 right=np.cross(v,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,v)
 f=640/tan(radians(fov)*.5)
 def pr(x,y,z):
  vec=np.array([x,y,z])-pos;d=vec@v
  return 360+f*(vec@right)/d,640-f*(vec@up)/d,d
 return pr,f
@memo(2)
def costa(n):
 # La placa de paisaje y el actor tienen idéntica cámara y plano focal.
 from puerto import camara
 pr,_=camproj(camara(n))
 placa=src('costaa' if n=='anomala' else 'costab').resize(WH,Image.Resampling.NEAREST)
 x,y,_=pr(-.781,1.73,2.217)
 shine(placa,x,y,320,'#bd6026')
 shine(placa,x,y,174,'#a46732')
 fx,fy,_=pr(1.44,7.976,3.955)
 shine(placa,fx,fy,203,'#988060')
 return placa,fx,fy
def muelle(n,k,t):
 placa,fx,fy=costa(n)
 m=placa.copy()
 # Haz rotativo sobre la bruma del puerto. El cuerpo lo ocluye.
 angulo=(t-12.8)*1.19
 vis=max(0,cos(angulo))**7
 delta=-980*sin(angulo)
 haz=Image.new('RGB',(W,418));dib=ImageDraw.Draw(haz)
 punta=fy+28*abs(sin(angulo))
 ancho=88*(.48+.52*abs(sin(angulo)))
 dib.polygon([(fx,fy-8),(fx+delta,punta-ancho),(fx+delta,punta+ancho),(fx,fy+8)],(22,26,31))
 haz=haz.filter(ImageFilter.GaussianBlur(17))
 m.paste(ImageChops.screen(m.crop((0,0,W,418)),haz),(0,0))
 shine(m,fx,fy,315+int(230*vis),(int(42+95*vis),int(33+94*vis),int(32+66*vis)))
 for capa in (0,1):
  if capa:
   with Image.open(f'renders/{n}{k:03d}.png') as raw:
    actor=raw.convert('RGBA').resize(WH,Image.Resampling.NEAREST)
   m.paste(actor,(0,0),actor)
  d=ImageDraw.Draw(m,'RGBA')
  r=random.Random(125+capa)
  for j in range(164 if not capa else 35):
   vel=r.uniform(730,1430)*(1+.75*capa)
   y=(r.randrange(1430)+t*vel)%1430-85
   x=(r.randrange(880)-t*vel*.163)%880-80
   largo=vel*.018
   alpha=r.randint(31,76) if not capa else r.randint(19,39)
   d.line((x,y,x-largo*.163,y+largo),(175,216,255,alpha),2+capa)
 return m
# Color a 5 bits por canal, tramado 4x4 en coordenadas de la consola.
bayer=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],np.float32)
umbral=(np.tile(bayer,(160,90))[:,:,None]-7.5)*.043
v,u=np.mgrid[-1:1:640j,-1:1:360j].astype('f')
vidrio=np.clip(1.055-.094*(u**2+.78*v**2)**1.56,.72,1.025)[:,:,None]

def finish(frame, exterior=False):
 """RGB vertical 9:16 a 720 × 1280 con tramado fijo y paleta de 5 bits."""
 if frame.width*16!=frame.height*9:raise ValueError('Se requiere imagen 9:16')
 base=frame.convert('RGB').resize((360,640),Image.Resampling.BOX)
 a=np.asarray(base,dtype='f')/255
 mask=np.clip((a.max(-1)-.75)*3.76,0,1)[:,:,None]
 bloom=np.asarray(Image.fromarray(np.uint8(mask*a*255)).filter(ImageFilter.GaussianBlur(6)),dtype='f')/255
 # Contraste local, distancia azul y brillo en las luces prácticas.
 a=(a-.05)*1.088
 a=vidrio*(a+.31*bloom)
 if exterior:a=a*[.94,.985,1.05]+[.031,.05,.087]
 else:a=a*[1.005,1.006,.985]+[.042,.044,.073]
 a=.88*a+.12*np.mean(a,axis=2,keepdims=True)
 a=np.clip(np.round(31*a+umbral),0,31)
 return Image.fromarray(np.uint8(np.round(255*a/31))).resize((720,1280),Image.Resampling.NEAREST)

def render(preview=False):
 from dirigir import batch
 from concurrent.futures import ProcessPoolExecutor
 Path('renders').mkdir()
 Path('montaje').mkdir()
 batch(('costaa',[0],360,9,1))
 for name,total,spp in [('anomala',54,6),('escribe',84,7)]:
  ids=[total//2] if preview else list(range(total))
  jobs=[(name,ids[j:j+7],360,spp,total) for j in range(0,len(ids),7)]
  with ProcessPoolExecutor(2) as pool:
   for result in pool.map(batch,jobs):print(result,flush=True)
  for i in ids:
   outside=name=='anomala'
   frame=muelle(name,i,(279+i)/24) if outside else src(name,i)
   dest=name if preview else f'{i if outside else 54+i:03d}'
   finish(frame,outside).save(f'montaje/{dest}.png',compress_level=1)

if __name__=='__main__':
 render('--preview' in sys.argv)
