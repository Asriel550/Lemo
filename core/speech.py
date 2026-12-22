"""One direct Gemini request per changed narration. Never substitute another voice."""
import json,os,hashlib,wave,io
from pathlib import Path
from tts import narrar
def request(model):
    config=model["voz"]
    profiles=json.loads(Path(narrar.__file__).with_name("perfiles.json").read_text())
    voice=profiles[config["perfil"]]
    if not voice.startswith("voice_"): raise ValueError("Perfil de voz desconocido")
    script="\n".join(cue["texto"] for cue in model["guion"])
    body=narrar.make_payload(script,voice)
    body["input"][0]["content"][0]["annotations"][0]["style"]=config["estilo"]
    return body,voice
def narration(folder,model):
    body,voice=request(model)
    key=hashlib.sha256(json.dumps(body,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    dest=folder/'tomas'
    dest.mkdir(exist_ok=True)
    wav=dest/(key+'.wav')
    info=wav.with_suffix('.json')
    if wav.exists() and info.exists():
        meta=json.loads(info.read_text())
        if meta['sha256']==hashlib.sha256(wav.read_bytes()).hexdigest() and meta['solicitud']==key:
            return wav,meta,True
    token=narrar.load_key()
    audio=narrar.synthesize(body,token)
    with wave.open(io.BytesIO(audio)) as t:
        meta=dict(modelo=body["model"],voz=voice,solicitud=key,segundos=t.getnframes()/t.getframerate(),sha256=hashlib.sha256(audio).hexdigest())
    tmp=wav.with_suffix('.part')
    tmp.write_bytes(audio)
    tmp.replace(wav)
    info.write_text(json.dumps(meta,indent=2))
    return wav,meta,False
