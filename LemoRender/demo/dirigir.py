from vestuario import manga
from mundo import *
import sequence
def O(m,x,y,z,a,b,c):ball((x,y,z),(a,b,c),m,n=0 if m!='skin' else 1)
def split(s):
 a=s.splitlines()
 return '\n'.join(a[:sequence.locked]),'\n'.join(a[sequence.locked:])
sequence.split_scene=split
def fijo():sequence.locked=len(lines)
for k,col in [('fr','ff2130'),('fg','5afc89'),('fb','39bbff'),('fy','ffbb3e'),('br','ffd78a'),('ice','ceffff')]:mat(k,col,gl=3.6)
for k,co,dk in [('fir','206853','073437'),('fir2','237757','053036'),('rubi','cf2031','7c1025'),('nieve','fffbec','b6dbeb'),('gala','ffb643','fda72e'),('deep','082448','003357'),('azul','2b99ad','13436b'),('veta','da885a','722d22')]:
 mat(k,co,dk,36,.22 if k in ['rubi','gala'] else .53,.4 if k=='gala' else .06)
def bulb(x,y,z,k,r=.02):
 ball((x,y,z),(r,r,r*1.22),('fr','br','fb','fy','fg','br')[k%6],n=0)
def cadena(a,b,z,h,y,n=16,r=.019):
 pts=[(a+(b-a)*u,y,z-4*u*(1-u)*h) for u in np.linspace(0,1,n)]
 tube(pts,.006,'iron')
 for i,(x,y,z) in enumerate(pts):bulb(x,y,z-r,i,r)
camara={}
def pipe(name,i,w,samp,tot):
 lines.clear();meshes.clear();sequence.locked=0
 pos,aim,fo=escena(name,i/max(tot-1,1))
 camara[(name,i)]=getattr(sequence,'fondo',0)
 return '\n'.join(lines+['camera('+p(pos)+','+p(aim)+',fov='+f(fo)+')',f'render(size=({w},{w*16//9}),spp={samp},bounces=2,threads=4,ground=false,bloom=.085,lens=.029)'])
def batch(arg):
 name,ids,w,samp,tot=arg
 with tempfile.TemporaryDirectory() as td:
  d=Path(td)
  sequence.frames_cached(ids,d,lambda i,*_:pipe(name,i,w,samp,tot),lambda:None,w,samp,4)
  for i in ids:
   volume.render(d/f'{i:03}',D/'renders'/f'{name}{i:03}.png',i,volume.controls('night',dict(density=.012,grade=.19,dirt=.009,grain=.001,wet=0,bloom=.22)),4,steps=25,fps=24)
   if name in ('anomala','fuera'):
    from optica import separar
    separar(d/f'{i:03}',D/'renders'/f'{name}{i:03}.png')
 return name,ids[-1]
mat('marfil2','fff0c5','edce9e',121,.73,.01,.11)
mat('bruja','343951','13101d',70,.37,.12)
mat('uña','111326','341426',103,.14,.25)
mat('vena','57637b',r=.21)
mat('vino2','c11729','750e18',28,.42,.03)
mat('hoja','297462','0f4635',36,.53,.19)
mat('lacrado','e3222d','a10920',74,.26,.2)
def escena(n,t):
 if n in ['costaa','costab']:
  from puerto import paisaje
  return paisaje(n)
 random.seed(518)

 if n=='anomala':
  from impermeable import actor
  return actor(n,t,fijo)
 if n=='escribe':return actriz(n,t)
 raise ValueError(n)
mat('lagrima','9fddff',r=.109,met=.33,gl=.215)
mat('noche','193766','071632',13,.43,.02,.14)
mat('crema','fff2df','ceaf82',45,.72,0,.03)
mat('tela','b35640','772024',141,.65)
def ventana(sec=0):
 B('noche',0,1.38,1.514,5,.085,4)
 for j in range(7):
  x=-1.34+j*.434
  B('deep',x,1.269,.847,.416,.057,.611+.284*sin(j))
  for b in range(3):
   for k in range(4):
    B(random.choice(['dim','night','night','far']),x+.074*(k-1.53),1.221,.81+.085*b,.039,.02,.061)
 fijo()
 for i in range(72):
  x=random.uniform(-1,1);z=.777+(random.uniform(0,1.453)-sec*random.uniform(1.,2.4))%1.453
  tube([(x,1.101,z),(x-.004,1.101,z-random.uniform(.012,.105))],.002,'far')
 for x in (-.936,-.206,.547,1.3):B('oak',x,1.05,1.476,.061,.114,1.929)
 for z in (.751,1.319,2.184):B('wood',0,1.054,z,3,.14,.061)
 cadena(-.841,1.123,1.969,.339,.886,18,.026)
 for s in [-1,1]:
  for j in range(5):C('knit',s*(.689+j*.073),.816+.04*cos(j*3),1.46,.066,2.13)
 B('wood',0,.938,.737,2.65,.357,.064)
mat('laton','b98741','70411c',88,.32,.54)
mat('barro','9c3e2c','602839',42,.28,.19)
mat('lomo','285478','1c325c',129,.79)
mat('pina','226249','112e28',83,.86)
mat('hojita','428368','174334',158,.79)
mat('melocoton','f6b88e','e0a781',110,.6)
mat('interior','fac77c',gl=.71)
mat('cristal','4e93c2',gl=.24)
def adorno(x,y,h):
 C('gold',x,y,h+.048,.008,.025)
 O('barro',x,y,h,.039,.039,.045)
 C('trina',x,y,h,.04,.005)
def rama(x,y,z,lado):
 for j in range(13):
  u=j/12
  for k in (-1,1):
   tube([(x+.022*lado*j,y,z),(x+.022*lado*j+.067*lado,y+.039*k,z+.012*sin(j)+.013*k)],[.0195,.001],'hojita' if (j+k)%3 else 'pina')
  if j%3==0:O('rubi',x+.022*lado*j,y-.034,z+.017,.012,.012,.012)
def estrella(x,y,z,r):
 for j in range(5):
  a=pi*j/2.5
  tube([(x,y,z),(x+r*sin(a),y,z+r*cos(a))],[r*.295,.001],'gala')
  tube([(x+r*sin(a),y-.004,z+r*cos(a)),(x+r*.38*sin(a+.628),y-.004,z+r*.38*cos(a+.628)),(x+r*sin(a+1.257),y-.004,z+r*cos(a+1.257))],.0018,'br')
def librero():
 for x in (-.936,-.206,.547,1.3):
  for s in (-1,1):B('laton',x+s*.027,.991,1.476,.004,.012,1.92)
 for z in (1.319,2.184):B('laton',0,.978,z-.025,3,.012,.005)
 B('oak',0,.84,1.114,2.03,.19,.056)
 B('wood',0,.835,1.149,2.08,.224,.021)
 for j in range(3):
  x=.52+.036*j;z=1.162+.052*j
  B(('lomo','barro','borde')[j],x,.791,z+.025,.324,.162,.05)
  B('pijama',x,.705,z+.025,.308,.006,.031)
  for k in [-1,1]:B('laton',x+k*.119,.699,z+.025,.01,.008,.031)
 C('barro',.506,.79,1.364,.056,.108)
 C('gold',.506,.79,1.413,.059,.011)
 for j in range(5):
  cyl((.506,.79,1.48+j*.055),.117-.017*j,.16,'hojita' if j%2 else 'pina',11,None,.009)
  for s in (-1,1):O('gala' if j%2 else 'rubi',.506+.013*(5-j)*s,.725,1.439+j*.055,.012,.012,.012)
 estrella(.506,.754,1.774,.032)
 # Faroles de los barcos al otro lado del cristal
 for k in range(15):
  x=-.95+k*.128
  z=1.202+.038*sin(k*5)
  B('deep',x,1.248,z,.137,.021,.183)
  if k%4==3:
   C('iron',x,1.211,1.36,.007,.339)
   O('light',x,1.209,1.543,.01,.009,.011)
   tube([(x-.086,1.198,1.255),(x,1.198,1.526),(x+.107,1.198,1.255)],.002,'tile')
  for q in (-1,0,1):B('interior' if (q+k)%4==1 else 'cristal',x+.036*q,1.229,z+.02,.016,.011,.028)
 for j in (-1,1):
  x=.75*j
  for i in range(4):
   tube([(x-.114,.824,1.292+.008*i),(x,.708,1.268+.008*i),(x+.145,.72,1.315+.008*i)],.006,'laton' if i%2 else 'gala')
 for x,h in [(-.39,1.816),(.324,1.956),(.95,1.752)]:
  tube([(x,.88,2.24),(x,.88,h)],.0017,'gold');estrella(x,.88,h,.053)
 rama(-.267,.736,1.195,1)
 C('crema',.108,.769,1.23,.035,.142);O('br',.108,.769,1.318,.01,.011,.026)
 # Motivo bordado en el mantel y taza con borde de latón
 for s in (-1,1):
  for j in range(2):B('pijama',s*(.291-j*.005),-.439,1.085,.0016,.43,.001)
 x=.308;y=-.359
 C('wood',x,y,1.089,.083,.009)
 C('barro',x,y,1.145,.053,.11)
 C('ink',x,y,1.201,.048,.003)
 ring((x,y,1.201),.051,.003,'gold')
 ring((x+.056,y,1.151),.033,.008,'barro',(90,0,0))
 for j in range(8):
  O('crema',x+.053*cos(pi*j/4),y+.053*sin(pi*j/4),1.146,.006,.006,.007)
 for j in range(4):
  x=-.252-.009*j
  B('pijama',x,-.624,1.089,.018,.028,.003,(0,0,-j*6))
def actriz(n,t):
 ventana(t*dict(escribe=3.5,leevoz=3.333,gira=2,niega=4.85,llora=4.1)[n])
 librero()
 sequence.fondo=len(lines)
 for j in range(9):B('wood' if j%3 else 'veta',0,-.098-j*.101,1.047,1.92,.10,.056)
 B('knit',-.016,-.439,1.08,.612,.446,.008)
 # Farol junto al cuaderno
 x=-.365;y=-.425
 C('gold',x,y,1.092,.082,.033);C('crema',x,y,1.162,.05,.126);O('br',x,y,1.245,.01,.01,.028)
 O('fir',x,y,1.097,.13,.093,.021)
 for i in range(7):O('rubi',x+.087*cos(i),y+.06*sin(i),1.123,.013,.013,.014)
 sec=t*dict(escribe=3.5,leevoz=3.333,gira=2,niega=4.85,llora=4.1)[n]
 def su(a,b):return S(sec,a,b)
 def blink(*pausas):return max(G(sec,c,.066) for c in pausas)
 a=dict(lift=.003*sin(4*sec),giro=-8,roll=-.018,nod=16,ceja=6,mira=-.65,lado=-1,abre=1.4,curva=-2,ojo=.76)
 if n=='escribe':
  q=su(2.1,2.6)
  a.update(giro=-5+8*t,roll=-.066,nod=22+2*sin(sec*2)-2*q,mira=-.93,lado=-3+6*t,ceja=4+3*q,curva=-2.4,abre=1+.4*q,ojo=.698-.67*blink(.58,2.48))
 a['seg']=sec
 a['ojo']=max(.032,a['ojo']*.952)
 a['mira']=max(a["mira"],-.3)
 from rostro import cara
 cara(a)
 def brazo(s,mano):manga(s,mano,sec,n=='escribe')
 if n=='escribe':
  B('marfil2',-.027,-.397,1.087,.251,.338,.005)
  for i in range(6):B('veta',-.026,-.263-i*.022,1.09,.211,.0008,.0008)
  d=su(.046,1.573)*.048+su(1.84,2.37)*.024
  px=-.054+d+.003*sin(34*sec);py=-.363+.004*sin(28*sec)
  pz=1.091+.011*G(sec,1.68,.073)+.021*su(2.44,2.735)
  for i in range(53):
   if i*.0013<d:
    B('ink',-.054+i*.0013,-.363+.001*sin(i),1.091,.0013,.0023+.003*abs(sin(i*3.63)),.0005)
  brazo(-1,(-.166,-.314,1.119))
  for j in range(4):
   xx=-.155+j*.016;yy=-.376-.009*sin(.97*j)
   tube([(-.181+j*.016,-.331,1.11),(xx-.011,yy+.019,1.106),(xx,yy,1.102)],[.0102,.009,.007],'skin')
   O('skin',xx,yy,1.102,.007,.007,.008)
   O('melocoton',xx-.002,yy+.003,1.109,.005,.006,.0017)
  tube([(-.146,-.326,1.122),(-.126,-.317,1.113),(-.109,-.319,1.102)],[.015,.012,.009],'skin')
  O('skin',-.109,-.319,1.102,.009,.009,.01)
  brazo(1,(px+.077,py+.028,pz+.035))
  for j in range(4):
   z=pz+.060-.014*j
   tube([(px+.074,py+.012,z),(px+.045,py-.009,z),(px+.026,py+.01,z-.003)],.0092,'skin')
   O('skin',px+.044,py-.009,z,.01,.01,.009)
  tube([(px+.064,py+.05,pz+.035),(px+.021,py+.035,pz+.044)],.014,'skin')
  tube([(px,py,pz),(px+.009,py+.005,pz+.014)],[.001,.006],'pijama')
  tube([(px+.009,py+.005,pz+.014),(px+.112,py+.072,pz+.166)],.0062,'rubi')
  O('gold',px+.112,py+.072,pz+.166,.006,.006,.006)
 # Fuentes amplias. Temperatura estable entre planos sucesivos.
 L(-.59,-.746,1.798,0,0,1.45,'ffbf86',2.7,.312)
 L(.614,-.428,1.834,0,0,1.492,'8ab4fd',.96,.31)
 L(.12,.493,1.915,0,0,1.54,'6bc4ff',3.95,.221)
 L(.189,.43,1.674,.5,.878,1.31,'ffb772',.72,.38)
 L(-.34,-.394,1.294,0,-.071,1.471,'ff9648',.43+.019*sin(17*sec),.27)
 L(-.041,-.93,1.46,.1,-.037,1.37,'f1dcee',.45,.466)
 if n=='escribe':return (-.497+.057*t,-1.169,1.629),(-.012,-.114,1.354),47
mat('edredon','407d83','204059',103,.86)
mat('pijama','ebc796','b28c69',132,.93)
mat('cereza','933131','510f1f',130,.87)
