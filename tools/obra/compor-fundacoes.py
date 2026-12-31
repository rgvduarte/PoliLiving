import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
P='/tmp/claude-0/s/453987530263/scratchpad/passos'
clip, T, regf = sys.argv[1], float(sys.argv[2]), sys.argv[3]
src=f'{P}/1x/{clip}.mp4'; out=f'{P}/fund/{clip}'
import os, shutil; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
subprocess.run(['ffmpeg','-v','error','-y','-i',src,f'{out}/f%04d.png'],check=True)
photo=np.asarray(Image.open(f'{P}/terreno-1920.png').convert('RGB')).astype(np.float32)
base=np.asarray(Image.open(f'{P}/1x/nucleo-f0.png').convert('RGB')).astype(np.float32)
H,W=base.shape[:2]
# região das fundações (retângulo com margem suave)
reg=np.load(regf)
lum=lambda a: 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
bl=lum(base)+1
files=sorted(os.listdir(out))
for f in files:
    fr=np.asarray(Image.open(f'{out}/{f}').convert('RGB')).astype(np.float32)
    ratio=np.clip(lum(fr)/bl,0.2,1.6)
    pred=base*ratio[...,None]
    resid=np.abs(fr-pred).mean(axis=2)
    m=np.clip((T-resid)/8.0,0,1)   # 1 = só sombra/iluminação mudou, 0 = objeto novo
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255
    m=m*reg
    relit=np.clip(photo*ratio[...,None],0,255)
    o=fr*(1-m[...,None])+relit*m[...,None]
    Image.fromarray(o.astype(np.uint8)).save(f'{out}/{f}')
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',f'{out}/f%04d.png','-an','-vf','format=yuv420p','-c:v','libx264','-preset','slow','-crf','19','-movflags','+faststart',f'{P}/fund/{clip}.mp4'],check=True)
print(clip, len(files))
