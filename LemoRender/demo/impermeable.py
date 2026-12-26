"""Impermeable encerado. Paños, costuras, broches, ajuste de capucha y agua."""
from mundo import *
from puerto import camara
def orb(m,c,r,*_):loft(m,[(c[0],c[1],c[2]+r[2]*z,max(.01,r[0]*w),max(.01,r[1]*w)) for z,w in [(-1,.14),(0,1),(1,.14)]],6)
def loop(m,x,y,z,a,b,r):rope(m,[(x+a*cos(t),y,z+b*sin(t)) for t in np.linspace(0,2*pi,9)],r,n=3)

mat('encerado','ffb630','af5416',63,.65,.14)
mat('ceraLuz','ffd366','ce7315',43,.61,.09)
mat('ceraSombra','924016','58272a',74,.42,.21)
mat('costura','74421f','4f271c',46,.51)
mat('forro','2c2830','141422',96,.87)
mat('abismo','060512','01030a',71,1)
mat('reflector','e6dfca','8a8784',87,.22,.44,.27)
mat('hilo','faeab7',r=.58)
mat('grafito','222330','0a111a',61,.23,.25)
mat('aguaFria','90c4d9',r=.13,met=.8,gl=.19)
mat('acero','bdc6c7','6b778b',68,.24,.72)
mat('cuero','372b26','0b0c19',67,.5)
def chaqueta(t,seg):
 breath=1.7*sin(seg*3.67)
 # Pantalón de faena protegido por el bajo del impermeable
 for s in (-1,1):
  loft('grafito',[(s*111,-8,25,61,64),(s*106,-16,246,69,81),(s*93,-23,424,79,81),(s*89,-13,557,84,95),(s*83,0,726,89,101)],14)
  rope('plata',[(s*165,-37,538),(s*163,-47,419),(s*169,-36,340)],2.35)
  rope('cuero',[(s*109,0,339),(s*118,6,144),(s*128,-11,45)],[80,75,83])
 cuerpo=[(558,211,162,8),(576,216,164,7),(602,226,167,8),(613,225,162,7),(619,219,167,8),(657,221,164,8),(795,204,153,7),(919,196,150,8),(953,203,151,8),(972,195,146,7),(1002,202,150,6),(1138,206,149,0),(1213,214,145,0),(1256,220,143,0),(1296,231,137,3),(1329,226,129,4),(1349,201,118,5),(1372,164,112,9),(1412,113,101,14),(1467,101,88,16)]
 def cloth(z,u,r=0):
  for p,q in zip(cuerpo,cuerpo[1:]):
   if z<=q[0]:
    f=(z-p[0])/(q[0]-p[0]);a,b,y=[k+f*(h-k) for k,h in zip(p[1:],q[1:])]
    break
  pl=(6.5*sin(9*u+z*.005)+4.5*cos(5*u+z*.013))*(.41+.59*G(z,912,131))
  return ((a+pl+r)*sin(u),y-(b+pl+breath*G(z,1231,148)+r)*cos(u),z+breath*G(z,1300,80))
 grid('encerado',[[cloth(z,a) for a in np.arange(0,2*pi,pi/6)] for z,*_ in [cuerpo[i] for i in [0,2,5,7,8,9,12,14,16,18,19]]],True)
 # Cremallera protegida por dos tapetas, cinta de alta visibilidad
 def tira(z1,z2,m,offset=3):
  grid(m,[[cloth(z-12*cos(k),k,offset) for k in np.linspace(-1.49,1.49,7)] for z in (z1,z2)])
 tira(1201,1248,'ceraSombra')
 tira(1204,1243,'reflector',5)
 tira(1209,1212,'hilo',6)
 for j in (-1,1):
  puntos=[cloth(z,j*.078,6) for z in np.arange(640,1381,35)]
  rope('ceraLuz',puntos,6,n=4)
  rope('costura',[cloth(z,j*.114,3.5) for z in np.arange(640,1381,35)],1.22,n=3)
  # Bolsillos inclinados con solapa y remache
  us=np.linspace(.235,1.153,5)
  def bolsa(k,d,r=8):return cloth(931+59*k+d,j*k,r)
  for m,a,b,r in [('ceraSombra',-192,0,6),('encerado',-187,-4,8),('ceraSombra',-28,11,12),('ceraLuz',-21,22,13)]:
   grid(m,[[bolsa(k,l,r) for k in us] for l in [a,b]],rev=j<0)
  rope('costura',[bolsa(k,-17,14) for k in us],1.4)
  for k in (.37,.931):orb('acero',bolsa(k,-1,16),(6,5,6),8,5)
  rope('ceraSombra',[cloth(z,j*k,5) for z,k in [(1356,.479),(1337,.64),(1317,.827),(1277,.973),(1234,1.132),(1145,1.198)]],3,n=3)
  rope('ceraLuz',[cloth(z,j*k,6) for z,k in [(1356,.423),(1337,.598),(1317,.776),(1277,.943),(1234,1.112),(1145,1.177)]],3.5,n=3)
  for k in range(2):
   rope('ceraSombra',[cloth(z+53*k,j*a,4.4) for a,z in [(.431,1037),(.788,1056),(1.14,1099)]],[.1,3.5,1.8])
 rope('grafito',[cloth(z,0,9) for z in np.arange(624,1392,17)],6,n=4)

 for j in (-1,1):
  l=sin(3*seg+j)
  # Manga de hombro redondeado con pliegues en el codo
  brazo=[(169*j,8,1295),(204*j,7,1291),(226*j,4,1272),(239*j,-4,1234),(252*j,-17,1160),(259*j,-24,1100),(262*j,-28,1058),(264*j,-29,1039),(264*j,-31,1023),(262*j,-32,996),(262*j,-33,980),(264*j,-39,960),(263*j,-44,926),(260*j,-49,907),(258*j,-52,892),(257*j,-58,866),(255*j,-71,835),(250*j,-86,780),(248*j,-89,747),(247*j,-92,735)]
  brazo=[(x+l*G(z,735,120)*4,y,z+breath*G(z,1300,70)) for x,y,z in brazo]
  malla=[brazo[i] for i in [0,2,3,5,6,8,11,13,16,18,19]]
  # Las franjas comparten anillos con el resto de la manga
  radios=[49,69,75,69,68,65,76,63,61,56,55]
  cols=['encerado']*3+['reflector']+['encerado']*4+['ceraLuz','ceraSombra']
  rings=[]
  for (x,y,z),r in zip(malla,radios):
   rings.append([(x+r*sin(a),y-r*cos(a),z+j*max(0,z-1150)*sin(a)*.32) for a in np.linspace(.18,2*pi+.18,8)[:-1]])
  for c,r1,r2 in zip(cols,rings,rings[1:]):grid(c,[r2,r1],True)

  rope('cuero',[(247*j,-92,747),(242*j,-111,683),(253*j,-124,642)],[42,47,41],n=3)
  for k in range(4):
   xx=(229+18*k)*j;y=-143+12*k
   rope('grafito',[(xx,-119,665),(xx,y,616+9*k),(xx-j*6,y-4,581+8*k),(xx-9*j,y-8,568+9*k)],[13,12,11,7])
  # Solapas y cuello
  rope('ceraSombra',[(j*188,-47,1336),(j*144,-91,1364),(j*91,-121,1371),(j*14,-131,1310)],[25,28,26,17])
  rope('ceraLuz',[(j*186,-46,1341),(j*139,-88,1377),(j*81,-109,1392),(j*14,-138,1317)],[22,31,27,19])
  rope('costura',[(j*141,-114,1356),(j*99,-128,1358),(j*41,-151,1324)],[1,2,1])
 for j in (0,1):
  orb('acero',(0,-156,1301-j*19),(9-j*2,5,11+j*4))
 # Insignia bordada con un ancla
 orb('forro',(123,-137,1141),(33,9,33),17)
 loop('hilo',123,-147,1141,26,26,1.35)
 loop('hilo',123,-148,1152,4.7,4.7,1.84)
 rope('hilo',[(123,-148,1147),(123,-149,1125)],2)
 rope('hilo',[(114,-148,1141),(132,-149,1141)],2)
 rope('hilo',[(108,-149,1134),(114,-149,1129),(123,-149,1125),(132,-149,1129),(138,-149,1134)],2)
 # Costuras que captan gotas
 for x,z,v in [(121,1275,76),(-146,1167,92),(-92,1135,39),(53,1136,83),(-45,1224,138),(-75,1297,98),(148,1082,107),(95,1013,36)]:
  k=(seg*.54+z*.31)%1
  orb('aguaFria',cloth(z-v*k**2,x/165,7),(1.52,1.6,2.3+6*k),6,4)
 save('impermeable',(0,0,0))
def capucha(n,t,seg):
 w=S(t,.174,.813)
 if n=='anomala':
  x=.005-.019*w;h=1.549-.027*w+.004*cos(seg*3);yaw=-3+9*w;rot=.018+.117*w
 else:
  x=-.016+.018*w;h=1.524+.021*w+.003*sin(seg*4);yaw=6-9*w;rot=.126-.196*w
 def uv(a,b,ext=0):
  top=cos(a);k=sin(a)
  y,rx,rz,z0=b
  rr=1+.075*sin(4*a+.7)+.045*cos(7*a+1.6)
  return ((rx+ext)*k*rr*(.909+.1*top),y+2.72*sin(a*6+.5)+7*k*k-15*top,(rz+ext)*top+z0+6*cos(3*a))
 def borde(b,r=0):
  return [uv(a,b,r) for a in np.linspace(0,2*pi,12)]
 # El interior se hunde dentro de la capucha de lona.
 spec=[(165,12,11,14),(140,107,118,14),(83,164,184,12),(16,188,206,6),(-64,185,207,2),(-119,178,203,-2),(-159,167,195,-4),(-178,153,183,-5),(-176,141,170,-6),(-153,134,163,-6),(-158,125,152,-7),(-136,70,118,-7),(-122,0,0,-7)]
 for m,j,k in [('encerado',0,6),('ceraLuz',6,8),('ceraSombra',8,9),('forro',9,10),('abismo',10,12)]:
  grid(m,[borde(a) for a in spec[j:k+1]])
 rope('ceraLuz',borde(spec[7]),8,n=4)
 rope('costura',borde(spec[8]),2.8)
 rope('hilo',borde(spec[7],3),1)
 for i in (-1,1):
  rope('ceraSombra',[uv(i*(.477+j*.031),b,2) for j,b in enumerate(spec[1:8])],2.4)
  p=uv(i*2.577,spec[7])
  orb('acero',p,(12,4,12))
  orb('grafito',(p[0],p[1]-4,p[2]),(6,3,6))
  change=7*sin(4.2*seg+i)
  path=[(p[0],p[1]-5,p[2]),(p[0]*.87,-197,-191),(p[0]*.73+change*.5,-196,-238),(p[0]*.69+change,-202,-302-21*i)]
  rope('grafito',path,4)
  ex=path[-1]
  orb('acero',ex,(5,5,11))
  for k in range(6):
   a=i*(.192+.39*k+.097*((seg*.506+k*.39)%1)**2)
   pt=uv(a,spec[7])
   orb('aguaFria',(pt[0],pt[1]-8,pt[2]),(2.3,2.4,3.2+2.1*sin(6*seg+k)),6,4)
 save('capucha',(x,-.049,h),yaw,rot,1.2+1.64*w)
def actor(n,t,fijar):
 sec=t*(53 if n=='anomala' else 45)/24
 B('caseta',0,2.667,1.532,7,.062,7)
 fijar()
 chaqueta(t,sec)
 capucha(n,t,sec)
 L(-.653,-.28,2.198,0,-.206,1.458,'ffc070',2.95,.21)
 L(.526,-.593,1.993,0,0,1.39,'82adf9',.29,.34)
 L(.347,.554,2.215,0,0,1.411,'87ceff',9.08,.22)
 L(-.519,-.877,.92,0,0,1.058,'977da8',.28,.56)
 return camara(n)
