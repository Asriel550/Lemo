from pasillo import *
def ease(t):
 t=min(1,max(0,t))
 return t*t*(3-2*t)
def render(i,w,samples,name,still=False):
 t=i/16
 close=ease((t-2.75)/.72); blink=max(0,1-abs(i-47)/1.65)
 dim=.035 if i in [27,28,30,75,76,77,78,79,80] else 1
 hall(t,dim)
 if i<79: (simple if i<61 and not still else visitor)(.28,5.83,.49-.81*ease((t-1.02)/.85))
 else:
  visitor(-.475,1.31,.0+.29*ease((i-81)/19))
  light((-.58,.75,1.606),(-.38,1.3,1.82),'ffba7b',.55,.26)
 body(-.315,0,10-16*close+1.4*sin(t*2.45),33+4*sin(t*2)-81*close,4-10*ease((t-2.62)/.13),blink,t)
 if i<34:
  eye=(.12+.022*t,-3.26+.465*t,1.15+.127*t);aim=(-.085,0,1.1+.123*t);fov=46-1.1*t;ap=0
 elif i<61:
  v=t-2.125
  eye=(.14-.29*v,-1.021+.13*v,1.60+.045*v);aim=(-.296-.053*v,-.029,1.618+.035*v);fov=32;ap=.004
 else:
  v=t-3.8125
  eye=(-.61-.041*v,-.74+.18*v,1.69-.025*v);aim=(.125+.147*ease((i-75)/8),4.1,1.53+.059*v+.072*ease((i-75)/8));fov=34-1.55*v;ap=.002
 if still:
  eye,aim,fov,ap=[
 ((.14,-1.021,1.60),(-.296,-.029,1.618),32,.006),
 ((.13,-3.26,1.15),(-.085,0,1.10),46,0),
 ((.11,-1.83,1.465),(-.115,0,1.37),43,.001),
 ((-.65,-.41,1.703),(.01,3,1.743),31,.003)
 ][int(still)-1]
 lines.extend(['camera('+p(eye)+','+p(aim)+',fov='+f(fov)+',aperture='+f(ap)+',focus='+f(dist(eye,aim))+')',f'render(size=({w},{w*16//9}),spp={samples},bounces={3 if still else 2},threads=8,ground=false,bloom=.22,lens=.19)'])
 Path(name+'.pipe').write_text('\n'.join(lines))
 sp.run(['./bob','eval','--render',name+'.png',name+'.pipe'],stdout=open(name+'.log','w'),check=True)
 lines.clear()
if __name__=='__main__':
 for i in range(*map(int,sys.argv[1:3])):
  render(i,int(sys.argv[3]),int(sys.argv[4]),'f/%03d'%i)
