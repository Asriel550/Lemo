"""Choose one camera across all requested frames. No shaded render is needed."""
import json,subprocess as sp,sys
from pathlib import Path
def choose(argv,frames,out,minima):
 if not minima:raise ValueError('--select necesita al menos un --require')
 trials=[]
 for camera in ['rostro','medio','cuerpo']:
  dest=out/('check-'+camera)
  r=sp.run([sys.executable,str(Path(__file__).resolve().parent/'run.py'),*argv,'--camera',camera,'--out',str(dest),'--check'],stdout=sp.PIPE,text=True)
  if r.returncode not in (0,2):raise RuntimeError(r.returncode)
  entries=[json.loads(q) for q in r.stdout.splitlines()]
  if [q['frame'] for q in entries]!=frames:raise RuntimeError('Informe incompleto')
  bad=[q['frame'] for q in entries if not q['ok'] or set(minima).intersection(q['edge'])]
  trials.append(dict(camera=camera,failed=bad,min_pixels={k:min(q['px'].get(k,0) for q in entries) for k in minima}))
  if not bad:break
 selected=None if bad else camera
 result=dict(camera=selected,tested=trials,frames=frames,required=minima)
 (out/'selection.json').write_text(json.dumps(result,indent=2))
 print(json.dumps(result,separators=(',',':')))
 return selected
