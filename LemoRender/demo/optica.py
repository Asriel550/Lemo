"""Foco por planos con los identificadores de geometría de Lemo."""
from PIL import Image,ImageFilter
import numpy as np
import json
def capa(d,stop):
 ids=np.asarray(Image.open(d/'g.id.png').convert('RGB'),dtype=np.int32)
 ind=ids[:,:,0]*65536+ids[:,:,1]*256+ids[:,:,2]
 campos=json.loads((d/'camera.json').read_text())['parts']
 lut=np.zeros(max(ind.max()+1,len(campos)+1),dtype=np.uint8)
 for k,(i,mat) in campos.items():
  if i<len(lut) and k.startswith('m') and k[1:].isdigit() and int(k[1:])<stop:lut[i]=255
 return Image.fromarray(lut[ind])
def optica(d,path,stop,r):
 a=Image.open(path).convert('RGB')
 mask=capa(d,stop)
 b=a.filter(ImageFilter.GaussianBlur(r))
 mask=mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.78))
 Image.composite(b,a,mask).save(path,compress_level=1)
def separar(d,path):
 m=Image.open(path).convert('RGB')
 mask=Image.fromarray(255-np.asarray(capa(d,1)))
 assert mask.getextrema()==(0,255),mask.getextrema()
 m.putalpha(mask.filter(ImageFilter.GaussianBlur(.47)))
 m.save(path,compress_level=2)
