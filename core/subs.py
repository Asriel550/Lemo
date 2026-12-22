"""Render actual glyphs and correct the centre of the visible ink."""
from pathlib import Path
import numpy as np,subprocess as sp,shutil
from core.visual import ROOT
HEADER="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Lemo,Liberation Serif,54,&H00E9F7FF,&H00E9F7FF,&H000D090A,&H80201510,0,0,0,0,100,100,0,0,1,2.6,1.6,8,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
def clock(t,srt=False):
    scale=1000 if srt else 100;whole,sub=divmod(round(t*scale),scale)
    h,x=divmod(whole,3600);m,s=divmod(x,60)
    if srt:return f'{h:02}:{m:02}:{s:02},{sub:03}'
    return f'{h}:{m:02}:{s:02}.{sub:02}'
def output(caps,path,preview=False):
    lines=[HEADER]
    for i,c in enumerate(caps):
        a,b=(i,i+1) if preview else (c['start'],c['end'])
        pos=r'{\an8\pos(%d,108)\fs%d}'%(c['x'],c['size'])
        lines.append(f"Dialogue: 0,{clock(a)},{clock(b)},Lemo,,0,0,0,,{pos}{c['text']}\n")
    path.write_text(''.join(lines))
def measure(caps,d):
    output(caps,d/'proof.ass',True)
    buf=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-f','lavfi','-i',f'color=black:size=720x1280:rate=1:duration={len(caps)}','-vf','ass=proof.ass:fontsdir=fonts,crop=720:240:0:0','-pix_fmt','gray','-f','rawvideo','-'],cwd=d)
    for c,frame in zip(caps,np.frombuffer(buf,np.uint8).reshape(len(caps),240,720)):
        y,x=np.where(frame>110)
        if not len(x):raise ValueError('Rótulo invisible')
        c['bbox']=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
def burn(caps,d):
    shutil.copytree(ROOT/'fonts',d/'fonts')
    for c in caps:c.update(x=360,size=54)
    for _ in range(5):
        measure(caps,d);ok=True
        for c in caps:
            l,t,r,b=c['bbox'];w=r-l+1
            if w>622:
                c['size']=int(c['size']*607/w)
                if c['size']<37:raise ValueError('Divide el subtítulo largo')
                ok=False
            elif abs(l+r-719)>2:
                c['x']-=round((l+r-719)/2);ok=False
            if t<90 or b>185:raise ValueError('Rótulo fuera del área superior')
        if ok:break
    if not ok:raise ValueError('Centrado incorrecto')
    (d/'proof.ass').unlink()
    output(caps,d/'titulos.ass')
    (d/'titulos.srt').write_text(''.join(f"{i+1}\n{clock(q['start'],True)} --> {clock(q['end'],True)}\n{q['text']}\n\n" for i,q in enumerate(caps)))
