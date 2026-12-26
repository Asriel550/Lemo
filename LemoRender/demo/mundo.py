import sys,os,random,re,tempfile,json
from pathlib import Path
D=Path.cwd()
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/s) for s in ['demo/model','air','casting']]
from geo import *
from factory import rope,orb,loop,tuft
import plates,volume
def S(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def G(t,at,r):return exp(-((t-at)/r)**2)
from concurrent.futures import ProcessPoolExecutor
import time
for name,a,b in [t.split() for t in '''skin f5ba95 db9275
mejilla d58b6f b56d5c
lips c55a48 a03a37
pink df895e bb6042
ink 221923 0e0b14
curl 522d29 221a20
aub 75412c 31202b
eye 624427 522415
salt 525059 312e3b
grey 9c9087 605960
knit 62223a 3b1424
cap e53724 a01b16
sun ffc223 e47506
gold ffc451 98551d
teal 268389 205565
tile 33566a 102836
oak 7a4732 352029
wall 345868 0f2431
iron 424457 161723
wood bc7651 5e3729
soft fde4b5 be9162
water 275373 09273e
stone 60616a 252635
green 44895b 195356
red 8c1519 421829'''.splitlines()]:
 mat(name,a,b,99 if name in 'skin knit curl cap sun salt pink lips soft' else 14,.21 if name in ('water','gold','eye') else .56,.52 if name in ('gold','water') else 0)
for k,h,t in [('white','fff3de',.16),('pin','fff6cd',3),('hot','ff9139',4),('cold','62dcfe',1.8),('night','123355',.46),('far','477599',.22),('day','66cdf1',1.1),('light','ff6623',2),('dim','f6b351',.48),('sky','ffa875',1.06)]:mat(k,h,gl=t)
def B(m,x,y,z,a,b,c,r=None):box((x,y,z),(a,b,c),m,r)
def O(m,x,y,z,a,b,c):ball((x,y,z),(a,b,c),m,n=2)
def C(m,x,y,z,r,h,v=None,n=18):cyl((x,y,z),r,h,m,n,v)
def L(x,y,z,xx,yy,zz,color,pw,s):light((x,y,z),(xx,yy,zz),color,round(pw,4),s)
