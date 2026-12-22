"""Cut at speech pauses, fit voice to picture, preserve the original scare cue."""
from pathlib import Path
import os,shutil,subprocess as sp,sys,wave,math,json
import numpy as np
from scipy.signal import butter,sosfilt,resample_poly
from scipy.io.wavfile import write
from core.visual import ENGINE
from core.v13 import words
RATE=48000
def save(d,v):
    write(d,RATE,np.rint(np.clip(v,-.999,.999)*32767).astype('<i2'))
def read(f):
    with wave.open(str(f)) as w:
        assert w.getsampwidth()==2
        a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768.
        return resample_poly(a.reshape(-1,w.getnchannels()),RATE,w.getframerate(),axis=0)
def db(v):return 20*math.log10(max(1e-6,float(v)))
def rms(x):return db(np.sqrt(np.mean(x*x)))
def align(folder,m,wav,dest):
    os.environ['BLOCKY_FFMPEG']=shutil.which('ffmpeg')
    text='\n'.join(q['texto'] for q in m['guion'])
    script=words.script_words(text)
    if (folder/'timings.json').exists():
        aligned=words.align(script,words.read_timings(str(folder/'timings.json')),words.wav_duration(str(wav)))
        analysis={'manual':True}
    else:
        aligned,analysis=words.offline_align(script,str(wav))
    raw=read(wav)[:,0]
    if len(aligned)!=len(script):raise ValueError('Alineación incompleta')
    duration=(m['shots'][-1]['out']+m['negro'])/16
    voice=np.zeros(round(duration*RATE));labels=[];book=[];cursor=0;fx=[]
    for ai,q in enumerate(m['guion']):
        count=len(q['texto'].split());part=aligned[cursor:cursor+count]
        lo=part[0]['s'];hi=part[-1]['e']
        before=aligned[cursor-1]['e'] if cursor else 0.
        after=aligned[cursor+count]['s'] if cursor+count<len(aligned) else len(raw)/RATE
        if cursor and lo-before<.035:raise ValueError('Falta una pausa para cortar la toma. Revisa timings.json')
        a=max(0,lo-.067,(before+lo)/2);b=min(hi+.095,(after+hi)/2)
        clip=raw[round(a*RATE):round(b*RATE)].copy()
        space=q['end']-q['start']
        tempo=max(1.,(hi-lo)/space)
        if tempo>1.26:raise ValueError(f'La frase {ai+1} requiere más tiempo de pantalla')
        if tempo>1.002:
            clip=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'rubberband=tempo={tempo}:pitch=1','-f','f32le','-'],input=clip.astype('<f4').tobytes()),'<f4').astype(float)
        else:tempo=1.
        offset=max(0,q['start']-(lo-a)/tempo)
        start=round(offset*RATE);finish=start+len(clip)
        if finish>len(voice) or len(clip)<RATE*.1:raise ValueError('Voz fuera de la mezcla')
        fade=min(220,len(clip)//3)
        clip[:fade]*=np.linspace(0,1,fade);clip[-fade:]*=np.linspace(1,0,fade)
        level=rms(clip)
        if level< -51:raise ValueError('Locución demasiado baja o vacía')
        gain=min(m['audio']['voz_db']-level,-2.5-db(abs(clip).max()))
        voice[start:finish]+=clip*10**(gain/20)
        items=[dict(w=k['w'],s=round(offset+(k['s']-a)/tempo,4),e=round(offset+(k['e']-a)/tempo,4)) for k in part]
        fx.append(dict(start=items[0]['s'],end=items[-1]['e'],tempo=round(tempo,4),gain_db=round(gain,3)))
        book.extend(items);cursor+=count
        idx=0
        for line in q['sub']:
            end=idx+len(line.split())
            right=items[end]['s'] if end<count else min(q['end'],items[-1]['e']+.26)
            labels.append(dict(text=line,start=items[idx]['s'],end=round(right,4)))
            idx=end
    (dest/'palabras.json').write_text(json.dumps(book,indent=2,ensure_ascii=False))
    (dest/'guion.txt').write_text(text+'\n')
    save(dest/'voz.wav',voice)
    return voice,labels,dict(alineacion=analysis,frases=fx)
def mix(f,m,wav,out):
    voice,caps,report=align(f,m,wav,out)
    sound=m['audio']
    if sound['ambiente']=='pasillo304':
        sp.run([sys.executable,ENGINE/'air/score.py',out/'ambiente.wav'],check=True)
        bed=read(out/'ambiente.wav')
    else:
        audio=(f/sound['ambiente']).resolve()
        if not audio.is_relative_to(f.resolve()):raise ValueError('Audio externo al proyecto')
        bed=read(audio)
    if bed.shape[1]==1:bed=np.repeat(bed,2,axis=1)
    if bed.shape[1]!=2:raise ValueError('Se espera ambiente mono o estéreo')
    if len(bed)<len(voice):bed=np.pad(bed,((0,len(voice)-len(bed)),(0,0)))
    bed=bed[:len(voice)]
    t=np.arange(len(voice))/RATE;mask=np.zeros(len(t))
    for fx in report['frases']:
        fade=np.interp(t,[fx['start']-.13,fx['start']-.018,fx['end']+.03,fx['end']+.26],[0,1,1,0])
        mask=np.maximum(mask,fade)
    bed=bed*10**((sound['base_db']+mask[:,None]*sound['duck_db'])/20)
    result=bed+voice[:,None]
    gain=min(0,-1.6-db(abs(result).max()));result*=10**(gain/20)
    save(out/'mezcla.wav',result)
    report.update(pico_dbfs=round(db(abs(result).max()),3),voz_sobre_fondo_db=round(rms(voice[mask>.9])-rms(bed[mask>.9]),2),duracion=len(result)/RATE)
    return caps,report
