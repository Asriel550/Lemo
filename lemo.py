"""Lemo 1.0 · Orquestador de imagen, actuación, voz, sonido y entrega."""
from pathlib import Path
import sys,time,os,json,subprocess as sp,shutil,argparse,fcntl
from core import plan,visual,speech
root=Path(__file__).resolve().parent
def psx(folder, preview):
    """Renderiza la prueba del muelle y la carta sin usar voz ni red."""
    import tempfile
    output = folder.resolve() / 'out'
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        work = Path(tmp)
        cmd = [sys.executable, visual.ENGINE / 'demo' / 'psx.py']
        sp.run(cmd + (['--preview'] if preview else []), cwd=work, check=True)
        if preview:
            for frame in (work / 'montaje').glob('*.png'):
                frame.replace(output / frame.name)
        else:
            sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-framerate', '24',
                    '-i', 'montaje/%03d.png', '-vf', 'scale=720:1280:out_color_matrix=bt709',
                    '-c:v', 'libx264', '-threads', '4', '-crf', '15', '-pix_fmt', 'yuv420p',
                    '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_primaries', 'bt709',
                    '-movflags', '+faststart', 'psx.mp4'], cwd=work, check=True)
            (work / 'psx.mp4').replace(output / 'psx.mp4')
    print(output)

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('command',choices=['version','plan','build','voice','visual','edit','psx'])
    arg.add_argument('project',nargs='?',type=Path,default=None)
    arg.add_argument('--force',action='store_true')
    arg.add_argument('--preview',action='store_true',help='psx: un PNG por plano en vez del vídeo de 24 fps')
    a=arg.parse_args()
    if a.command=='psx':
        return psx(a.project or root/'proyectos/psx',a.preview)
    if a.preview:arg.error('--preview requiere psx')
    if a.project is None:a.project=root/'proyectos/304'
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
