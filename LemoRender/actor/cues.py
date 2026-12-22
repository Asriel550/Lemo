import numpy as np, math
# Upper lids, inner/outer brow, lip gap (mm), asymmetry, UV tile
FACES={'neutro':(0,0,0,0,0,0),'escucha':(-1.3,-1,0,1,3,0),'sospecha':(-3.45,-8,-1,0,-2,0),'alarma':(3.3,7,3,8,1,2),'terror':(4.4,9,3,14,1,3),'tension':(-1.7,-6,-2,4,1,3)}
BASE=dict(palma=0,bajar=0,lado=0,torso=0,inclinacion=0,giro=0,cabeza=0,ladeo=0,barbilla=0,hombro_libre=[0,0,0],hombro_luz=[0,0,0],codo_libre=0,codo_luz=0,muneca_libre=[0,0,0],muneca_luz=[0,0,0])
def pose(**kw):return dict(BASE,**kw)
POSES={
 'reposo':pose(),
 'buscar':pose(hombro_luz=[-12,-3,-12],codo_luz=-22,muneca_luz=[13,-7,-17],hombro_libre=[-4,4,0],codo_libre=15,torso=4,cabeza=-12,ladeo=-5,barbilla=4,giro=-4,bajar=9),
 'escuchar':pose(hombro_luz=[-16,-5,-6],codo_luz=-6,muneca_luz=[5,-6,-19],hombro_libre=[-12,7,3],codo_libre=39,torso=3,cabeza=-9,ladeo=-9,barbilla=6,giro=-3,bajar=6),
 'cubrirse':pose(palma=.95,hombro_luz=[-19,-9,-8],codo_luz=-8,muneca_luz=[4,-13,-13],hombro_libre=[-33,13,17],codo_libre=105,muneca_libre=[-19,9,42],torso=-4,bajar=65,lado=-23,inclinacion=-3,giro=-6,cabeza=-17,barbilla=1,ladeo=-3),
 'guardia':pose(palma=.8,hombro_luz=[-21,-5,-5],codo_luz=-13,muneca_luz=[0,-9,-9],hombro_libre=[-23,9,23],codo_libre=114,muneca_libre=[-14,5,37],bajar=32,lado=-17,cabeza=-17,barbilla=-2,ladeo=-3,giro=-4),
 'retroceder':pose(palma=1,hombro_luz=[-8,-7,7],codo_luz=-34,muneca_luz=[0,12,15],hombro_libre=[-51,20,-8],codo_libre=62,muneca_libre=[-49,2,59],torso=-7,bajar=105,lado=-29,inclinacion=-5,giro=11,cabeza=-8,barbilla=-1,ladeo=4),
 'dudar':pose(cabeza=-7,ladeo=-7,barbilla=5),
 'sobresalto':pose(cabeza=-13,ladeo=2,barbilla=-9,torso=-2,bajar=12),
 'mirar':pose(cabeza=4,ladeo=0,barbilla=-2)}
def check(seq):
 if not isinstance(seq,list) or not seq:raise ValueError('Lista de claves vacía')
 last=-1
 for key in seq:
  if not isinstance(key,dict) or set(key)-{'f','pose','cara','ojos','parpado','ajustes'}:raise ValueError('Clave desconocida')
  if type(key.get('f'))!=int or key['f']<=last or key['f']>100000:raise ValueError('Orden de fotogramas')
  last=key['f']
  if key['pose'] not in POSES or key['cara'] not in FACES:raise ValueError('Pose o expresión desconocida')
  for n,lo,hi in [('ojos',-9,9),('parpado',0,1)]:
   if not lo<=key.get(n,0)<=hi:raise ValueError(n)
  for k,v in key.get('ajustes',{}).items():
   if k not in BASE or np.shape(v)!=np.shape(BASE[k]) or not np.isfinite(v).all():raise ValueError('Ajuste '+k)
   if k=="palma" and not 0<=v<=1:raise ValueError(k)
   if abs(np.asarray(v)).max()>180:raise ValueError('Ángulo excesivo')
   if k in ('bajar','lado','cabeza','ladeo','barbilla') and not {'bajar':(0,150),'lado':(-45,45),'cabeza':(-60,60),'ladeo':(-25,25),'barbilla':(-22,25)}[k][0]<=v<={'bajar':150,'lado':45,'cabeza':60,'ladeo':25,'barbilla':25}[k]:raise ValueError(k)
def at(seq,i):
 check(seq)
 a=next((k for k in reversed(seq) if k['f']<=i),seq[0]);b=next((k for k in seq if k['f']>=i),seq[-1])
 u=0 if a==b else (i-a['f'])/(b['f']-a['f']);u=u*u*(3-2*u)
 def mix(x,y):return (np.array(x)*(1-u)+np.array(y)*u).tolist()
 A={**POSES[a['pose']],**a.get('ajustes',{})};B={**POSES[b['pose']],**b.get('ajustes',{})}
 c={k:mix(A[k],B[k]) for k in A}
 e=mix(FACES[a['cara']],FACES[b['cara']]);e[-1]=round(e[-1])
 return c,e,mix(a.get('ojos',0),b.get('ojos',0)),mix(a.get('parpado',0),b.get('parpado',0))
