#!/bin/bash
# ver-clip.sh <id>: folha de 12 instantes, recorte a 100% a meio, e diferença do fim face à imagem final
O=${POLI_OBRA:?pasta de trabalho}; mkdir -p $O/fim/ver; F=$O/media-final/$1.mp4; T=$O/fim/ver/clip-$1; N=$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 $F); P=$(( (N + 11) / 12 ))
ffmpeg -v error -y -i $F -vf "select='not(mod(n,$P))',scale=640:-1,tile=4x3" -frames:v 1 $T-f.png & ffmpeg -v error -y -i $F -vf "select='eq(n,$((N/3)))'" -frames:v 1 $T-a.png & ffmpeg -v error -y -i $F -vf "select='eq(n,$((N*3/4)))'" -frames:v 1 $T-b.png & ffmpeg -v error -y -sseof -0.06 -i $F -frames:v 1 $T-z.png & wait
python3 -I - "$T" "$O/media-final/$1.webp" "$N" <<'P'
import sys
from PIL import Image, ImageChops, ImageStat
t,w,n=sys.argv[1:]; R=lambda p: Image.open(p).convert('RGB'); f=R(t+'-f.png'); a,b,z=R(t+'-a.png'),R(t+'-b.png'),R(t+'-z.png')
print(n,'imagens',a.size,'fim contra final',round(sum(ImageStat.Stat(ImageChops.difference(z,R(w))).mean)/3,2))
o=Image.new('RGB',(2560,f.height+10+720),'red'); o.paste(f,(0,0)); o.paste(a.crop((320,240,1595,960)),(0,f.height+10)); o.paste(b.crop((320,240,1595,960)),(1285,f.height+10)); o.resize((1920,round(o.height*.75)),3).save(t+'.png')
P
