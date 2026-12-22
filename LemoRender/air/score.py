"""Pasillo 304. Procedural stereo mix for the 16 Hz sequence."""
import sys
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
rate=48000
rng=np.random.default_rng(304)
t=np.arange(rate*35//4)/rate
mix=np.zeros((len(t),2))
pi=2*np.pi
def env(x,a,b):
 return np.clip((x-a)/(b-a),0,1)
def noise(lo,hi):
 v=sosfilt(butter(3,[lo,hi],fs=rate,btype='bandpass',output='sos'),rng.standard_normal(len(t)))
 return v/v.std()
def add(v,pan=0):
 mix[:]+=v[:,None]*np.sqrt([1-pan,1+pan])
def pulse(start,atk,dec):
 x=t-start
 return env(x,0,atk)**2*np.exp(-np.maximum(x-atk,0)/dec)
def room(t0,f,vol,p):
 x=t-t0
 for ratio,level,dec in [(1,1,.31),(1.61,.66,.15),(2.3,.45,.19),(4.8,.22,.06),(6.33,.21,.089)]:
  add(vol*level*pulse(t0,.003,dec)*np.sin(pi*f*ratio*x),p)
 add(.35*vol*noise(200,4600)*pulse(t0,.002,.016),p)
# Ventilation and fluorescent fixtures
flicker=1-.81*env(t,1.17,1.19)*env(t,1.34,1.26)
for p in (-.56,.56):
 add(.013*noise(86,212)+.006*noise(410,1690)+.002*noise(3000,6600),p)
 add(.008*noise(780,830)*flicker,p)
for f,a in [(55,.031),(56,.025),(120,.039),(240,.012),(360,.006)]:
 add(a*np.sin(pi*f*t+.32*np.sin(3*t))*flicker)
room(1.188,86,.25,.56)
room(1.321,124,.121,.57)
for start,atk,dec,p in [(2.53,.28,.16,-.29),(3.12,.27,.34,-.29),(3.78,.16,.17,-.11)]:
 add((.046*noise(530,1160)+.018*noise(1550,3500))*pulse(start,atk,dec),p)
for start,p in [(.55,-.44),(3.1,.68),(4.54,-.45),(4.88,-.22),(5.32,.4)]:
 x=np.maximum(t-start,0)
 add(.12*pulse(start,.002,.042)*np.sin(pi*(856*x+511*(x-.016*(1-np.exp(-x/.016)))))+.022*noise(1340,5200)*pulse(start,.001,.019),p)
 add(.077*np.sin(5240*x)*pulse(start+.043,.004,.025),p*.6)
for f in (73,110,146,221,443):
 add(.033*env(t,3.36,6.18)*np.sin(pi*(f*t+1.7*(t-3)**2)),.32)
add(.038*noise(250,1440)*env(t,5.66,6.26)**2,.06)
room(6.16,175,.125,.35)
mix*=env(t,6.29,6.19)[:,None]
x=np.maximum(t-6.5,0)
add(.37*np.sin(pi*(57*x+6.15*(1-np.exp(-15*x))))*pulse(6.5,.009,.48))
add((.105*noise(90,880)+.041*noise(1000,4800))*pulse(6.5,.012,.162))
for f in (91,137,181,274,279,551,940):
 add(.056*pulse(6.5,.037,.79)*np.sin(pi*(f*x-3*x*x)),rng.uniform(-.5,.5))
add(.071*noise(460,820)*pulse(7.14,.43,.36),.24)
for c in range(2):
 z=t[:rate*2];ir=rng.normal(size=len(z))*np.exp(-z*4.7)*env(z,.021,.047)
 ir*=.345/np.linalg.norm(ir)
 for sec,amp in [(.034,.13),(.059,.10),(.094,.076),(.131,.061)]:ir[int(rate*sec)+43*c]+=amp
 mix[:,c]+=fftconvolve(mix[:,c],ir)[:len(t)]
mix*=(env(t,0,.052)*env(t,8.75,8.06)*(1-.88*env(t,6.22,6.32)*env(t,6.50,6.49)))[:,None]
mix=np.tanh(2.0*mix)
write(sys.argv[1],rate,(mix*27200/abs(mix).max()).astype('int16'))
