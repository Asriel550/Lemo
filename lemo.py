"""Lemo 1.0 · Orquestador de imagen, actuación, voz, sonido y entrega."""
from pathlib import Path
import sys,time,os,json,subprocess as sp,shutil,argparse,fcntl
from core import plan,visual,speech
root=Path(__file__).resolve().parent
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('command',choices=['version','plan','build','voice','visual','edit'])
    arg.add_argument('project',nargs='?',type=Path,default=root/'proyectos/304')
    arg.add_argument('--force',action='store_true')
    a=arg.parse_args()
    if a.command=='version':
        print('Lemo 1.0.0 / '+sp.check_output([visual.ENGINE/'bin/lemo','version'],text=True).strip());return
    f=a.project.resolve();m=plan.load(f);start=time.monotonic()
    if a.command=='plan':
        for shot in m['shots']: print(shot['id'],shot['in']/16,shot['out']/16,shot['accion'])
        return
    lock=(f/'.lemo.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    info=dict(version='1.0.0',renderer='0.6.0',plan=visual.signature(m))
    if a.command in ('build','edit','voice'):
        wav,meta,hit=speech.narration(f,m)
        info['voz']=dict(**meta,cached=hit,seconds=round(time.monotonic()-start,3))
        print('Gemini',info['voz'],flush=True)
        if a.command=='voice':return
    os.environ.pop('GEMINI_API_KEY',None)
    work,metrics=visual.run(m,f,a.force,**({'only_cache':True} if a.command=='edit' else {}))
    info['visual']=metrics
    if a.command=='visual':return
    from core.finish import deliver
    deliver(f,m,work,wav,info,start)
if __name__=='__main__':main()
