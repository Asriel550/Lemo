"""Local-space mesh and wardrobe modules. Measurements in mm before actor placement."""
from geo import *
import json,re
from pathlib import Path
DIR=Path(__file__).resolve().parent/'profiles'
OPTIONS=dict(hair=['bob','receding','puff','beanie'],detail=['freckles','beard','hoops','moustache','none'],outfit=['duffle','uniform','bomber','field'],reaction=['quiet','listen','steady','cautious'])
LIMITS=dict(height=(.85,1.1),build=(.78,1.18),jaw=(.80,1.13),nose=(.68,1.25),chin=(.89,1.09),cheek=(.91,1.1),brows=(.6,1.3),lips=(.65,1.45),lid=(-1.8,1.4),seed=(0,999999))
COLORS=dict(skin=2,eyes=1,hair_color=4,fabric=2,accent=2)
def validate(d):
 if set(d)!=set(OPTIONS)|set(LIMITS)|set(COLORS)|{'name'}:raise ValueError('profile fields')
 if not isinstance(d['name'],str) or not d['name'].strip():raise ValueError('name')
 for k,allowed in OPTIONS.items():
  if d[k] not in allowed:raise ValueError(k)
 for k,(lo,hi) in LIMITS.items():
  if type(d[k]) not in [float,int] or not lo<=d[k]<=hi:raise ValueError(k)
 if type(d['seed'])!=int:raise ValueError('seed')
 for k,n in COLORS.items():
  seq=[d[k]] if n==1 else d[k]
  if not isinstance(seq,list) or len(seq)!=n or not all(isinstance(c,str) and re.fullmatch('[A-Fa-f0-9]{6}',c) for c in seq):raise ValueError(k)
 return d
def tint(h,a):
 return ''.join('%02x'%min(255,round(int(h[j*2:j*2+2],16)*t)) for j,t in enumerate(a))
def orb(m,center,radii,n=10,r=6):
 x,y,z=center;a,b,c=radii
 loft(m,[(x,y,z+c*sin(t),a*cos(t),b*cos(t)) for t in np.linspace(-1.47,1.47,r+1)],n)
def rope(m,P,w,depth=1,n=7):
 # parallel transport prevents flips as a curve turns around the head
 P=np.array(P,float);rows=[];h=None
 for pt,d,r in zip(P,np.gradient(P,axis=0),w if not np.isscalar(w) else [w]*len(P)):
  d=d/np.linalg.norm(d)
  if h is None or abs(h@d)>.999:h=np.eye(3)[np.argmin(abs(d))]
  h=h-d*(h@d);h=h/np.linalg.norm(h)
  v=np.cross(d,h)
  rows.append([pt+r*(cos(q)*h+depth*sin(q)*v) for q in np.arange(n)*2*pi/n])
 grid(m,rows,True)
def loop(m,x,y,z,a,b,w,lean=0):
 rope(m,[(x+a*cos(t),y+lean*a*cos(t),z+b*sin(t)) for t in np.linspace(0,2*pi,29)],w)
def tuft(m,ps,w,normal=(0,-1,0),d=.48):
 strand(m,ps,w,normal,d,7)
class Profile:
 def __init__(self,data):
  self.d=validate(data);self.lid=data['lid'];self.facial=data['detail'] in ['moustache','beard']
 def paint(self):
  d=self.d;p,q=d['skin']
  mat('skin',p,q,318,r=.64);mat('jaw',p,q,318)
  for k,c in dict(bag=(.89,.76,.78),ear=(.86,.66,.64),wr=(.64,.5,.51),lip=(.81,.48,.54),lip2=(.92,.62,.67),age=(.81,.75,.74)).items():mat(k,tint(p,c))
  for j,col in enumerate(d['hair_color']):mat('h'+str(j+1),col,r=.67)
  mat('iris',d['eyes'],r=.28);mat('white','dbceba',r=.27)
  mat('scruff',d['hair_color'][0]);mat('coat',*d['fabric'],81,extra=',dirt=.17')
  mat('tan',tint(d['fabric'][0],[.78]*3),d['fabric'][1],120)
  mat('accent',*d['accent'],140);mat('edge',d['accent'][0]);mat('seam',d['fabric'][1])
  mat('brass','e1af64',r=.34,met=.65);mat('frames','92542c',r=.28,met=.45)
  mat('leather','643d31','241b20',63,r=.44);mat('wool','252234','0e1520',170)
  mat('denim','24374f','111929',90);mat('cream','eadcba','b7a381',76)
  mat('brow',d['hair_color'][0]);mat('freckle',tint(q,[.83,.69,.62]))
  mat('glint','ffeeda',gl=1.15)
 def head(self,rows):
  d=self.d;R=random.Random(d['seed']);style=d['hair'];detail=d['detail']
  # shape brows before adding hair. Raise the arch independently of the lids.
  for k in ['h1','h2']:
   if k not in meshes:continue
   v=np.asarray(meshes.pop(k),float)
   x,y,z=v.T
   a=v[:,:,0];u=np.abs(a)
   v[:,:,2]=21+(v[:,:,2]-21)*d['brows']+(1-d['brows'])*10*np.exp(-((u-41)/11)**2)
   v[:,:,1]-=1.3
   meshes.setdefault('brow',[]).extend(v)
  for s in [-1,1]:
   if not self.facial:
    tuft('lash',[(s*x,-y,z) for x,y,z in [(43,89,6),(49,82,3),(55,76,2),(58,74,4)]],[.42,1.1,.83,.08])
   if detail=='freckles':
    for j in range(32):
     k=R.choice([7,8,8,9]);i=R.randint(2,5);u=R.random();v=R.random()
     a,b,c,e=[np.asarray(rows[o][p]) for o,p in [(k,i),(k,i+1),(k+1,i),(k+1,i+1)]]
     x,y,z=(a*(1-u)+b*u)*(1-v)+(c*(1-u)+e*u)*v
     r=R.uniform(.33,1.08);orb('freckle',(s*x,y-.46,z),(r,.57,r),5,3)
    orb('brass',(s*78,-10,-34),(4,4,4),7)
   if detail=='hoops':
    loop('brass',s*80,-11,-50,12,19,1.7,.32*s)
    orb('brass',(s*79,-11,-31),(4,4,4),7)
    orb('freckle',(36,-86,-33),(1.3,1,1.4),6)
   if detail=='beard':
    loop('frames',s*36,-112,-2,26.3,22.4,1.88,s*.10)
    rope('brass',[(s*60,-108,4),(s*68,-106,5),(s*79,-25,2),(s*79,1,-5)],1.7)
    rope('brass',[(s*62,-108,5),(s*66,-107,5)],2.6)
    for j in range(3):
     tuft('age',[(s*47,-83,-10-j*3),(s*54,-78,-8-j*3),(s*60,-69,-6-j*3)],[.1,.83,.1])
    for j in [0,1]:
     tuft('age',[(0,-99.6+j,36+8*j),(s*15,-98.5+j,35+8*j),(s*31,-95+j,38+7*j),(s*41,-91+j,37+7*j)],[.5,.86,.69,.08])
    for i in range(17):
     q=i/16;x=72*q;z=-69+56*q**3;dep=95-70*q**3
     tuft(R.choice(['h1','h2','h2','h4']),[(s*x,-dep,z),(s*x,-dep-6,z-16),(s*x*.95,-dep-5,-108+35*q**3),(s*x*.78,-dep+1,-132+53*q**2+R.uniform(-6,6))],[2.4,9.7,9,.35],(s*q,-1+.72*q,0),.8)
   if detail in ['beard','moustache']:
    for j in range(7):
     k=R.choice(['h1','h2','h4'])
     tuft(k,[(s*1,-97,-49-j),(s*11,-100,-51-j*1.5),(s*24,-94,-56-1.6*j),(s*(35+j*.38),-80,-60-j*2.5)],[1.3,4.6,4.5,.25])
  if detail=='beard':rope('frames',[(-11,-115,2),(-7,-117,6),(0,-118,7),(7,-117,6),(11,-115,2)],1.6)
  if style=='bob':
   loft('h1',[(0,21,-121,73,61),(0,24,-74,88,84),(0,27,18,85,86),(0,5,79,80,104),(0,0,107,60,82),(-8,0,130,31,40),(-9,0,134,6,12)],18)
   loft('h2',[(0,-5,62,77,94),(0,-8,81,79,98),(-3,-9,101,72,89),(-6,-6,120,54,67),(-6,-5,134,29,39),(-10,-4,137,4,9)],21)
   for i in range(22):
    u=i/21
    tuft(R.choice(['h2','h4','h3']),[(21-21*u,-13,132),(16-58*u,-67,119+6*u),(15-75*u,-101+12*u,100-9*u),(12-86*u,-113+27*u,77-25*u),(9-94*u,-115+43*u,56-32*u)],[3,7,8,6,.2])
   for j in range(39):
    a=1.04+(2*pi-2.08)*j/38;u=sin(a);v=cos(a)
    z=-118+17*v+R.uniform(-11,12)
    tuft(R.choice(['h1','h2','h4','h2']),[(-12+27*u,-9-37*v,126),(73*u,-107*v,90),(88*u,3-115*v,37),(90*u,7-106*v,-37),(88*u,4-111*v,z+8),(79*u,8-116*v,z)],[12,19,18,17,12,.35],(u,-v,0),.58)
   for j in range(24):
    q=j/24;x=28-104*q
    tuft(R.choice(['h4','h2','h3','h2']),[(24-33*q,-20,125),(x*.63,-90+23*q,95+12*q),(x,-110+28*q*q,68-27*q),(x-11,-109+36*q*q,55-49*q),(x-20,-104+51*q*q,53-57*q+R.uniform(-9,8))],[7,14,12,8,.2])
   for i in range(14):
    q=i/13
    tuft(R.choice(['h4','h2','h1']),[(14+20*q,-19,124),(37+18*q,-87+24*q,93),(58+18*q,-83+26*q,62),(79+7*q,-57+25*q,19),(78+9*q,-60+22*q,-37-q*42)],[5,12,12,10,.25])
   for dz in (0,8):rope('brass',[(60,-94,41+dz),(74,-76,35+dz),(82,-61,34+dz)],2.1)
  elif style=='puff':
   loft('h1',[(0,55,-52,48,54),(0,38,0,77,83),(0,8,52,79,100),(0,0,85,73,98),(0,0,117,52,66),(0,6,135,28,38)],18)
   for j in range(32):
    a=j*2*pi/32;u=sin(a);v=cos(a)
    z=-13+max(0,v)*75+R.uniform(-6,6)
    tuft(R.choice(['h1','h2','h4']),[(77*u,4-99*v,z-6),(78*u,6-104*v,z+20),(70*u,-89*v,98),(40*u,24-46*v,134)], [2,13,14,9],(u,-v,0),.55)
   loft('accent',[(0,17,111,57,63),(0,17,123,65,66),(0,21,136,55,59)],16)
   orb('h1',(0,42,166),(94,101,71),14)
   for j in range(90):
    v=2*(j+.5)/90-1;a=j*2.399963;r=sqrt(1-v*v);q=R.uniform(16,32)
    orb(R.choice(['h1','h2','h4','h1']),(r*86*cos(a),41+r*94*sin(a),158+v*61),(q,q,q*1.12),7,4)
   for s in [-1,1]:
    for i in range(4):
     rope('h2',[(s*(72+3*sin(q)+i),-38-i*2+4*cos(q),50-5*q) for q in np.linspace(0,11+i,23)],np.linspace(3,.4,23))
  else:
   for s in [-1,1]:
    for j in range(17):
     a=1.06+j*.124;u=sin(a);v=cos(a)
     tuft(R.choice(['h1','h2','h4']),[(s*37*u,-58*v,104),(s*68*u,-93*v,85),(s*79*u,-94*v,46),(s*78*u,6-88*v,12),(s*73*u,5-75*v,-14+v*23+R.uniform(-10,7))],[8,16,14,10,.48],(s*u,-v,0),.48)
   if style=='receding':
    for i in range(18):
     x=R.uniform(-42,18)
     tuft(R.choice(['h1','h2','h4']),[(-62,-19,72),(x-15,-44,107),(x+11,-23,119),(x+45,16,106),(x+49,51,77)],[.4,6,6,5,.2])
   else:
    loft('accent',[(0,3,23,84,108),(0,2,55,91,116),(0,5,88,84,111),(-6,19,121,72,92),(-9,33,146,55,59),(-14,41,158,19,32),(-16,41,153,3,10)],20)
    loft('accent',[(0,1,21,87,110),(0,1,26,93,116),(0,1,62,94,115),(0,1,68,88,108)],24)
    for j in range(64):
     a=j*2*pi/64
     rope('edge',[(w*sin(a),1-d*cos(a),z) for w,d,z in [(89,112,24),(93,116,33),(94,115,57),(90,110,66)]],1.1)
    for j in range(5):
     rope('cream',[(18+j*4,-114+j,35),(18+j*4,-114+j,53)],[2.6,2.6])
  # Shared, continuous facial warp on every part, including lids, beard and nose.
  for k,g in meshes.items():
   v=np.array(g,dtype=float);x,y,z=[v[:,:,j].copy() for j in range(3)]
   jaw=np.clip((-z-21)/70,0,1)
   cheek=np.exp(-((z+15)/34)**2)
   v[:,:,0]*=(1+(d['jaw']-1)*jaw+(d['cheek']-1)*cheek)*(.5+.5*d['height']/d['build'])
   if k in ('skin','lash'):
    v[:,:,1]-=(d['nose']-1)*np.maximum(0,-y-96)*np.clip((-z+3)/16,0,1)
   v[:,:,2]+=np.minimum(z+29,0)*(d['chin']-1)
   if k in ('lip','lip2','inside'):
    v[:,:,2]+=(z+65)*(d['lips']-1)
   meshes[k]=v
 def outfit(self,band,b):
  o=self.d['outfit']
  if o=='duffle':
   band('coat',[(739,226,164),(860,219,155),(935,201,154),(1032,199,148)])
   band('accent',[(1414,92,148),(1448,142,166),(1474,156,165),(1493,152,171),(1525,139,154),(1540,147,146),(1564,111,117),(1568,75,77)])
   for i in (0,1):
    rope('edge',[(152*sin(a),-168*cos(a),1467+i*12+12*sin(a)) for a in np.linspace(-1.2,1.2,17)],2.8)
   tuft('accent',[(-68,-143,1519),(-67,-179,1442),(-47,-176,1344),(-62,-167,1214)],[49,53,44,40],d=.24)
   for x in range(-94,-20,8):rope('accent',[(x,-168,1224),(x-6,-164,1190+x*.18)],2)
   for z,y in [(1380,-162),(1260,-158),(1140,-150),(1020,-152)]:
    rope('leather',[(-54,y,z),(0,y-10,z),(54,y,z)],6)
    rope('brass',[(-22,y-13,z-5),(18,y-14,z+6)],8)
   for s in [-1,1]:
    tuft('coat',[(s*206,3,1433),(s*131,-77,1520),(s*148,-115,1441),(s*83,-164,1341)],[17,56,57,5])
  if o=='uniform':
   band('cream',[(1410,99,158),(1476,105,144),(1518,85,97),(1543,68,76)])
   for s in [-1,1]:
    grid('cream',[[(0,-163,1295),(s*49,-160,1399),(s*107,-117,1506)],[(0,-170,1435),(s*38,-160,1482),(s*63,-100,1542)]],rev=s<0)
    tuft('seam',[(s*119,-27,1531),(s*143,-119,1460),(s*89,-169,1388),(s*6,-166,1264)],[9,48,42,4])
    tuft('coat',[(s*105,-21,1528),(s*135,-132,1468),(s*75,-174,1392),(s*4,-170,1261)],[15,43,34,3])
    rope('brass',[(s*138,-139,1455),(s*83,-179,1372),(s*8,-172,1264)],1.9)
    tuft('cream',[(s*62,-91,1540),(s*78,-128,1492),(s*40,-178,1401)],[23,34,1])
   tuft('wool',[(0,-165,1508),(0,-181,1460),(0,-177,1412),(0,-176,1311),(0,-167,1271)],[22,28,13,26,12])
   for z in range(1000,1290,83):orb('brass',(0,-153,z),(9,8,9),8,4)
  if o=='bomber':
   band('knit',[(849,190,145),(925,201,149)])
   band('accent',[(1459,134,127),(1518,112,117),(1545,101,107),(1557,76,76)])
   for s in [-1,1]:
    tuft('tan',[(s*126,28,1468),(s*113,-48,1516),(s*84,-139,1461),(s*5,-166,1366)],[24,40,27,8])
    for dx in (0,15):rope('cream',[(s*(190-dx),26,1488),(s*(174-dx),-62,1498),(s*(147-dx),-121,1445),(s*(142-dx),-129,1399)],4)
    rope('wool',[(s*108,8,1541),(s*135,-76,1490),(s*106,-171,1430),(s*60,-194,1392),(0,-195,1389)],13)
    orb('wool',(s*103,-163,1441),(51,32,62),13)
    orb('brass',(s*103,-190,1441),(40,11,47),12)
    orb('denim',(s*103,-198,1441),(34,10,40),12)
    orb('accent',(s*103,-208,1441),(12,3,14),10)
   rope('wool',[(-107,-180,1394),(-64,-180,1347),(-87,-176,1170),(-105,-161,1111)],2.7)
  if o=='field':
   band('wool',[(1451,114,115),(1511,98,109),(1544,82,84)])
   band('leather',[(903,207,158),(952,204,151)])
   for s in [-1,1]:
    tuft('tan',[(s*141,0,1514),(s*138,-101,1504),(s*62,-153,1386),(s*14,-162,1328)],[31,49,34,4])
    tuft('coat',[(s*125,-3,1534),(s*127,-108,1512),(s*78,-158,1413),(s*70,-166,1394)],[31,45,23,1])
   tuft('leather',[(-182,5,1479),(-144,-111,1457),(-75,-166,1364),(0,-176,1244),(115,-137,1091),(190,-62,980)],[32]*6,d=.22)
   rope('brass',[(-98,-174,1378),(-50,-179,1406)],5)
  if o in ('bomber','field'):
   rope('brass',[(0,-r,z) for r,z in [(153,920),(156,989),(141,1080),(145,1180),(160,1300),(161,1370)]],3.7)
  if o=='field':
   for s in (-1,1):
    rope('tan',[(s*95,-73,1519),(s*118,-101,1497),(s*100,-130,1453),(s*68,-157,1419)],6)
    orb('brass',(s*101,-138,1456),(6,5,6))
  for s in [-1,1]:
   tuft('seam',[(s*155,-108,1120),(s*91,-140,1004)],[9,10])
 def badge(self,local):
  if self.d['outfit']=='uniform':
   local((-.109,-.138,1.347),(.101,.016,.042),'brass',-24)
   local((-.111,-.148,1.347),(.089,.006,.032),'seam',-24)
   local((-.113,-.153,1.347),(.061,.005,.007),'cream',-24)
  if self.d['outfit']=='field':
   for s in [-1,1]:
    local((s*.119,-.117,1.257),(.118,.022,.134),'tan',s*27)
    local((s*.12,-.125,1.306),(.127,.023,.046),'coat',s*27)
    local((s*.113,-.144,1.301),(.012,.012,.012),'brass',s*27)
