from math import sin,cos,pi
from cues import BASE
def smooth(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def act(person,t,gain=1):
 # Response to a knock at 0.94 s. The eyes lead, the shoulders follow.
 direction,delay,turn,down,tilt,stop,blink,light={
 'quiet':(-1,.085,18,-1.4,-2.9,1.15,.46,4.5),
 'listen':(1,.23,13,3.1,-4.4,1.35,1.27,-3.2),
 'cautious':(-1,.11,17,1.5,1.9,1.17,1.87,3.8),
 'steady':(1,.17,14,-2.7,1.3,1.23,.76,-2.4)}[person]
 u=t-.94-delay
 S=smooth(u/.102);N=smooth((u-.13)/(.79 if person=='listen' else .62))
 B=smooth((u-.26)/.81);hold=smooth((u-.95)/.52)
 phase=1.8*min(t,stop)+.23*max(0,t-stop)
 c=BASE.copy()
 c.update(torso=1.4+.45*sin(phase)-B*.77,giro=direction*(3.3*B-.54*hold)*gain,
   inclinacion=direction*.48*B,bajar=3+1.4*cos(phase),lado=direction*B*2.,
   cabeza=direction*gain*(turn*N-2.1*hold)-direction*3.8+.72*sin(phase),
   ladeo=-3+gain*(tilt*N+.7*hold),barbilla=-1.1+gain*(down*N-.9*hold)+.33*sin(phase),
   hombro_libre=[-2.2-2*B,1.5,1.2],codo_libre=9+4*B,
   hombro_luz=[-3-1.2*sin(phase)-B*2,-1,light*B],codo_luz=-13+light*B,
   muneca_luz=[6+1.4*sin(phase),-2.2,light*B*.8],palma=.09+.06*B)
 if person=='listen':
  c.update(torso=c['torso']+2.25,hombro_luz=[3,-2,6],codo_luz=-37+B*5,muneca_luz=[8,0,7],codo_libre=20+B*2)
 if person=='steady':
  c.update(hombro_luz=[-6,-3,-2],codo_luz=-2-B*3,muneca_luz=[2,3,8],hombro_libre=[-6,3,1],codo_libre=14)
 if person=='cautious':
  c.update(hombro_luz=[3,1,-6],codo_luz=-24+7*B,muneca_luz=[9,-1,-6],codo_libre=18-3*B)
 eye=direction*(-1.7+gain*(6.45*S-2.74*N+.53*hold))
 close=smooth((t-blink+.083)/.083)*(1-smooth((t-blink)/.108))
 f=1 if person=='quiet' else .73 if person=='steady' else .88
 face=[-.9+gain*(1.85*S-1.14*hold),-1+gain*f*(3.4*S-3.15*hold),-.4+1.1*S-.8*hold,direction*.28+1.7*gain*f*B if person in ('quiet','cautious') else 0,direction*(.38+1.24*N),0]
 face[3]=max(0,face[3])
 return c,face,eye,close
