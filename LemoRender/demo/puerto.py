"""El muelle frente a casa. Distancias de escena en metros."""
from mundo import *
def camara(n):
 if n in ('costaa','anomala'):return ((-.051,-1.922,1.454),(.008,-.057,1.312),49.7)
 return ((.232,-1.509,1.503),(-.044,-.064,1.431),46.5)
def pintura():
 for k,a,b,rough,m,em in [
 ('cielo','183245','06101f',.7,0,.48),('mar','1d5376','072538',.16,.36,.18),
 ('rompiente','65a1b1','2f6491',.31,.26,.48),('pino','1c5357','072734',.83,.04,.05),
 ('cipres','28705e','0d363b',.72,0,.04),('arenisca','baa079','605455',.85,0,.06),
 ('caseta','303f54','102640',.54,.08,.11),('chapas','794331','371f2b',.45,.12,.07),
 ('liston','ae7050','5b3440',.62,0,.03),('tinta','293450','081732',.71,.04,.11),
 ('adoquin','334664','1c2841',.36,.2,.03),('bruma','42627a','233b64',.76,0,.35),
 ('rojo','9b2e29','861f2c',.54,.09,.10),('blanco','f2e3c2','baab8c',.58,.15,.17),
 ('broncep','bc824a','664632',.25,.56,.03),('plata','7698a8','39465a',.21,.63,.13),
 ('cabo','c2a580','8d633c',.91,0,.1),('vidrio','223c5a','315479',.25,.12,.28)]:
  mat(k,a,b,3 if k=='cielo' else 34,rough,m,em)
 for k,c,pw in [('ampolleta','ffcd76',4.),('hogar','ffad52',1.24),('luzfria','98d9ff',3.),('sombra','1f3151',.22),('bordeagua','3598a3',.75),('farolin','ffedba',8.),('navidad','ec3f26',2.9),('distante','ffc475',.91),('cobre','f99c52',.38)]:mat(k,c,gl=pw)
pintura()
def punto(m,x,y,z,r):ball((x,y,z),(r,r,r),m,n=1)
def guir(x1,y1,z1,x2,y2,z2,baja,n,r=.026):
 ps=[]
 for j in range(n+1):
  u=j/n;x=x1+(x2-x1)*u;y=y1+(y2-y1)*u;z=z1+(z2-z1)*u-4*baja*u*(1-u)
  ps.append((x,y,z))
  if j>0 and j<n:
   C('iron',x,y,z-r*.69,r*.43,r*1.05,n=6)
   punto(('ampolleta','ampolleta','luzfria','ampolleta','navidad','ampolleta')[j%6],x,y,z-1.91*r,r)
 tube(ps,.008,'iron')
def faro(x,y):
 for k in range(19):
  a=k*2.4
  O('adoquin',x+.866*cos(a),y+.557*sin(a),.023+random.random()*.105,.478,.37,.176+random.random()*.301)
 for j in range(6):
  h=.534
  cyl((x,y,.258+(j+.5)*h),.568-.046*j,h,('blanco','rojo')[j%2],20,None,.522-.046*j)
  if j%2==0:
   B('tinta',x,y-(.542-.046*j),.554+j*h,.122,.045,.254)
   B('hogar',x,y-(.57-.046*j),.554+j*h,.076,.021,.197)
 for z,r,m in [(3.389,.33,'blanco'),(3.473,.385,'tinta'),(3.527,.492,'rojo'),(3.598,.479,'blanco'),(3.688,.32,'tinta')]:
  C(m,x,y,z,r,.078,n=20)
 for i in range(16):
  a=i*pi/8
  C('tinta',x+.439*sin(a),y+.439*cos(a),3.76,.013,.285,n=7)
  if i%2==0:C('tinta',x+.283*sin(a),y+.283*cos(a),3.959,.021,.493,n=6)
 for h in (3.78,3.905):ring((x,y,h),.442,.016,'tinta')
 C('ampolleta',x,y,3.955,.238,.386)
 O('farolin',x,y-.235,3.957,.13,.12,.139)
 C('rojo',x,y,4.176,.348,.087)
 cyl((x,y,4.347),.408,.296,'rojo',20,None,.032)
 C('plata',x,y,4.583,.019,.23)
 punto('navidad',x,y,4.697,.027)
def casita(x,y,w,z,material,n=2):
 # Fachada con hastial, buhardilla, postigos y chimenea.
 B(material,x,y+.643,z*.5,w,1.294,z)
 for i in range(16):
  B('caseta' if i%3 else 'tinta',x-w*.5+w*(i+.5)/16,y-.01,z*.5,.014,.025,z)
 for k in range(16):
  B(material,x,y+.609,z+w*.013*(k*2+1),w*(16-k)/16,1.24,w*.028)
 for side in (-1,1):
  B('chapas',x+side*w*.27,y+.557,z+.19*w,w*.727,1.67,.104,(0,side*40,0))
  B('blanco',x+side*w*.27,y-.303,z+.19*w,w*.732,.071,.087,(0,side*40,0))
  for k in range(8):
   B('liston',x+side*w*.27,y-.22+.206*k,z+.19*w+.051,w*.707,.018,.022,(0,side*40,0))
  B('liston',x+side*(w*.5-.026),y-.068,z*.49,.083,.13,z)
 B('adoquin',x+.24*w,y+.74,z+.35*w,.221,.319,.994)
 B('caseta',x+.24*w,y+.74,z+.35*w+.5,.274,.36,.082)
 for k in range(n):
  h=z*(.26+.48*k)
  B('liston',x,y-.053,z*(.035+.48*k),w,.101,.107)
  for sign in (-1,1):
   xx=x+sign*w*.222
   B('oak',xx,y-.088,h,w*.283,.092,.662)
   B(random.choice(['hogar','hogar','distante','vidrio']),xx,y-.141,h,w*.235,.014,.566)
   B('arenisca',xx,y-.155,h,.027,.022,.581)
   for a in (-1,1):
    B('liston',xx,y-.157,h+a*.088,w*.247,.035,.026)
    B('chapas',xx+a*w*.174,y-.156,h,w*.072,.054,.581)
   B('blanco',xx,y-.18,h-.327,w*.322,.15,.062)
   B('cobre',xx,y-.26,h+.228,w*.223,.038,.034)
 C('liston',x,y-.094,z+.137*w,.189,.061,(90,0,0))
 C('hogar',x,y-.135,z+.137*w,.151,.032,(90,0,0))
 for a in [-1,1]:B('oak',x,y-.173,z+.137*w,.025,.034,.333,(0,45*a,0))
 guir(x-.55*w,y-.299,z-.033,x+.55*w,y-.299,z-.033,.226,13,.019)
def abeto(x,y,h):
 C('wood',x,y,h*.4,h*.045,h*.8,n=8)
 for j in range(6):
  r=h*(.239-.034*j)
  z=h*(.109+j*.125)
  cyl((x,y,z+h*.137),r,h*.32,'pino' if j%2==0 else 'cipres',11,None,r*.17)
  for i in range(10):
   a=i*pi*.2+.93*j
   tube([(x+.264*r*sin(a),y+.264*r*cos(a),z+.121*h),(x+r*sin(a),y+r*cos(a),z-.024*h)],[.221*r,.004],'cipres' if i%2 else 'pino')
   if (i+j)%2==0:punto('ampolleta' if i%3 else 'navidad',x+r*.94*sin(a),y+r*.94*cos(a),z+.026*h,.012*h)
def linterna(x,y,z):
 C('tinta',x,y,z*.5,.042,z)
 for hh,r in [(0,.1),(.12,.082),(z-.206,.058),(z-.114,.053),(z-.032,.085),(z+.022,.132),(z+.336,.187)]:
  C('broncep',x,y,hh,r,.039,n=10)
 C('ampolleta',x,y,z+.185,.127,.291,n=8)
 for i in range(6):
  a=i*pi/3+.23
  tube([(x+.112*sin(a),y+.112*cos(a),z+.015),(x+.172*sin(a),y+.172*cos(a),z+.344)],.015,'tinta')
 cyl((x,y,z+.443),.219,.189,'tinta',8,None,.035)
 punto('broncep',x,y,z+.558,.042)
 L(x,y-.154,z+.211,x,y-.46,1.21,'ff9641',1.3,.33)
def paisaje(n):
 random.seed(103)
 B('cielo',0,17,4,47,.3,29)
 B('mar',0,9,-.133,27,17,.165)
 for j in range(51):
  x=random.uniform(-9,9)
  z=random.uniform(.34,1.776)
  B('bruma' if j%4 else 'caseta',x,14.53-1.82*random.random(),z*.47,.398,.62,z)
  for i in range(3):B('distante' if i%2 else 'vidrio',x+.149*(i-1),12.01,z*.64,.043,.05,.072)
 for j in range(135):
  x=random.uniform(-2,2.5);y=random.uniform(2.31,9)
  B('rompiente' if j%4 else 'cobre',x,y,-.036,random.uniform(.044,.402),.013,.013)
 faro(1.44,7.976)
 casita(-2.107,3.715,2.045,2.803,'caseta')
 casita(-1.313,5.781,1.473,2.164,'rojo')
 casita(2.335,4.281,1.787,2.305,'caseta')
 abeto(1.132,2.569,2.61)
 abeto(-.848,2.911,1.57)
 # Embarcadero
 for i in range(19):
  B('adoquin' if i%3 else 'caseta',0,-1.7+.214*i,.012,6,.208,.077)
 for k in range(-4,5):
  x=.654*k
  C('oak',x,1.645,.491,.064,.911,n=11)
  for j in range(3):ring((x,1.645,.755+.039*j),.067,.018,'cabo')
  tube([(x+u*.654,1.645,.805-.61*u*(1-u)) for u in np.linspace(0,1,13)],.018,'cabo')
 # Dos veleros entre el muelle y el faro
 for x,y,h in [(.665,3.429,2.132),(-1.02,5.113,2.016)]:
  B('caseta',x,y,.164,.895,.394,.189)
  B('blanco',x,y-.215,.236,.912,.023,.033)
  B('liston',x,y,.393,.467,.293,.315)
  for j in range(3):B('hogar',x+.139*(j-1),y-.157,.415,.095,.017,.093)
  C('cabo',x,y,h/2,.019,h)
  for s in (-1,1):tube([(x+s*.423,y,.273),(x,y,h)],.008,'plata')
  punto('navidad',x,y,h,.035)
  B('rojo',x+.093,y,h-.127,.172,.019,.082,(0,6,0))
 linterna(-.781,1.73,2.032)
 guir(-2.6,3.16,3.18,2.456,3.27,2.979,.783,26,.022)
 guir(-1.687,1.832,2.64,1.71,2.283,2.336,.421,18,.019)
 L(-2.684,1.133,4.696,0,4.3,1.7,'71bdeb',16.1,.87)
 L(2.81,.95,3.25,1.23,3.3,1.613,'6486c4',13.2,.92)
 L(-.441,5.69,4.794,1.41,7.967,2.742,'b6dbff',15.6,.81)
 L(-1.88,2.57,2.424,-1.66,3.7,1.69,'ef712b',4.03,.71)
 L(1.216,1.859,1.983,1.08,2.67,1.46,'ffb352',1.97,.622)
 return camara(n)
