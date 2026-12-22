from skeleton import *
mat("inside","29151c")
for k,c in dict(h1='1b1519',h2='312126',h3='382829',h4='231b20',bag='9a5347',wr='6e3833',lip='a04840',lip2='bb6453',black='170f16',lash='341e1c',white='eee0c7',iris='563725',ear='934237',glint='fff3d8').items():mat(k,c,r=.52)
mat('skin','e8b089','bf856b',270,r=.62)
mat('jaw','cd8967','875640',500)
mat('scruff','563931','352927',350)
mat('glint','e8eeeb',gl=1)
def head(name,center,ang,tilt,nod,look,blink,expression,style=None):
 apertura,interior,exterior,labios,asim,tile=expression
 if style:apertura+=style.lid
 # each row from nose along cheek to ear
 R=random.Random(172)
 rows=[]
 for z,w,D in [
 (-112,22,[79,78,76,74,66,61,53,47,43]),(-104,39,[89,88,85,81,72,64,48,33,15]),
 (-93,54,[90,90,88,81,73,58,39,13,-5]),(-80,61,[87,87,85,81,74,59,40,15,-10]),
 (-69,63,[90,90,88,82,78,64,44,19,-12]),(-58,65,[94,93,90,84,78,67,52,29,-13]),
 (-44,68,[94,93,90,86,81,73,59,36,-12]),(-29,72,[98,94,92,87,85,77,68,39,-9]),
 (-16,74,[97,92,88,87,86,81,72,49,-7]),(-8,74,[96,90,86,84,82,79,70,48,-5]),
 (1,73,[96,89,83,80,78,76,68,50,-6]),(10,72,[98,94,91,89,86,81,68,49,-6]),
 (18,72,[100,99,98,96,93,86,72,49,-7]),(28,72,[99,98,97,94,91,85,71,53,-7]),
 (49,74,[94,94,93,91,89,83,71,54,-6]),(72,69,[83,83,82,80,78,71,59,44,-5]),
 (90,61,[63,63,62,60,57,51,43,31,-6]),(108,38,[34,34,33,30,29,26,21,14,-6]),(115,7,[1]*9)]:
  P=[(u*w,-d,z) for u,d in zip([0,.115,.225,.36,.51,.66,.805,.93,1],D)]
  back=min(1,max(.15,(z+110)/63))*min(1,(120-z)/42)
  rows.append(P+[(w*cos(j*pi/8),6+96*back*sin(j*pi/8),z) for j in range(1,8)]+[(-x,y,z) for x,y,z in P[:0:-1]])
 for j in range(len(rows)-1):grid('jaw' if j<4 else 'skin',rows[j:j+2],True)
 # mouth 
 for s in [-1,1]:
  def pts(seq):return [(s*x,-y,z) for x,y,z in seq]
  def lock(k,q,w,d=.5):strand(k,pts(q),w,depth=d)
  def patch(k,*seq):grid(k,[pts(t) for t in seq],rev=s<0)
  seam=[(0,98,-64),(7,97,-64),(16,93,-65),(24,87,-67),(29,83,-69)]
  patch('lip',seam,[(0,95,-60),(7,95,-58),(16,92,-61),(24,86,-65),(29,82,-69)])
  def bajar(q):
   return [(x,y,z-labios*max(0,1-(x/28)**2)) for x,y,z in q]
  def inferior(*seq):
   patch('lip2',*[bajar(q) for q in seq])
   if labios>.1:patch('inside',bajar(seam),seam)
  inferior([(0,90,-74),(7,90,-74),(16,88,-72),(24,85,-69),(29,82,-69)],[(0,98,-68),(7,97,-68),(16,94,-67),(24,87,-68),(29,83,-69)],seam)
  lock('black',[(0,98.5,-65),(7,97.5,-65),(16,94,-65.7),(24,87.5,-67),(30,82,-70)],[1.7,1.55,1.35,1,.1])
  if not style or style.facial:lock('scruff',[(1,95,-56),(8,95,-55),(17,92,-57),(24,88,-61),(31,81,-69)],[.1,.9,.9,.75,.1],.28)
  # nose
  patch('skin',[(0,95,-48),(8,93,-47),(15,90,-44),(19,89,-40)],[(0,114,-42),(6,110,-42),(14,101,-42),(18,91,-39)],[(0,122,-36),(7,119,-36),(14,105,-37),(19,92,-38)],[(0,120,-30),(7,116,-30),(12,98,-29),(18,90,-30)],[(0,106,-6),(6,104,-6),(12,92,-7),(17,85,-7)],[(0,99,14),(6,98,14),(12,96,13),(17,92,12)])
  lock('lash',[(5,112,-42),(9,109,-41),(13,104,-41),(15,100,-43)],[.2,1.8,1.7,.2])
  # almond eye
  U=np.array([16,22,28,35,42,48,52]);Y=np.array([88,91,92,91,88,82,77])
  L=np.array([-3,-5,-6,-6,-5,-3,0]);L=L-max(apertura,0)*np.array([0,.20,.43,.45,.36,.19,0]);H=(np.array([-3,3,6,6,5,3,0])+apertura*np.array([0,.66,1,1,.84,.6,0]))*(1-blink)+blink*L
  def eye(z,y=Y):return list(zip(U,y,z))
  patch('white',eye(L),eye((L+H)*.5,Y+1),eye(H))
  patch('bag',eye(L-[0,4,5,6,6,4,0],Y-[0,3,6,6,6,4,0]),eye(L,Y+.25))
  patch('skin',eye(H,Y+.2),eye(H+[6,6,7,7,7,6,4],Y+[6,4,3,3,3,2,0]))
  lock('black',eye(H,Y+.8),[.2,.9,1.25,1.4,1.4,1,.2])
  lock('wr',eye(L-[0,5,7,8,7,4,0],Y-[0,1,4,5,5,3,0]),[0,.5,.6,.45,.45,.2,0])
  for radius,col,offset in [(6.8,'black',1.4),(5.7,'iris',1.6),(3.5,'black',1.85),(1.16 if style else .88,'glint',2.1)]:
   E=[]
   for a in np.linspace(.001,pi-.001,15):
    u=33+s*look+radius*cos(a)-(2*s if col=='glint' else 0)
    h=radius*sin(a);mid=(3 if col=='glint' else .4)
    low=np.interp(u,U,L);high=np.interp(u,U,H)
    E.append([(u,np.interp(u,U,Y)+offset+.9-.021*z*z,z) for z in np.clip([mid+h,mid,mid-h],low,high)])
   patch(col,*E)
  def ceja(m,q,w):
   lock(m,[(x,y+.65,z+interior+s*asim+(exterior-interior)*(x-10)/50) for x,y,z in q],w)
  ceja('h1',[(10,98,24),(16,98,22),(27,98,21),(41,93,22),(51,87,22),(60,74,16)],[.4,3.6,4.4,3.9,2.7,.3])
  for j in range(5):
   ceja('h2',[(13+j*2,99,16),(10+j*2,100,22)],[.58,.1])
  # ear
  loft('skin',[(s*71,-1,-44,4,4),(s*76,0,-35,8,11),(s*80,4,-9,9,15),(s*79,6,8,8,11),(s*76,5,12,4,5)],8)
  lock('ear',[(75,11,-31),(79,12,-22),(84,10,-6),(83,8,3),(78,8,6)],[1,4,4,3,.2])
  for j in range(58 if not style or style.facial else 0):
   k=R.randrange(2,6);i=R.randrange(3 if k>3 else 0,7)
   a,b,c,d=[np.array(row[ii]) for row,ii in [(rows[k],i),(rows[k],i+1),(rows[k+1],i),(rows[k+1],i+1)]]
   g=R.random();h=R.random()
   x,y,z=((1-g)*a+g*b)*h+((1-g)*c+g*d)*(1-h)
   lock('scruff',[(x,-y+.7,z),(x-.8,-y+.8,z-R.uniform(1,3))],[.38,.01])
 if style:style.head(rows)
 else:
  # hair
  loft('h1',[(0,46,-57,52,52),(0,39,-25,69,74),(0,31,12,77,88),(0,16,49,81,108),(0,6,78,75,101),(0,3,104,60,78),(0,0,122,29,43),(0,0,125,6,9)],18)
  for j in range(32):
   a=2*pi*j/32
   q=sin(a);t=cos(a)
   if t>.55:continue
   z= -58+max(0,t+.3)*91+R.uniform(-14,14)
   strand(R.choice(['h2','h1','h4']),[(31*q,8-40*t,111+R.uniform(-8,5)),(69*q-3+R.uniform(-6,7),12-88*t,82+R.uniform(-8,8)),(78*q+R.uniform(-4,5),15-105*t,50+R.uniform(-9,10)),(76*q,20-101*t,18),(74*q,24-86*t,z)],[10,17,14,11,.3],(q,-t,0),.55)
  for i in range(23):
   x=-74+i*6.6
   u=1-(x/78)**2
   v=-1 if x<26 else 1
   z=R.uniform(29,58) if i%3 else R.uniform(6,35)
   strand(R.choice(['h2','h4','h1','h3']),[(x*.4+8,-22,117+R.uniform(-5,7)),(x*.7+R.uniform(-7,8),-42*u-22,88+26*u+R.uniform(-3,6)),(x*.86+R.uniform(-9,5),-60*u-44,64+19*u+R.uniform(-7,11)),(x+R.uniform(-8,4),-60*u-51,40+20*u+R.uniform(-6,8)),(x+v*R.uniform(-5,13),-51*u-48,z-15*(1-u))],[9,17,13,8,.15],depth=.64)
  for i in range(28):
   x=R.uniform(-67,67); u=1-(x/78)**2; e=R.uniform(-13,11)
   strand(R.choice(['h2','h1','h4']),[(x*.62,-47,104),(x*.85+e,-66*u-49,84),(x,-64*u-52,53),(x-e,-53*u-51,R.uniform(11,52))],[3,4,2.8,.1])
 inside=np.array(meshes.get("inside",[])).reshape(-1,3)
 save(name,center,ang,tilt,nod)
 if len(inside):uv_mouth(inside,int(tile))
mat('coat','e49a31','91401e',74,extra=',dirt=.27')
mat('tan','ac5629','65341c',86)
mat('trim','ecddad','978978',100,.38,.19)
mat('knit','303437','101022',100)
mat('boot','332623','17141b',48)
mat('pants','30414e','19212e',68)
mat('zip','c39e6d',r=.3,met=.7)
mat('torch','263341',r=.29,met=.67)
mat('lamp','ffe1a0',gl=7)
mat('label','681f18')
def perform(x,y,twist,angle,look,blink,t,c,expression,style=None,torch=True):
 T=np.array([x,y,0])
 b=4*sin(t*2.6)
 drop=c["bajar"];side=c["lado"]
 base=T+rotz(twist)@np.array([side,0,-drop])*.001
 trunk=Joint("torso",(0,0,920),(c["torso"],c["inclinacion"],c["giro"]),(-15,-12,-36),(16,12,36))
 root=Joint("base",(0,0,0),(0,0,twist),(0,0,-180),(0,0,180))
 parent=[trunk,root]
 def world(pt,chain=parent):return base+transform(pt,chain)*.001
 joints={};lengths={};controls=[trunk,root]

 # trouser legs with irregular creases
 for s in [-1,1]:
  Y=s*80
  loft('boot',[(151*s,Y-55,z,w,d) for z,w,d in [(2,64,142),(27,66,144),(72,63,133),(99,55,108),(143,54,74)]],12)
  ankle,knee,hip,l1,l2=leg(s,drop,side)
  lengths["pierna"+str(s)]=[dist(ankle,knee)-l1,dist(knee,hip)-l2]
  for key,pt in zip(["tobillo","rodilla","cadera"],[ankle,knee,hip]):
   joints[key+str(s)]=T+rotz(twist)@pt*.001
  def fold(z,a,h,w,d):
   f=np.clip((z-120)/344,0,1);g=np.clip((z-464)/456,0,1)
   m=np.array([s*a,Y*h,z])+(knee-[s*126,s*36,464])*f*(1-g)+g*np.array([side,0,-drop])
   return (*m,w*(1-.23*max(0,(z-840)/140)),d*(1-.22*max(0,(z-840)/140)))
  loft('pants',[fold(z,a,h,w,d) for z,a,h,w,d in [(92,151,1,72,82),(125,151,1,85,98),(157,149,1,70,79),(190,146,1,76,92),(350,136,.77,70,82),(435,128,.5,80,89),(464,126,.45,78,87),(492,125,.5,83,90),(520,123,.57,76,78),(735,102,.32,99,117),(899,89,0,103,128),(980,80,0,97,119)]],10)
 save('legs',T,twist)
 loft('skin',[(0,0,1440,83,80),(0,0,1560,58,62),(0,-23,1650,54,54)],12)
 loft('pants',[(0,0,810,125,96),(0,0,908,179,125),(0,0,1050,164,106)])
 # parka, reflective stripes and dyed lining
 spec=[(872,194,142),(900,205,151),(924,189,141),(989,201,152),(1031,188,136),(1078,192,137),(1180,189,138),(1300,209,154),(1322,210,154),(1356,212,152),(1437,229,135),(1475,213,119),(1510,148,87),(1525,102,80)]
 def band(k,a,n=16):loft(k,[(0,0,z+b,w,d) for z,w,d in a],n)
 band('coat',spec)
 if style:style.outfit(band,b)
 else:
  band('tan',[(872,196,143),(890,204,151)])
  band('trim',[(1322,212,156),(1355,214,154)])
  band('knit',[(1470,109,137),(1510,155,139),(1540,134,122),(1558,115,105),(1567,69,75)])
  for s in [-1,1]:
   strand('tan',[(s*140,-41,1540),(s*131,-105,1507),(s*55,-159,1429),(s*9,-161,1384)],[33,44,39,3])
   strand('coat',[(s*130,-48,1551),(s*115,-118,1516),(s*61,-165,1459),(s*9,-170,1388)],[35,42,30,1])
   strand('knit',[(s*92,-90,1550),(s*68,-138,1506),(s*39,-162,1446),(s*3,-161,1395)],[31,41,34,8])
   strand('trim',[(s*64,-161,1490),(s*61,-184,1460),(s*51,-179,1370),(s*55,-165,1351)],[2.4]*4,depth=1)
   strand('black',[(s*56,-165,1366),(s*55,-165,1350)],[3.7,3.7],depth=1)
   strand('tan',[(s*142,-115,1100),(s*69,-146,978)],[15,15])
   strand('knit',[(s*142,-121,1100),(s*69,-152,978)],[5,5])
  for m,w,d in [('tan',15,1),('knit',6,8),('zip',2,12)]:strand(m,[(0,-r-d,z+b) for z,_,r in spec[:10]]+[(0,-159-d,1399)],[w]*11)
 attach("coat",parent,base)
 # shoulders and sleeves
 for s in [-1,1]:
  arm=[(s*168,0,1436+b),(s*209,0,1417+b),(s*227,-3,1346),(s*242,-5,1280),(s*251,-10,1240),(s*252,-9,1214),(s*260,-10,1184),(s*264,-11,1155)]
  strand('coat',arm,[69,85,84,77,78,71,81,76],depth=1,n=12)
  if not style:strand('trim',arm[2:3]+[(s*235,-4,1314)],[86,83],depth=1,n=12)
  free=s<0
  empty=free or not torch
  shoulder=Joint("hombro"+str(s),arm[1],c["hombro_libre" if free else "hombro_luz"],(-92,-50,-70),(35,50,70))
  elbow=Joint("codo"+str(s),arm[-1],(-c["codo_libre" if free else "codo_luz"],0,0),(-142 if empty else -29,0,0),(0 if empty else 86,0,0))
  wrist=Joint("muneca"+str(s),(s*264,-63,903) if empty else (151,-297,1302),c["muneca_libre" if free else "muneca_luz"],(-56,-45,-65),(56,45,65))
  upper=[shoulder]+parent;lower=[elbow]+upper;hand=[wrist]+lower
  controls.extend([shoulder,elbow,wrist])
  S=world(shoulder.pivot,upper);E=world(elbow.pivot,lower);W=world(wrist.pivot,hand)
  lengths["brazo"+str(s)]=[dist(S,E)*1000-dist(shoulder.pivot,elbow.pivot),dist(E,W)*1000-dist(elbow.pivot,wrist.pivot)]
  joints.update({shoulder.name:S,elbow.name:E,wrist.name:W})
  loft('coat',[(s*260,-11,1155+73*sin(q),max(.1,76*cos(q)),max(.1,76*cos(q))) for q in np.linspace(-pi/2,pi/2,9)],12)
  attach("upper"+str(s),upper,base)
  if empty:
   strand('coat',arm[-2:]+[(s*264,-36,1099),(s*263,-56,989),(s*267,-60,950),(s*264,-63,928)],[82,74,80,60,67,51],depth=1,n=12)
   loft('knit',[(s*264,-63,893,46,46),(s*264,-63,942,54,55)])
   attach('sleeveL' if free else 'sleeveR',lower,base)
   loft('skin',[(-266,-70,812,26,42),(-265,-68,865,29,48),(-265,-65,903,25,33)])
   u=c['palma']
   for j in range(4):
    Y=-106+22*j
    end=[746,736,744,760][j]
    spread=[-20,-6,7,23][j]
    closed=np.array([(-269,Y,836),(-278,Y,801),(-266,Y,775+j*4),(-246,Y,770+j*5),(-241,Y,770+j*5)])
    opened=np.array([(-269,Y,836),(-271,Y+.21*spread,805),(-272,Y+.63*spread,(804+end)/2),(-266,Y+spread,end),(-265,Y+spread,end-5)])
    strand('skin',closed*(1-u)+opened*u,[12,11.7,10,8.1,2],normal=(0,1,0),depth=1,n=8)
   strand('skin',[(-251,-91,867),(-234,-115-10*u,830),(-235,-111-40*u,796),(-235,-112-41*u,790)],[18,15,10,3],depth=1)
   if not free:meshes['skin']=np.array(meshes['skin'])[:,::-1,:]*[-1,1,1]
  else:
   strand('coat',[(258,4,1173),(254,-41,1155),(234,-111,1180),(216,-154,1203),(194,-214,1235),(170,-264,1271),(164,-276,1284)],[74,86,85,75,71,66,51],depth=1,n=12)
   strand('knit',[(168,-268,1271),(151,-297,1302)],[53,42],depth=1)
   attach('sleeveR',lower,base)
   loft('skin',[(150,-301,1283,24,33),(147,-326,1310,46,36),(143,-338,1354,47,36),(146,-342,1371,37,22)])
   for j in range(4):
    X=115+21*j
    strand('skin',[(X,-329,1325),(X,-348,1316),(X,-378,1321),(X,-387,1341),(X,-379,1369)],[11,12,12,12,10],depth=1)
   strand('skin',[(118,-310,1334),(110,-330,1374),(134,-359,1377),(161,-369,1370)],[18,16,13,10],depth=1)
  attach('handL' if free else 'handR',hand,base)
 def L(a):return world(np.array(a)*1000)
 def local(pt,size,m,rot=0):
  emit('box'+p(size)+' | rot(0,0,'+f(rot)+') | move'+p(pt)+''.join(j.pipe() for j in parent)+' | move'+p(base),m)
 if style:style.badge(local)
 else:
  # cloth identification patch
  local((-.123,-.116,1.394),(.098,.012,.043),'knit',-28)
  for i in range(3):local((-.129+i*.007,-.125-i*.0035,1.394),(.004,.005,.025),'trim',-28)
  local((0,-.178,1.371),(.011,.009,.036),'zip')
 if torch:
  # torch
  axis=rotz(-34)@np.array([1.,0.,-.13]);axis/=np.linalg.norm(axis)
  for j in hand:axis=j.R@axis
  C=world((145,-357,1346),hand)
  joints['linterna']=C
  lengths['agarre']=[dist(W,C)*1000-dist(wrist.pivot,(145,-357,1346))]
  for u,v,r,m in [(-.112,.09,.027,'torch'),(-.11,-.098,.029,'zip'),(.065,.122,.041,'torch'),(.08,.086,.042,'zip'),(.112,.123,.043,'black'),(.123,.124,.036,'lamp')]:
   tube([C+axis*u,C+axis*v],r,m)
  light(C+axis*.132,C+axis,'ffdc94',14,.04,'spot',',angle=24,blend=.5')
 center=L((0,-.044,1.685+b*.001))
 joints['cabeza']=center
 head('face',center,angle+c["cabeza"],.055+radians(c["ladeo"]),5+c["barbilla"],look,blink,expression,style)
 return dict(joints_m={n:v.tolist() for n,v in joints.items()},error_mm=max(abs(v) for l in lengths.values() for v in l),angles_deg={j.name:list(j.angle) for j in controls})
