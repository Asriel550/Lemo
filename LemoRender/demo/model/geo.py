from math import *
import numpy as np
import sys,random,subprocess as sp,os
from pathlib import Path
def f(x):return str(round(float(x),5))
def p(a):return '('+','.join(map(f,a))+')'
def plist(v):return '['+','.join(map(p,v))+']'
pal={'nogal':'#8a4328','miel':'#d38445','fondo':'#29525b','verde':'#108684','tur':'#53bfb0','pino':'#214c48','azul':'#046adc','rojo':'#ea231b','luz':'#fff4b7','piel':'#ed9d65','sombra':'#bf5c35','hoja':'#f7c264','barro':'#b53f25','vino':'#801e24','gris':'#344360','negro':'#151328','noche':'#132438','marfil':'#ffe7af','oro':'#ffb540','metal':'#aec7d8','canela':'#622f25','pelo':'#3a1c23','cobre':'#b5633b','blanco':'#fff8e8'}
mats={}
for key,c in pal.items():
 a=''
 if key in ['nogal','miel','canela','fondo','verde','vino','marfil']:
  a=',shader="noise",color2="'+dict(nogal='#49232a',miel='#a85832',canela='#371e26',fondo='#183346',verde='#046469',vino='#49172a',marfil='#d79b63')[key]+'",scale=36,roughness=.55'
 if key in ['oro','metal','cobre']:a=',metallic=.52,roughness=.26,wear=.12'
 if key in ['rojo','azul']:a=',roughness=.105,metallic=.18,clearcoat=1,emissive="'+c+'",emission=.16'
 if key=='luz':a=',emissive="#ffbb53",emission=4'
 mats[key]='mat("'+key+'",color="'+c+'"'+a+')'
def emit(shape,mat):
 lines.append('m'+str(len(lines))+' = '+shape+' | '+mats.get(mat,mat))
def box(pt,size,m,rot=None,bev=0):
 emit('box'+p(size)+(' | bevel(all,'+f(bev)+')' if bev else '')+(' | rot'+p(rot) if rot else '')+' | move'+p(pt),m)
def ball(pt,scale,m,rot=None,n=1):
 emit('icosphere(1,'+str(n)+') | scale'+p(scale)+(' | rot'+p(rot) if rot else '')+' | move'+p(pt),m)
def cyl(pt,r,h,m,n=12,rot=None,r2=None):
 emit(('cyl('+f(r) if r2==None else 'cone('+f(r)+','+f(r2))+','+f(h)+',segs='+str(n)+',at='+p(pt)+(',rot='+p(rot) if rot else '')+')',m)
def tube(pts,r,m):
 emit('tube('+plist(pts)+',r='+(str(r) if type(r)==list else f(r))+',segs=8)',m)
def ring(pt,r,w,m,rot=None):
 emit('torus('+f(r)+','+f(w)+',segs=28,rings=6,at='+p(pt)+(',rot='+p(rot) if rot else '')+')',m)
lines=[]
def mat(k,col,other=None,s=25,r=.64,met=0,gl=0,extra=''):
 a=f'color="#{col}",roughness={r},metallic={met}'
 if other:a+=f',shader="noise",scale={s},color2="#{other}"'
 if gl:a+=f',emissive="#{col}",emission={gl}'
 mats[k]=f'mat("p{k}",'+a+extra+')'
def light(at,look,col,pw,sz,kind='area',args=''):
 lines.append(f'light("{kind}",at={p(at)},look={p(look)},color="#{col}",power={pw},size={sz}{args})')
def pick(k):return mats.get(k,k)
def rotz(a):
 a=radians(a)
 return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
meshes={}
def tri(m,a,b,c):
 meshes.setdefault(m,[]).append([a,b,c])
def grid(m,rows,close=False,rev=False):
 for A,B in zip(rows,rows[1:]):
  for i in range(0 if close else 1,len(A)):
   a,b,c,d=A[i-1],A[i],B[i],B[i-1]
   if rev:b,d=d,b
   tri(m,a,b,c);tri(m,c,d,a)
def loft(m,spec,n=12):
 rows=[[(x+w*sin(2*pi*i/n),y-d*cos(2*pi*i/n),z) for i in range(n)] for x,y,z,w,d in spec]
 grid(m,rows,True)
 for row in [rows[0][::-1],rows[-1]]:
  for a,b in zip(row[1:],row[2:]):tri(m,row[0],a,b)
def save(name,T,angle=0,tilt=0,nod=0):
 ax=radians(nod)
 R=rotz(angle)@np.array([[1,0,0],[0,cos(ax),-sin(ax)],[0,sin(ax),cos(ax)]])@np.array([[cos(tilt),0,sin(tilt)],[0,1,0],[-sin(tilt),0,cos(tilt)]])
 for k,tris in meshes.items():
  path=name+k+'.obj'
  v=np.array(tris).reshape(-1,3)@R.T*.001+T
  with open(path,'w') as out:
   out.writelines('v %.7f %.7f %.7f\n'%tuple(pt) for pt in v)
   out.writelines('f %d %d %d\n'%(j,j+1,j+2) for j in range(1,len(v)+1,3))
  emit('load("'+path+'") | flat()',k)
 meshes.clear()
def strand(m,points,widths,normal=(0,-1,0),depth=.48,n=6):
 a=np.array(points);rows=[]
 for pt,d,w in zip(a,np.gradient(a,axis=0),widths):
  d=d/np.linalg.norm(d)
  h=np.cross(normal,d);h=h/np.linalg.norm(h)
  k=np.cross(d,h)
  rows.append([pt+w*(cos(i*2*pi/n)*h+sin(i*2*pi/n)*depth*k) for i in range(n)])
 grid(m,rows,True)
