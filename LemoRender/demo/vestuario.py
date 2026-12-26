"""Vestuario de punto y postura sentada. Unidades de las mallas en mm."""
from mundo import *
mat('lana','286e73','133e4a',118,.91)
mat('punto','398d89','276467',164,.86)
mat('borde','164955','0c343f',212,.89)
mat('trina','fff0bf','d6bc8d',158,.75)
mat('ciruela','aa3a35','731934',256,.7)
mat('bronce','edb05d','c39852',122,.3,.65)
mat('hebilla','78c3b2','316969',150,.34,.31)
mat('luzpelo','6e433c','4a2e2e',110,.66)
def jersey(sec,writing=False):
 # Perfil de la espalda, cintura, costillas y hombros. El punto sigue el contorno.
 b=sin(3.9*sec)
 su=1.3*b
 body=[(914,149,95,14),(993,144,92,8),(1034,140,88,5),(1077,142,88,1),(1096,139,86,3),(1118,142,91,-1),(1154,145,93,-2),(1208,149,101,-6),(1231,151,102,-6),(1260,153,98,-4),(1286,160,92,-1),(1307,165,84,3),(1323,151,76,6),(1337,108,69,5),(1352,70,63,5),(1358,61,54,5)]
 def shape(z,a,r=0):
  for p0,p1 in zip(body,body[1:]):
   if z<=p1[0]:
    u=(z-p0[0])/(p1[0]-p0[0]);w,d,y=[k+u*(l-k) for k,l in zip(p0[1:],p1[1:])]
    break
  fold=(1+.53*sin(10*a)+.45*cos(16*a))*G(z,1103,55)+.85*sin(14*a)*G(z,1171,95)
  return ((w+r+fold)*sin(a),y-(d+r+fold+su*G(z,1212,91))*cos(a),z+.98*su*G(z,1310,48))
 grid('lana',[[shape(z,i*2*pi/10) for i in range(10)] for z,*_ in body],True)
 # Ribetes y dibujo tejido en el canesú
 for z,rad,m in [(1249,1.4,'punto'),(1254,1.1,'trina'),(1259,1.6,'borde'),(1297,1.7,'borde'),(1302,1.,'trina'),(1307,1.6,'punto')]:
  rope(m,[shape(z,u,1) for u in np.linspace(-1.48,1.48,11)],rad,n=5)
 for i in range(-6,7):
  a=.213*i
  for sign in (-1,1):
   rope('trina' if i%2==0 else 'punto',[shape(1278+sign*k,a+x,2) for k,x in [(0,-.097),(13,0),(0,.097)]],2.1,n=5)
  if i%2==0:
   rope('trina',[shape(k,a,2) for k in [1271,1285]],1.42,n=5)
   rope('trina',[shape(1278,a+k,2) for k in [-.046,.046]],1.64,n=5)
  else:orb('ciruela',shape(1278,a,1.86),(4,3,4),7,4)
 # Cuello redondo de canalé
 for r,z,w,m in [(62,1354,11,'borde'),(59,1364,8,'lana'),(59,1369,2.3,'punto')]:
  rope(m,[(r*sin(a),3-r*.95*cos(a),z-14*cos(a)+su*.74) for a in np.linspace(0,2*pi,34)],w,n=5)
 for a in np.linspace(-1.57,1.57,32):
  rope('punto',[(r*sin(a),3-r*.95*cos(a),z-14*cos(a)+su*.74) for r,z in [(72,1352),(67,1366)]],1.15,n=4)
 # Joya familiar
 for s in [-1,1]:
  rope('bronce',[(s*51,-31,1366),(s*40,-61,1345),(s*26,-75,1321),(s*7,-88,1304),(0,-91,1302)],1.34,n=7)
 orb('bronce',(0,-94,1298),(8.2,4.6,11.2),12)
 orb('hebilla',(0,-98,1298),(5.8,3,8.4),12)
 save('tejido',(0,0,0))
def manga(s,mano,sec,escribe):
 b=1.4*sin(3.9*sec)
 x,y,z=np.array(mano)*1000
 codo=np.array([s*(209 if escribe else 193),-123,1125.])
 hombro=np.array([141*s,4,1290+b])
 pun=np.array([x+s*47,y+43,z-8])
 eje=pun-codo
 # Volumen continuo, puño y arrugas a lo largo del codo
 rows=[(112*s,6,1290+b),(138*s,2,1292+b),(154*s,0,1281+b),(164*s,-16,1259+b),(172*s,-38,1221+b)]
 for u in (.54,.72,.8,.85,.93,1.):
  rows.append(hombro+(codo-hombro)*u)
 rows.extend([codo+u*eje for u in (.09,.14,.2,.29,.43,.59,.68,.77,.8,.835,.865,.892,1.01)])
 rope('lana',rows,[40,45,49,50,49,47,47,49,45,48,47,49,47,50,46,44,41,41,37,39,36,37,33,32],n=7)
 rope('borde',[codo+u*eje for u in (.818,.839,.955,1.033)],[38,38,35,32],n=7)
 for u,mat1,w in [(.849,'punto',38),(.898,'trina',36.7),(.935,'punto',35.8),(.998,'punto',34.6)]:
  rope(mat1,[codo+v*eje for v in (u-.011,u+.011)],w,n=7)
 rope('skin',[pun-.03*eje,(x,y,z)],[26,26],n=12)
 orb('skin',(x,y,z),(37,30,28),8,4)
 save('manga'+str(s+1),(0,0,0))
