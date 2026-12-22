"""Master the clean reference and the directed cut from the very same frames."""
from pathlib import Path
import subprocess as sp,sys,time,json,tempfile,os,shutil
from core import audio,subs,visual
from core.director import regional

def dump(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def video(m,work,d,clean=False):
    n=m['shots'][-1]['out']
    filters=[f"drawbox=w=iw:h=ih:t=fill:c=black:enable='between(n,{a},{b-1})'" for a,b in m['apagones']]
    filters+=['hqdn3d=0.88:0.75:1.28:1.05','scale=720:1280:flags=lanczos','setsar=1']
    if m['fundido']:
        filters.append('fade=t=out:s=%d:n=%d'%(n-m['fundido'],m['fundido']))
    if m['negro']:filters.append('tpad=stop_mode=add:stop=%d:color=black'%m['negro'])
    filters+=['fps=32','format=yuv420p']
    if not clean:filters.append('ass=titulos.ass:fontsdir=fonts')
    name='limpio.mp4' if clean else 'render.mp4'
    cmd=['ffmpeg','-y','-nostdin','-loglevel','error','-filter_threads','3','-filter_complex_threads','3',
        '-framerate','16','-i',work/'beauty/%03d.png','-i','ambiente.wav' if clean else 'mezcla.wav',
        '-vf',','.join(filters),'-c:v','libx264','-threads','5','-preset','fast','-crf','19','-c:a','aac',
        '-b:a','192k','-movflags','+faststart','-t',str((n+m['negro'])/16),name]
    sp.run(cmd,cwd=d,check=True)
    return d/name

def check(m,d,film):
    streams=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_entries',
        'stream=codec_name,width,height,duration,nb_frames,r_frame_rate,sample_rate','-of','json',film]))['streams']
    v,a=streams;n=m['shots'][-1]['out']+m['negro']
    if (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']),a['sample_rate'])!=(720,1280,'32/1',2*n,'48000'):
        raise ValueError('Formato de salida inesperado')
    if any(abs(float(t['duration'])-n/16)>.024 for t in streams):raise ValueError('Desfase entre sonido y vídeo')
    shots=[{'id':s['id'],'in':2*s['in'],'out':2*s['out']} for s in m['shots']]
    if m['negro']:shots.append({'id':'negro','in':shots[-1]['out'],'out':2*n})
    dump(d/'timeline.json',dict(fps=32,shots=shots))
    motion=[{'id':s['id'],'in':s['in']//2,'out':s['out']//2} for s in shots]
    dump(d/'timeline-motion.json',dict(fps=16,stride=2,shots=motion))
    qc=regional.scan(film,d/'timeline-motion.json')
    qc['fps']=16
    for issue in qc['issues']:
        issue['apagón_programado']=any(l-1<=issue['frame']<=r+1 for l,r in m['apagones'])
    digest=sp.check_output(['ffmpeg','-v','error','-xerror','-i',film,'-map','0:v','-map','0:a','-f','streamhash','-hash','sha256','-'],text=True)
    return dict(streams=streams,regional=qc,sha256=visual.digest(film),decoded=digest.splitlines())

def deliver(f,m,work,wav,info,start):
    last=time.monotonic()
    with tempfile.TemporaryDirectory(dir=f,prefix='.ensamblaje-') as td:
        d=Path(td).resolve()
        labels,report=audio.mix(f,m,wav,d)
        subs.burn(labels,d)
        info.update(mezcla=report,subtitulos=labels)
        info['mix_seconds']=round(time.monotonic()-last,3);last=time.monotonic()
        if m.get('verificar_304'):
            ref=json.loads((visual.ROOT/'proyectos/304/referencia.json').read_text())['mp4']
            clean=video(m,work,d,True)
            info['limpio_sha256']=visual.digest(clean)
            info['limpio_identico']=info['limpio_sha256']==ref
            info['clean_seconds']=round(time.monotonic()-last,3);last=time.monotonic()
        film=video(m,work,d)
        info['encode_seconds']=round(time.monotonic()-last,3);last=time.monotonic()
        info['final']=check(m,d,film)
        info['qa_seconds']=round(time.monotonic()-last,3)
        info['total_seconds']=round(time.monotonic()-start,3)
        if info['plan']!=visual.signature(json.loads((f/'montaje.json').read_text())):
            raise RuntimeError('El montaje cambió durante la producción')
        dump(d/'informe.json',info)
        target=f/'out'
        if target.exists() and (target.is_symlink() or not (target/'informe.json').is_file()):
            raise RuntimeError('La carpeta out no es una salida reconocida de Lemo')
        with tempfile.TemporaryDirectory(dir=f,prefix='.rollback-') as tmp:
            previous=Path(tmp)/'out'
            if target.exists():target.rename(previous)
            try:d.rename(target)
            except BaseException:
                if previous.exists() and not target.exists():previous.rename(target)
                raise
    print(target/'render.mp4',info['total_seconds'],'s',flush=True)
