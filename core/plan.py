import json,re,os
from pathlib import Path
from core.visual import ENGINE
from core.v13.words import norm
def load(folder):
    m=json.loads((folder/'montaje.json').read_text())
    if m['version']!='1.0' or m['renderer']!='pasillo304' or m['fps']!=16:raise ValueError('Adaptador 304 de Lemo 1.0 a 16 fps')
    for k,lo,hi in [('width',90,2160),('threads',1,32),('jobs',1,16),('spp',1,512),('negro',0,64),('fundido',0,64)]:
        if type(m[k])!=int or not lo<=m[k]<=hi:raise ValueError(k)
    if m['width']%9:raise ValueError('Ancho múltiplo de 9')
    last=0;ids=set()
    for shot in m['shots']:
        l,r,a=shot['in'],shot['out'],shot['source']
        if not all(type(k)==int for k in (l,r,a)) or last!=l or r<=l or a<0 or a+r-l>132:raise ValueError('Plano fuera de rango o discontinuo')
        if shot['id'] in ids:raise ValueError('ID de plano duplicado')
        ids.add(shot['id']);last=r
        if shot.get('actor',m['actor']) not in ('irene','tomas','nadia','bruno'):raise ValueError('Actor desconocido')
        if shot.get('perfil',m['perfil']) not in ('deep','night','subtle'):raise ValueError('Perfil de luz desconocido')
    if not last or m['fundido']>last:raise ValueError('Duración')
    for a,b in m['apagones']:
        if not (type(a)==type(b)==int and 0<=a<b<=last):raise ValueError('Apagón fuera del montaje')
    prev=0
    for cue in m['guion']:
        if not prev<=cue['start']<cue['end']<=last/16:raise ValueError('Locución fuera del montaje')
        prev=cue['end']
        labels=cue['sub']
        for sub in labels:
            if not (1<=len(sub.split())<=6) or re.search(r'[^\w ¡!¿?]|_',sub) or sub!=' '.join(sub.split()):raise ValueError('Subtítulo no válido '+sub)
        if [norm(w) for w in cue['texto'].split()]!=[norm(w) for w in ' '.join(labels).split()]:raise ValueError('Voz y rótulos diferentes')
    return m
