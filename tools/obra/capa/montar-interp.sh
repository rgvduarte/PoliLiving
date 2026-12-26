#!/bin/bash
# Monta <id>.mp4 a 24 por segundo: imagens reais (bNNNN.png) onde existem, as ímpares em falta interpoladas por compensação
# de movimento a partir das pares. O clip acaba na imagem final (<id>-g.png) com uma passagem de 8 fotogramas, como os
# clips dos interiores, instala-se na prévia e regista-se em registo-media.json como definitivo.
#   bash montar-interp.sh <id> <N> [res=1920x1080]
set -euo pipefail
O=${OBRA:?define OBRA=<pasta de trabalho da obra>}; . $O/fim/capa/codigo/amb.sh
id=$1; N=$2; RES=${3:-1920x1080}; medida=${RES/x/:}; FUNDE=8
# Para ensaios: IMAGENS, TRABALHO, MEDIA, REGISTO e SEM_REGENERA=1 desviam as pastas e saltam a página
F=${IMAGENS:-$O/filmes/$id}; W=${TRABALHO:-$O/filmes/monta-$id}; M=${MEDIA:-$O/previa/docs/obra-pombal-7f3k/media}; final=$O/filmes/$id-g.png
[ -s "$final" ] || { echo "falta a imagem final $final"; exit 1; }
rm -rf "$W"; mkdir -p $W/par $W/rec $W/seq
k=0; for ((i = 0; i < N; i += 2)); do
  [ -s $F/b$(printf %04d $i).png ] || { echo "falta a imagem par $i"; exit 1; }
  ln -s $F/b$(printf %04d $i).png $W/par/p$(printf %04d $k).png; k=$((k + 1))
done
# As interpoladas saem no mesmo formato de píxel das reais: uma sequência mista fazia o ffmpeg reiniciar os filtros a meio e perder a passagem final
pf=$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 $W/par/p0000.png)
# duas cópias do último par no fim: o minterpolate não interpola depois do último fotograma de entrada
ln -s $W/par/p$(printf %04d $((k - 1))).png $W/par/p$(printf %04d $k).png; ln -s $W/par/p$(printf %04d $((k - 1))).png $W/par/p$(printf %04d $((k + 1))).png
nice -n 5 ffmpeg -v error -nostdin -y -framerate 12 -i $W/par/p%04d.png -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -pix_fmt $pf -start_number 0 $W/rec/r%04d.png
ult=; reais=0; interp=0; repetidas=0
for ((i = 0; i < N; i++)); do n=$(printf %04d $i)
  if [ -s $F/b$n.png ]; then ln -sf $F/b$n.png $W/seq/f$n.png; ult=$F/b$n.png; reais=$((reais + 1))
  elif [ -s $W/rec/r$n.png ]; then ln -sf $W/rec/r$n.png $W/seq/f$n.png; ult=$W/rec/r$n.png; interp=$((interp + 1))
  else ln -sf "$ult" $W/seq/f$n.png; repetidas=$((repetidas + 1)); fi
done
echo "$id: $reais reais, $interp interpoladas, $repetidas repetidas"
cor="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
t() { LC_ALL=C awk "BEGIN{printf \"%.6f\", $1 / 24}"; }
nice -n 5 ffmpeg -v error -nostdin -y -reinit_filter 0 -framerate 24 -i $W/seq/f%04d.png -loop 1 -framerate 24 -t 1 -i "$final" -filter_complex \
  "[0]scale=$medida:flags=lanczos,setsar=1,format=gbrp,tpad=stop_mode=clone:stop=$((FUNDE + 2)),settb=1/24[a];[1]scale=$medida:flags=lanczos,setsar=1,format=gbrp,settb=1/24[b];[a][b]xfade=transition=fade:duration=$(t $FUNDE):offset=$(t $N),scale=$medida:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -frames:v $((N + FUNDE + 2)) -c:v libx264 -preset slow -crf 19 -bf 2 $cor -movflags +faststart -an -g 24 $W/$id.mp4
ffmpeg -v error -nostdin -y -sseof -0.5 -i $W/$id.mp4 -update 1 $W/fim.png
python3 -I - $W/fim.png "$final" "$id" <<'P'
import sys, numpy as np
from PIL import Image
a = Image.open(sys.argv[1]).convert('RGB'); b = Image.open(sys.argv[2]).convert('RGB').resize(a.size, Image.LANCZOS)
d = float(np.abs(np.asarray(a, 'f') - np.asarray(b, 'f')).mean())
print('fim do clip contra a imagem final: diferença média %.2f em 255' % d)
if d > 4: sys.exit('ERRO: o clip não acaba na imagem final')
P
cp $W/$id.mp4 $M/$id.mp4
ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=width,height,r_frame_rate,nb_read_packets -of csv=p=0 $M/$id.mp4 | sed "s/^/$id.mp4 /"
reg=${REGISTO:-${POLI_OBRA:?}/registo-media.json}
python3 -I - "$reg" "$M" "$final" "$id" <<'P'
import hashlib, json, os, sys, time
from PIL import Image
reg, destino, final, id = sys.argv[1:]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
q = json.load(open(reg)) if os.path.exists(reg) else {}
w, h = Image.open(final).size
for f in (id + '.mp4', id + '.webp', id + '-g.webp'):
    p = os.path.join(destino, f)
    if not os.path.exists(p): continue
    q[sha(p)] = {'ficheiro': f, 'feito': time.strftime('%Y-%m-%d %H:%M:%S'), 'imagem': os.path.realpath(final), 'imagem_sha1': sha(final),
                 'imagem_tamanho': '%dx%d' % (w, h), 'provisorio': False}
json.dump(q, open(reg + '.parte', 'w'), ensure_ascii=False, indent=1, sort_keys=True)
os.replace(reg + '.parte', reg); print('registado', id)
P
[ -n "${SEM_REGENERA:-}" ] || bash $O/int4/regenera.sh | tail -1
