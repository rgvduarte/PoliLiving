#!/usr/bin/env bash
# A nova capa, do traçado ao filme. Interrompido, o mesmo comando retoma onde ia: cada passo só se faz se faltar o resultado.
#
#   capa-nova.sh                 tudo na qualidade final (FIOS=3): capa-g.webp, capa.webp, capa.mp4, capa-m-g.webp, capa-m.webp e capa-m.mp4 em media/
#                                e ainda capa-inicio.webp e capa-m-inicio.webp, a primeira imagem de cada filme (só a primeira casa acesa)
#   capa-nova.sh larga           só a versão ao baixo          (alta: só a versão ao alto)
#   capa-nova.sh --compor        refaz imagens e filmes a partir do que já está traçado (mudar luzes, cor, ritmo, céu: não volta a traçar)
#   MINI=1 capa-nova.sh          ensaio: 960x540 e 540x960, poucas amostras, em ensaio/
#
# Em segundo plano:  setsid nohup nice -n 5 capa-nova.sh > /dev/null 2>&1 < /dev/null &      registo em capa-nova.log
# Variáveis: FIOS (3), AMOSTRAS (192 ao baixo) e AMOSTRAS_M (128 ao alto, traçado a 1,5 vezes o tamanho), LIMIAR (0.02), QUALIDADE (94), GRAO (3) nas imagens e GRAO_F (2.4) no filme, TETO (4000 KB por filme)
set -uo pipefail
K=$(cd "$(dirname "$0")" && pwd)
O=$(cd "$K/../.." && pwd)
export POLI_OBRA=$O POLI_BASE=$K/codigo PYTHONDONTWRITEBYTECODE=1
PY="${PY:-$(dirname "$O")/bl/bin/python} -W ignore"
FIOS=${FIOS:-3} AMOSTRAS=${AMOSTRAS:-192} AMOSTRAS_M=${AMOSTRAS_M:-128} LIMIAR=${LIMIAR:-0.02} QUALIDADE=${QUALIDADE:-94} GRAO=${GRAO:-3} GRAO_F=${GRAO_F:-2.4} TETO=${TETO:-4000}
T=$K/tracado M=$K/media LOG=$K/capa-nova.log
RL=2880x1620 RA=1620x2880 G=2880x1620 N=1920x1080 A=1080x1920 GA=1620x2880
if [ -n "${MINI:-}" ]; then
  T=$K/ensaio/tracado M=$K/ensaio LOG=$K/ensaio/capa-nova.log AMOSTRAS=${AMOSTRAS_MINI:-16} AMOSTRAS_M=${AMOSTRAS_MINI:-16}
  RL=1440x810 RA=810x1440 G=1440x810 N=960x540 A=540x960 GA=810x1440
fi
mkdir -p "$T" "$M"
compor= vistas=()
for a in "$@"; do case "$a" in --compor) compor=1;; larga|alta) vistas+=("$a");; -h|--help) sed -n '2,13p' "$0"; exit 0;; *) echo "opção desconhecida: $a" >&2; exit 1;; esac; done
[ ${#vistas[@]} -gt 0 ] || vistas=(larga alta)
[ -n "$compor" ] && for v in "${vistas[@]}"; do if [ $v = larga ]; then rm -f "$M"/capa{,-g,-inicio}.webp "$M/capa.mp4" "$T/larga.mkv"; else rm -f "$M"/capa-m{,-g,-inicio}.webp "$M/capa-m.mp4" "$T/alta.mkv"; fi; done
diz() { echo "$(date '+%H:%M:%S')  $*" | tee -a "$LOG"; }
passo() { local nome=$1 t=$SECONDS; shift; diz "$nome: começa"; "$@" >> "$LOG" 2>&1 || { diz "ERRO em $nome (ver $LOG)"; exit 1; }; diz "$nome: $((SECONDS - t)) s"; }

filme() {   # vista nome tamanho saída: compõe para um intermédio sem perdas de 10 bits e comprime até caber no teto
  local v=$1 res=$2 sai=$3 crf q
  if [ ! -s "$T/$v.mkv" ]; then
    $PY "$K/codigo/capa.py" filme --vista "$v" --saida "$T" --res "$res" --grao "$GRAO_F" | ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb48le -s "$res" -r 24 -i - \
      -vf "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le" -c:v ffv1 -level 3 -threads "$FIOS" "$T/$v.parte.mkv" || return 1
    mv "$T/$v.parte.mkv" "$T/$v.mkv"
  fi
  for crf in 14 15 16 17 18 19 20 21 22 23 24; do
    ffmpeg -hide_banner -loglevel error -y -i "$T/$v.mkv" -an -c:v libx264 -preset slow -crf $crf -threads "$FIOS" -profile:v high -pix_fmt yuv420p -g 240 -keyint_min 240 -sc_threshold 0 -bf 2 \
      -x264-params "aq-mode=3:aq-strength=0.9:deblock=-1,-1" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart -f mp4 "$sai.parte" || return 1
    q=$(($(stat -c %s "$sai.parte") / 1024)); echo "$sai  crf $crf  $q KB"
    [ $q -le "$TETO" ] && break
  done
  mv "$sai.parte" "$sai"
}

for v in "${vistas[@]}"; do
  if [ $v = larga ]; then res=$RL n=$AMOSTRAS; else res=$RA n=$AMOSTRAS_M; fi
  if [ ! -s "$T/$v.npz" ]; then
    rm -f "$T/$v".{bruto,fundo}.exr
    passo "$v: traçado $res, $n amostras" $PY "$K/codigo/capa.py" tracar --vista $v --res $res --amostras "$n" --limiar "$LIMIAR" --fios "$FIOS" --saida "$T"
    [ -s "$T/$v.npz" ] || { diz "ERRO: falta $T/$v.npz"; exit 1; }
  fi
  if [ $v = larga ]; then
    [ -s "$M/capa-g.webp" ] && [ -s "$M/capa.webp" ] || passo "larga: imagens" $PY "$K/codigo/capa.py" revelar --vista larga --saida "$T" --qualidade "$QUALIDADE" --grao "$GRAO" --imagem "$M/capa-g.webp:$G" --imagem "$M/capa.webp:$N"
    [ -s "$M/capa-inicio.webp" ] || passo "larga: primeira imagem do filme" $PY "$K/codigo/capa.py" revelar --vista larga --instante 0 --saida "$T" --qualidade "$QUALIDADE" --grao "$GRAO" --imagem "$M/capa-inicio.webp:$N"
    [ -s "$M/capa.mp4" ] || passo "larga: filme" filme larga $N "$M/capa.mp4"
  else
    [ -s "$M/capa-m-g.webp" ] && [ -s "$M/capa-m.webp" ] || passo "alta: imagens" $PY "$K/codigo/capa.py" revelar --vista alta --saida "$T" --qualidade "$QUALIDADE" --grao "$GRAO" --imagem "$M/capa-m-g.webp:$GA" --imagem "$M/capa-m.webp:$A"
    [ -s "$M/capa-m-inicio.webp" ] || passo "alta: primeira imagem do filme" $PY "$K/codigo/capa.py" revelar --vista alta --instante 0 --saida "$T" --qualidade "$QUALIDADE" --grao "$GRAO" --imagem "$M/capa-m-inicio.webp:$A"
    [ -s "$M/capa-m.mp4" ] || passo "alta: filme" filme alta $A "$M/capa-m.mp4"
  fi
done
diz "pronto em $SECONDS s: $(cd "$M" && ls -l capa*.webp capa*.mp4 2>/dev/null | awk '{printf "%s %d KB  ", $9, $5 / 1024}')"
