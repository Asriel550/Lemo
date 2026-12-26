"""Máscara facial de planos continuos y cabello en láminas. Escala local en mm."""
from mundo import *
mat('marfilojo','f8ece3','e4d4c9',80,.8,0,.14)
mat('cafe','472526','100f1c',130,.7)
mat('cobreojo','ab613a')
mat('sombraojo','a25b50','763841',120)
mat('sombra2','db916e','cc7a66',156)
mat('polvo','ecad88','dd9469',113)
mat('coral','bc5b50')
mat('rubor','eaa17f','db896f',120)
mat('brillo','ffe1b1',gl=.34)
mat('pelo0','251724','100f1f',33)
mat('pelo1','442431','231725',87)
mat('pelo2','5d3333','361926',74)
mat('pelo3','875444','4d2330',72)
def cara(act):
 spec=[(-108,19,-69,-43),(-94,47,-78,-30),(-68,66,-81,-15),(-40,77,-85,-8),(-15,83,-90,-4),(4,85,-87,1),(22,86,-91,1),(52,84,-89,3),(86,69,-72,8),(98,41,-42,14)]
 def front(x,z,r=0):
  for p,q in zip(spec,spec[1:]):
   if z<=q[0]:
    t=(z-p[0])/(q[0]-p[0]);w,m,o=[a+t*(b-a) for a,b in zip(p[1:],q[1:])];break
  u=abs(x)/w
  return (x,m+(o-m)*(.29*min(u,.5)+.8*max(0,min(u,.828)-.5)+2.7*max(0,u-.828))-r,z)
 # Pómulos, mandíbula y sienes
 grid('skin',[[front(w*u,z) for u in [-1,-.828,-.5,-.24,0,.24,.5,.828,1]]+[(w*.8,o+34,z),(0,o+56,z),(-w*.8,o+34,z)] for z,w,m,o in spec],True)
 f=act['ojo']
 for s in (-1,1):
  def pt(x,z,r=0):return front(s*x,z,r)
  def band(m,a,b,r):
   grid(m,[[pt(x,z,r) for x,z in row] for row in [a,b]],rev=s<0)
  # Sombras de la órbita, línea inferior e iris recortado entre los párpados.
  ctr=34
  def lid(u,h=0):
   w=max(0,1-u*u)**.73
   return 1+1.45*u+w*(-3+f*(3+9.85*h))
  def row(h,d=0):return [(ctr+18.6*u,lid(u,h)+d*(1-u*u)**.57) for u in np.linspace(-1,1,9)]
  band('sombra2',row(-1,-8),row(1,12),2.7)
  band('sombraojo',row(.46),row(1,7),2.65)
  band('marfilojo',row(-1),row(1),5.2)
  for mat1,r,layer in [('ink',8.75,5.62),('cafe',7.6,6.1),('ink',4.55,6.6)]:
   cx=ctr+act['lado']*s-1.3
   strips=[]
   for q in [-1,1]:
    strip=[]
    for u in np.linspace(-1,1,10):
     x=cx+u*r;v=(x-ctr)/18.6
     z=max(lid(v,-1),min(lid(v,1),-3.4+act['mira']+q*r*sqrt(1-u*u)))
     strip.append((x,z))
    strips.append(strip)
   band(mat1,*strips,layer)
  if f>.36:
   x=cx-s*2.8;z=lid((x-ctr)/18.6,-.08)
   band('brillo',[(x-1.38,z-1.38),(x+1.38,z-1.38)],[(x-1.38,z+1.38),(x+1.38,z+1.38)],7.3)
  band('ink',row(1,-1.6),row(1,3.4),7.5)
  band('lips',row(-1,-1.3),row(-1),5.95)
  tri('ink',pt(44,lid(.57,1),6.5),pt(57,8,6.5),pt(49,2,6.5))
  brow=[(13,22+act['ceja']),(26,23+.45*act['ceja']),(45,23),(57,17)]
  band('pelo0',brow,[(x,z+h) for (x,z),h in zip(brow,[2.1,4.2,3.4,0])],4.3)
  band('rubor',[(28,-17),(46,-21),(64,-14)],[(28,-16),(46,-12),(64,-13)],4.0)
  for j in range(4):
   x=31+j*6;z=-14-3*sin(9*j+s)
   tri('sombraojo',pt(x,z,4.4),pt(x+2,z,4.4),pt(x,z+2,4.4))
  # aletas de nariz
  grid('skin' if s<0 else 'mejilla',[[(0,-90,17),pt(9,17,1)],[(0,-103,-19),pt(12,-20,2)],[(0,-111,-28),pt(14,-30,2)],[(0,-97,-37),pt(9,-36,3)]],rev=s>0)
  tri('sombraojo',(s*4,-103,-34),(s*12,-96,-32),(s*10,-98,-36))
  tri('mejilla',pt(2,-36,2),pt(9,-35,1.9),pt(5,-47,2.6))
 # Labios
 for m,zs,zt,d in [('lips',[0,.8,1,.8,0],[0,4.4,3.3,4.4,0],3),('coral',[0,-3,-6,-3,0],[0,0,0,0,0],3.3),('curl',[0,-.8,-1,-.8,0],[0,.98,1.3,.98,0],4)]:
  grid(m,[[front(x,-57+z+act['curva']*(x/23)**2,d) for x,z in zip([-23,-10,0,10,23],zlist)] for zlist in (zs,zt)])
 cabello(act['seg'])
 pitch=radians(act['nod']);yaw=radians(act['giro']);dist=.017+.093*sin(pitch)
 save('head',(dist*sin(yaw),-.006-dist*cos(yaw),1.53+act['lift']-.09*(1-cos(pitch))),act['giro'],act['roll'],act['nod'])
 loft('skin',[(0,3,1323,51,45),(0,3,1368,37,38),(0,6,1419,34,35),(0,8,1467,41,40)],8)
 save('cuello',(0,0,0))
 from vestuario import jersey
 jersey(act['seg'])
def cabello(sec):
 loft('pelo0',[(0,60,-163,111,67),(0,49,-31,112,72),(0,26,76,104,94),(0,8,105,87,77),(0,14,128,24,28),(0,14,135,2,2)],10)
 def lock(ps,width,palette):
  rows=[]
  for (x,y,z),w in zip(ps,width):
   rows.append([(x+w*u,y+w*v,z+.1*u*w) for u,v in [(-1,.15),(-.45,-.42),(.28,-.55),(1,0),(0,.92)]])
  for j in range(5):
   grid('pelo'+palette[j],[[r[j],r[(j+1)%5]] for r in rows],rev=True)
 for s in [-1,1]:
  for j in range(4):
   w=sin(4*sec+.57*j)*3
   lock([(-25,4+j*13,136), (s*50,-32+j*28,112),(s*86,-26+j*31,72),(s*(94+j*3),-18+29*j,-12),(s*(93+4*j)+w,-17+j*24,-103),(s*(106+j*9)+w,-31+j*24,-215+j*12+7*s)],[12,37,29,24,19,0],['12100','01210','02100','11200'][j])
  lock([(-28,-35,131),(s*38,-67,105),(s*74,-62,63),(s*85,-55,-12),(s*74,-61,-81),(s*69+2*sin(4*sec),-67,-142+s*15)],[9,26,21,15,9,0],'13210')
  lock([(s*68,-58,72),(s*69,-68,29),(s*64,-71,-12),(s*62+sin(3*sec),-70,-57)],[9,8,4,0],'12100')
 for j in [0,1,2]:
  lock([(-34,-28,130),(-24+9*j,-79,99),(15+j*13,-93+j*5,71+j*7),(54+j*10,-84+j*5,40+j*10),(69+j*7,-65+j*2,12+j*9)],[12,27,22,11,0],['12200','13210','12100'][j])
 lock([(-23,-32,127),(-42,-78,91),(-59,-84,54),(-58,-83,6)],[19,25,16,0],'13200')
 lock([(-27,-60,110),(-27,-95,80),(-11,-104,53),(-7,-99,28)],[7,13,6,0],'12100')
