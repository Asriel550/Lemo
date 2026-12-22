"""Metric joints, XYZ degrees. Child-local transforms are applied before parents."""
from geo import *
import geo
from dataclasses import dataclass
def euler(r):
 x,y,z=map(radians,r)
 return rotz(degrees(z))@np.array([[cos(y),0,sin(y)],[0,1,0],[-sin(y),0,cos(y)]])@np.array([[1,0,0],[0,cos(x),-sin(x)],[0,sin(x),cos(x)]])
@dataclass
class Joint:
 name:str
 pivot:tuple
 angle:tuple
 lo:tuple
 hi:tuple
 def __post_init__(self):
  if not all(isfinite(v) and a<=v<=b for v,a,b in zip(self.angle,self.lo,self.hi)):raise ValueError(self.name+" fuera de límites")
  self.R=euler(self.angle)
 def apply(self,x):return self.R@(np.array(x)-self.pivot)+self.pivot
 def pipe(self):
  return ' | joint('+','.join(map(p,[np.array(self.pivot)*.001,self.angle,self.lo,self.hi]))+')'
def transform(x,chain):
 for j in chain:x=j.apply(x)
 return x
def attach(name,chain,offset):
 """Save local geometry. The native engine articulates each rigid section."""
 begin=len(lines)
 save(name,(0,0,0))
 for i in range(begin,len(lines)):
  mesh,shader=lines[i].split(' | mat(',1)
  lines[i]=mesh+''.join(j.pipe() for j in chain)+' | move'+p(offset)+' | mat('+shader
def leg(s,drop,side):
 a=np.array([s*151,s*80,120.])
 k=np.array([s*126,s*36,464.])
 h=np.array([s*89,0,920.])
 end=h+[side,0,-drop]
 axis=end-a; d=np.linalg.norm(axis); axis/=d
 l1,l2=dist(k,a),dist(h,k)
 if d>l1+l2+1e-6:raise ValueError('La cadera excede el alcance de la pierna')
 u=(l1*l1-l2*l2+d*d)/(2*d)
 pole=np.array([s*0.14,-1.,0])
 pole-=axis*np.dot(axis,pole)
 knee=a+axis*u+sqrt(max(0,l1*l1-u*u))*pole/np.linalg.norm(pole)
 return a,knee,end,l1,l2
def mouth_texture():
 # Atlas of four registered lip interiors. Atlas is immutable across the take.
 n=128
 z,x=np.mgrid[0:1:64j,-1:1:128j]
 rng=np.random.default_rng(304)
 tiles=[]
 for teeth in (0,.09,.17,.27):
  tex=np.zeros((*x.shape,3))+[39,16,22]
  tex[z>.74+.34*x**2]=[103,43,44]
  if teeth:
   tex[z<teeth-.16*x*x+.013*np.cos(19*x)]=[190,151,119]
  tex*=np.clip(1-.62*x*x+.042*rng.normal(size=x.shape),.24,1.1)[:,:,None]
  tiles.append(tex)
 data=np.clip((np.vstack(tiles)/255)**2.2*255,0,255).astype('uint8')
 with open('mouth.hdr','wb') as out:
  out.write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y 256 +X 128\n')
  for row in data:
   out.write(bytes([2,2,0,128]))
   for plane in [*row.T,np.full(128,128,np.uint8)]:
    for chunk in np.split(plane,2):out.write(bytes([64])+chunk.tobytes())
def uv_mouth(xyz,tile):
 path=Path('faceinside.obj')
 vs=[q for q in path.read_text().splitlines() if q.startswith('v ')]
 with path.open('w') as o:
  o.write('\n'.join(vs)+'\n')
  for x,y,z in xyz:
   top=np.interp(abs(x),[0,7,16,24,29],[64,64,65,67,69])
   v=0 if z>=-top-.001 else 1
   o.write(f'vt {x/60+.5:.7f} {1-(tile+.018+.964*v)/4:.7f}\n')
  for j in range(1,len(xyz)+1,3):o.write('f '+' '.join(f'{i}/{i}' for i in (j,j+1,j+2))+'\n')
 for i,q in enumerate(lines):
  if 'faceinside.obj' in q:lines[i]=q.split(' | mat(')[0]+' | mat("boca",color="#ffffff",uv=true,texture="mouth.hdr",roughness=.74)'
