import subprocess, sys, os, numpy as np
from PIL import Image
F=os.path.dirname(os.path.abspath(__file__)); v0,out=sys.argv[1],sys.argv[2]
segs=[v0,'v1.mp4','v2.mp4']; N=240; X=10   # X frames of dissolve at each of the 3 seams (loop seam included)
d=F+'/frames'; subprocess.run(['rm','-rf',d]); os.makedirs(d)
for i,s in enumerate(segs):
    subprocess.run(['ffmpeg','-v','error','-y','-i',F+'/'+s,'-vf',f'select=lt(n\\,{N})','-vsync','0',f'{d}/s{i}_%03d.png'],check=True)
def L(i,n): return np.asarray(Image.open(f'{d}/s{i}_{n+1:03d}.png').convert('RGB'),float)
k=0; o=F+'/out'; subprocess.run(['rm','-rf',o]); os.makedirs(o)
def W(a):
    global k; Image.fromarray(np.clip(a,0,255).astype('uint8')).save(f'{o}/f{k:04d}.png'); k+=1
for i in range(3):
    j=(i+1)%3
    for n in range(X if i==0 else 0, N-X): W(L(i,n))           # body
    for m in range(X):                                           # seam i -> j
        t=(m+1)/(X+1); t=t*t*(3-2*t)
        W(L(i,N-X+m)*(1-t)+L(j,m)*t)                             # loop seam (i=2) blends into s0 frames 0..X-1, which were skipped above
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',f'{o}/f%04d.png','-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-r','24','-an','-g','240','-keyint_min','240','-sc_threshold','0','-movflags','+faststart',F+'/'+out],check=True)
first=np.asarray(Image.open(f'{o}/f0000.png').convert('RGB'),float); last=np.asarray(Image.open(f'{o}/f{k-1:04d}.png').convert('RGB'),float)
print('fotogramas',k,'ciclo: último vs primeiro dif média %.2f'%np.abs(first-last).mean())
