"""Sequence compiler for generated Hall scenes. Keep dynamic assets frame-local."""
from plates import *
def split_scene(s):
 # Hall emits a contiguous, self-contained mesh prefix before the actor assets.
 static=[];moving=[];locked=False
 for line in s.splitlines():
  part=re.match(r'^m\d+ = ',line)
  if part and ('load(' in line or 'texture=' in line):locked=True
  (static if part and not locked else moving).append(line)
 if not static or not static[0].startswith('m1 = box(3.0,15.0,0.11)') or not locked:
  raise ValueError('Expected an independent hall prefix followed by actor assets')
 return '\n'.join(static),'\n'.join(moving)
def stage(s,d,assets):
 d.mkdir(parents=True,exist_ok=False)
 static,moving=split_scene(s)
 def pin(m):
  path=(assets/m[2]).resolve()
  if '"' in str(path):raise ValueError('Comillas en ruta')
  return m[1]+str(path)+'"'
 moving=re.sub(r'((?:load\(|texture=|rough_tex=|bump_tex=)")([^"]+)"',pin,moving)
 v=camera(s)
 q=reflect('camera()',v,0,[],3)
 for file,src in [('shot.txt',s),('stage.pipe',static),('moving.pipe',moving),('camera.pipe',q)]:
  (d/file).write_text(src)
def finish(d):
 s=(d/'shot.txt').read_text()
 mats=fields(s)
 names=(d/'parts.txt').read_text().splitlines()
 if len(names)!=len(set(names)) or not set(names)<=mats.keys():raise ValueError('Unexpected part order')
 ids={n:[i+1,mats[n]] for i,n in enumerate(names)}
 n=int((d/'rows.txt').read_text())
 cam=dict(cam=camera(s),parts=ids,wet=n>0,plane=0,mirror_rows=n,static_parts=len((d/'stage.pipe').read_text().splitlines()))
 (d/'camera.json').write_text(json.dumps(cam))
 for file in ['stage.pipe','moving.pipe','camera.pipe','parts.txt','rows.txt']:
  (d/file).unlink()
def frames_cached(seq,out,design,prepare,w=324,spp=5,threads=4):
 out=out.resolve()
 cwd=Path.cwd()
 batch=[]
 with tempfile.TemporaryDirectory() as td:
  try:
   for i in seq:
    assets=Path(td)/str(i);assets.mkdir()
    os.chdir(assets)
    prepare()
    s=design(i,w,spp,threads)
    d=out/f'{i:03d}'
    stage(s,d,assets);batch.append(d)
  finally:os.chdir(cwd)
  if batch:
   sp.run([CORE,'sequence',*batch],check=True)
   for d in batch:finish(d)
