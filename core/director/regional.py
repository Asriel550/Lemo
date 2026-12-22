"""Low-cost, shot-aware heuristics. Shared with the classic luminance pass."""
import json
from pathlib import Path
import subprocess, sys, time
import numpy as np

def regions(y,shots,fps):
    start=time.perf_counter()
    if y.shape!=(sum(s['out']-s['in'] for s in shots),160,90):
        raise ValueError('Secuencia no corresponde al montaje')
    # Compare 12 regional means. No temporal filter may straddle an edit.
    d=np.abs(np.diff(y,axis=0)).reshape(len(y)-1,4,40,3,30).mean(axis=(2,4))
    cursor=0
    issues=[]
    for s in shots:
        end=cursor+s['out']-s['in']
        local=d[cursor:end-1]
        if len(local)>=3:
            lo=np.minimum(local[:-2],local[2:])
            hi=np.maximum(local[:-2],local[2:])
            mid=local[1:-1]
            frozen=(mid<lo*.1)&(lo>2)
            jump=(mid>hi*6)&(mid>24)
            for kind,mask,count in [('posible tirón',frozen,4),('cambio brusco',jump,2)]:
                for idx in np.flatnonzero(mask.sum(axis=(1,2))>=count):
                    k=int(idx)+cursor+2
                    issues.append(dict(shot=s['id'],frame=k,seconds=round(k/fps,3),reason=kind,
                                   zones=np.flatnonzero(mask[idx]).tolist()))
        cursor=end
    return dict(frames=len(y),issues=issues,seconds=round(time.perf_counter()-start,5))

def scan(file,timeline):
    model=json.loads(Path(timeline).read_text())
    t=time.perf_counter()
    stride=int(model.get('stride',1))
    pick="select='not(mod(n,%d))',"%stride if stride>1 else ''
    cmd=['ffmpeg','-v','error','-xerror','-i',str(file),'-an','-vf',pick+'scale=90:160:flags=area',
         '-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-']
    # Three previous frames preserve the four-frame detector at each boundary.
    # A new shot clears the carry. Memory stays bounded even for a single long take.
    cursor=0; issues=[]; cpu=0.
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as ff:
        try:
            for shot in model['shots']:
                left=shot['out']-shot['in']; carry=b''
                while left>0:
                    n=min(left,96); size=160*90
                    chunk=ff.stdout.read(n*size)
                    if len(chunk)!=n*size:raise ValueError('Faltan cuadros de '+shot['id'])
                    y=np.frombuffer(carry+chunk,np.uint8).reshape(-1,160,90).astype('f')
                    part=regions(y,[dict(id=shot['id'],**{'in':0,'out':len(y)})],model['fps'])
                    cpu+=part['seconds']
                    for issue in part['issues']:
                        issue['frame']+=cursor-len(carry)//size
                        issue['seconds']=round(issue['frame']/model['fps'],3)
                        issues.append(issue)
                    carry=chunk[-3*size:];cursor+=n;left-=n
            if ff.stdout.read(1):raise ValueError('Cuadros extra')
        finally:
            ff.stdout.close()
    if ff.returncode:raise ValueError('Decodificación incompleta')
    out=dict(frames=cursor,issues=issues,seconds=round(cpu,5))
    out['includingDecodeSeconds']=round(time.perf_counter()-t,4)
    return out

if __name__=='__main__':
    print(json.dumps(scan(sys.argv[1],sys.argv[2]),ensure_ascii=False))
