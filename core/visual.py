"""0.6 adapter. No generated frame or layer is part of the installed engine."""
from pathlib import Path
import os,sys,subprocess as sp,json,tempfile,time,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
ENGINE=ROOT/'LemoRender'
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def signature(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def timeline(m):
    return [dict(source=s['source']+i-s['in'],actor=s.get('actor',m['actor']),preset=s.get('perfil',m['perfil']),settings=s.get('air',{})) for s in m['shots'] for i in range(s['in'],s['out'])]
def dependencies():
    deps=[Path(__file__),ENGINE/'bin/lemo-render',ENGINE/'bin/airpass']
    for sub in ['air','demo/model','actor','casting']:
        deps.extend(p for p in (ENGINE/sub).rglob('*') if p.is_file() and p.suffix in ('.py','.png','.json','.obj'))
    return {str(p.relative_to(ROOT)):digest(p) for p in sorted(deps)}
def inventory(path,mode,n):
    files={}
    for i in range(n):
        if mode=='plates':
            d=path/f'{i:03d}'
            names=['camera.json','scene.obj','raw.png','g.id.png','g.depth.png','shot.txt']
            if json.loads((d/'camera.json').read_text())['wet']:names.append('mirror.png')
            for name in names:files[f'{i:03d}/'+name]=digest(d/name)
        else:
            name=f'{i:03d}.png';files[name]=digest(path/name)
    return files
def child(args):
    name,plan,wd,which=args
    m=json.loads(Path(plan).read_text());indices=list(map(int,which.split(',')))
    seq=timeline(m);wd=Path(wd);dest=wd/name;dest.mkdir(exist_ok=True)
    sys.path.insert(0,str(ENGINE/'air'))
    import scene,sequence,volume
    if name=='plates':
        def draw(i,w,s,t):
            info=seq[i]
            return scene.design(info['source'],w,s,t,info['actor'])
        sequence.frames_cached(indices,dest,draw,scene.L.performer.mouth_texture,m['width'],m['spp'],m['threads'])
    else:
        with sp.Popen([ENGINE/'bin/airpass','--stream'],stdin=sp.PIPE,stdout=sp.PIPE) as worker:
            for i in indices:
                a=seq[i]
                volume.render(wd/'plates'/f'{i:03d}',dest/f'{i:03d}.png',a['source'],volume.controls(a['preset'],a['settings']),m['threads'],worker=worker)
                print(i,flush=True)
            worker.stdin.close()
            if worker.wait():raise RuntimeError("Error de atmósfera")
def run(m,folder,force=False,only_cache=False):
    start=time.monotonic()
    seq=timeline(m);n=len(seq);stats={};dep=dependencies()
    platekey=signature([m['renderer'],m['width'],m['spp'],[(s['source'],s['actor']) for s in seq],dep])
    key=signature([platekey,seq])
    work=folder/'cache'/platekey
    work.mkdir(exist_ok=True,parents=True)
    plan=work/'plan.json';plan.write_text(json.dumps(m))
    for mode,token in [('plates',platekey),('beauty',key)]:
        t=time.monotonic();target=work/mode;index=work/(mode+'.json')
        hit=False
        if not force and index.is_file():
            try:
                entry=json.loads(index.read_text())
                hit=entry['key']==token and entry['files']==inventory(target,mode,n)
            except (OSError,KeyError,ValueError):pass
        if not hit:
            if only_cache:raise RuntimeError('Falta una caché válida para editar. Ejecuta build.')
            print('Render',mode,n,flush=True)
            with tempfile.TemporaryDirectory(dir=work) as td:
                tmp=Path(td)
                if mode=='beauty':(tmp/'plates').symlink_to(work/'plates',target_is_directory=True)
                jobs=[]
                try:
                    for j in range(min(m['jobs'],n)):
                        ids=','.join(map(str,range(j,n,m['jobs'])))
                        log=work/f'{mode}{j}.log'
                        with log.open('w') as f:
                            p=sp.Popen([sys.executable,__file__,mode,plan,tmp,ids],stdout=f,stderr=sp.STDOUT,env=dict(os.environ,OMP_THREAD_LIMIT=str(m['threads'])))
                        jobs.append((p,log))
                    for p,log in jobs:
                        if p.wait():raise RuntimeError(log.read_text()[-1900:])
                finally:
                    for p,_ in jobs:
                        if p.poll() is None:p.terminate()
                        p.wait()
                entry=dict(key=token,files=inventory(tmp/mode,mode,n))
                if dep!=dependencies():raise RuntimeError('El motor cambió durante el cálculo')
                if target.exists():shutil.rmtree(target)
                (tmp/mode).rename(target)
                index.write_text(json.dumps(entry,indent=1))
            force=True
        stats[mode]=dict(cached=hit,seconds=round(time.monotonic()-t,3),files=len(entry['files']))
        print(mode,stats[mode],flush=True)
    if m.get('verificar_304'):
        expected=json.loads((ROOT/'proyectos/304/referencia.json').read_text())['frames']
        if expected!=entry['files']:raise RuntimeError('Las imágenes difieren del Pasillo 304 de referencia')
        stats['coinciden_06']=len(expected)
    stats['seconds']=round(time.monotonic()-start,3)
    return work,stats
if __name__=='__main__':child(sys.argv[1:])
