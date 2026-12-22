"""CLI for the atmosphere pass. Input assets stay under the original scene directory."""
from volume import *
import argparse,shutil
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--preset',choices=list(PRESETS),default='night')
 p.add_argument('--set',type=json.loads,default={});p.add_argument('--list',action='store_true')
 group=p.add_mutually_exclusive_group()
 group.add_argument('--input',type=Path,help='Local Bob-Pipe scene, explicit camera and settings')
 group.add_argument('--bundle',type=Path,help='Reuse prepared buffers')
 group.add_argument('--sample',type=int,help='Pasillo 304 frame 0 to 131')
 p.add_argument('--save-bundle',type=Path);p.add_argument('--out',type=Path,default=Path('atmosfera.png'))
 p.add_argument('--time-index',type=int);p.add_argument('--steps',type=int,default=80);p.add_argument('--threads',type=int,default=4)
 p.add_argument('--width',type=int,default=324);p.add_argument('--spp',type=int,default=5);p.add_argument('--height-plane',type=float,default=0)
 a=p.parse_args()
 if a.list:print(json.dumps(PRESETS,indent=2));return
 if not 1<=a.threads<=32 or not 90<=a.width<=2160 or not 1<=a.spp<=512 or not 16<=a.steps<=360:p.error('Límites de render')
 settings=controls(a.preset,a.set);dst=a.out.resolve();dst.parent.mkdir(parents=True,exist_ok=True)
 idx=a.time_index if a.time_index!=None else a.sample or 0
 if not dst.suffix.lower()=='.png':p.error('--out debe terminar en .png')
 if a.bundle:
  if a.save_bundle:p.error('El paquete ya existe')
  render(a.bundle,dst,idx,settings,a.threads,a.steps);return
 with tempfile.TemporaryDirectory() as td:
  b=a.save_bundle.resolve() if a.save_bundle else Path(td)/'data'
  if a.save_bundle:b.mkdir(parents=True,exist_ok=False)
  old=os.getcwd()
  try:
   os.chdir(td)
   if a.sample!=None:
    if not 0<=a.sample<132:p.error('Muestra 0 a 131')
    from scene import design,L
    L.performer.mouth_texture();s=design(a.sample,a.width,a.spp,a.threads)
   elif a.input:
    path=(Path(old)/a.input).resolve()
    # Resolve quoted local mesh and texture paths when moving to scratch.
    def absolute(m):
     q=(path.parent/m[2]).resolve()
     if '"' in str(q):raise ValueError('Comillas en ruta')
     return m[1]+str(q)+'"'
    s=re.sub(r'((?:load\(|texture=|rough_tex=|bump_tex=)")([^"]+)"',absolute,path.read_text())
   else:p.error('Usa --input, --sample o --bundle')
   bake(s,b,True,a.height_plane)
   render(b,dst,idx,settings,a.threads,a.steps)
  finally:os.chdir(old)
if __name__=='__main__':main()
