#!/bin/bash
# Fim do passo 4 da fila das guardas (31 dez 2026): ciclo com vida da capa, largo e alto.
# Compõe em 3 fatias de 240 imagens (o compositor cresce ~24 MB por imagem e era morto por falta de memória aos 555).
# Retoma onde ficou. Correr como tarefa seguida pelo harness (morre às 2 h; relançar).
S=/tmp/claude-0/s/453987530263/scratchpad; O=$S/obra; REPO=/home/user/PoliLiving; T=$REPO/tools/obra; K=$O/fim/capa
export POLI_OBRA=$O PY=$S/bl/bin/python FONTE=$T PYTHONDONTWRITEBYTECODE=1 FIOS=4
LOG=$O/vida-fim.log
diz() { echo "$(date -u '+%Y-%m-%d %H:%M:%S')  $*" | tee -a "$LOG"; }
cd "$O"
tracar() {   # <vista> <pasta>
  local v=$1 d=$2 n
  mkdir -p "$d"
  n=$(ls $d/i*.npz 2>/dev/null | wc -l)
  [ "$n" = 720 ] && return 0
  nice -n 10 $PY -W ignore $K/codigo/vida.py tracar --vista $v --saida $d --amostras 48 --fios 4 >> $K/vida-$v.log 2>&1
  n=$(ls $d/i*.npz 2>/dev/null | wc -l); diz "traçado $v: $n de 720"
  [ "$n" = 720 ]
}
compor() {   # <vista> <res> <pasta do traçado> <mp4 final>
  local v=$1 res=$2 d=$3 sai=$4 c a b p
  [ -s "$sai" ] && [ "$(stat -c %s "$sai")" -gt 100000 ] && return 0
  for c in 0 1 2; do
    a=$((c*240)); b=$((c*240+239)); p=$K/media/capa-vida-$v-parte$c.mp4
    [ -s "$p" ] && continue
    nice -n 10 $PY -W ignore $K/codigo/vida.py compor --vista $v --saida $K/tracado --tracado $d --res $res --grao 2.4 --imagens $a-$b --fluxo 2>> $K/vida-$v.log | \
      ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb48le -s $res -r 24 -i - -an -c:v libx264 -preset slow -crf 18 -threads 4 -profile:v high -pix_fmt yuv420p \
        -g 240 -keyint_min 240 -sc_threshold 0 -bf 2 -vf "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int" \
        -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -f mp4 "$p.parte" && mv "$p.parte" "$p"
    n=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$p" 2>/dev/null); diz "compor $v fatia $c: $n imagens"
    [ "$n" = 240 ] || { mv "$p" "$p.incompleta"; return 1; }
  done
  printf "file '%s'\n" $K/media/capa-vida-$v-parte0.mp4 $K/media/capa-vida-$v-parte1.mp4 $K/media/capa-vida-$v-parte2.mp4 > $K/media/lista-$v.txt
  ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i $K/media/lista-$v.txt -c copy -movflags +faststart -f mp4 "$sai.parte" && mv "$sai.parte" "$sai"
  diz "$sai pronto ($(($(stat -c %s "$sai") / 1024)) KB, $(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$sai") imagens)"
}
diz "ARRANQUE vida-fim (pid $$)"
# larga: traçado já feito em $K/vida; o mp4 de 555 imagens fica guardado
[ -s $K/media/capa-vida.mp4 ] && [ "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 $K/media/capa-vida.mp4)" != 720 ] && [ ! -e $K/media/capa-vida-555.mp4 ] && mv $K/media/capa-vida.mp4 $K/media/capa-vida-555.mp4
compor larga 1920x1080 $K/vida $K/media/capa-vida.mp4 || diz "larga falhou"
# alta: traçado novo em pasta própria
[ -e $K/media/capa-vida-m.mp4 ] && [ "$(stat -c %s $K/media/capa-vida-m.mp4)" -lt 100000 ] && mv $K/media/capa-vida-m.mp4 $K/media/capa-vida-m-vazio.mp4
tracar alta $K/vida/alta && compor alta 1080x1920 $K/vida/alta $K/media/capa-vida-m.mp4 || diz "alta incompleta"
diz "FIM vida-fim"
