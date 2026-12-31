#!/bin/bash
# Guardas em perfis verticais (30 dez 2026): refaz os capítulos onde a guarda se vê de perto e faz cópia de segurança no GitHub.
# Retoma onde ficou: cada passo só corre se faltar o resultado. Correr como tarefa seguida pelo harness (morre às 2 h; relançar).
# Ordem: 1 clip das varandas (v1)  2 capa nova (larga e alta)  3 restantes capítulos (v2)  3b corte da Obra Pombal B  4 ciclo com vida da capa (larga e alta)
S=/tmp/claude-0/s/453987530263/scratchpad; O=$S/obra; REPO=/home/user/PoliLiving; T=$REPO/tools/obra; K=$O/fim/capa
export POLI_OBRA=$O PY=$S/bl/bin/python FONTE=$T PYTHONDONTWRITEBYTECODE=1 FIOS=4
LOG=$O/fila-guardas.log
diz() { echo "$(date -u '+%Y-%m-%d %H:%M:%S')  $*" | tee -a "$LOG"; }
RESTO="cobertura corte materiais-exterior sala cozinha quarto banho materiais-interior"

guarda() {   # cópia de segurança: media feita até agora para o ramo gd/trabalho-obra
  local D=$REPO/trabalho/guardas; mkdir -p "$D/media-final" "$D/capa"
  cp -p "$O"/media-final/* "$O"/media-final-v2/* "$D/media-final/" 2>/dev/null
  cp -p "$K"/media/* "$D/capa/" 2>/dev/null
  mkdir -p "$D/media-final-b"; cp -p "$O"/b/media-final/* "$D/media-final-b/" 2>/dev/null
  cp -p "$O"/render-final.log "$LOG" "$K"/capa-nova.log "$D/" 2>/dev/null
  ( cd "$REPO" && git add -A trabalho tools/obra >/dev/null 2>&1
    if ! git diff --cached --quiet; then
      git -c user.name="Gonçalo Duarte" -c user.email="rgvduarte@gmail.com" commit -q -m "Trabalho das guardas: cópia de segurança $(date -u +%d/%m\ %H:%M)

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01NthysiKvXtFYcoy5bbqjfS" && for i in 1 2 3; do git push -q origin gd/trabalho-obra && break || sleep 20; done
      echo "$(date -u '+%Y-%m-%d %H:%M:%S')  cópia de segurança no GitHub (gd/trabalho-obra)" | tee -a "$LOG"
    fi )
}
espera() { local p=$1; while kill -0 $p 2>/dev/null; do sleep 600; guarda; done; wait $p; return $?; }

diz "ARRANQUE fila-guardas (pid $$)"
cd "$O"
while pgrep -f "render-final.sh" >/dev/null; do sleep 60; done     # um render de cada vez: espera por um que já esteja a correr
# 1. clip das varandas (a imagem já está): versão v1 só com varandas
if [ ! -s "$O/media-final/varandas.mp4" ]; then
  diz "1 render-final.sh --retomar v1 (varandas)"
  ( bash "$T/render-final.sh" --retomar v1 ) & espera $!; diz "1 saiu com $?"; guarda
fi
[ -s "$O/media-final/varandas.mp4" ] || { diz "falta media-final/varandas.mp4; paro aqui"; exit 1; }
# 2. capa nova (larga e alta)
if ! { [ -s $K/media/capa.mp4 ] && [ -s $K/media/capa-m.mp4 ] && [ -s $K/media/capa-g.webp ] && [ -s $K/media/capa-m-g.webp ]; }; then
  diz "2 capa-nova.sh"
  cp -p $T/capa/capa-nova.sh $K/capa-nova.sh
  ( cd $K && FIOS=4 bash capa-nova.sh ) & espera $!; diz "2 saiu com $?"; guarda
fi
[ -s $K/media/capa.mp4 ] && [ -s $K/media/capa-m.mp4 ] || { diz "capa incompleta (ver $K/capa-nova.log); paro aqui"; exit 1; }
# 3. restantes capítulos: versão v2 (herda as varandas da v1)
if ! grep -q "^FEITO.*v2" "$O/render-final.log" 2>/dev/null; then
  if [ -f "$O/render-v2/capitulos.txt" ]; then ARG=(--retomar v2); else ARG=($RESTO); fi
  diz "3 render-final.sh ${ARG[*]}"
  ( bash "$T/render-final.sh" "${ARG[@]}" ) & espera $!; diz "3 saiu com $?"; guarda
fi
# 3b. corte da Obra Pombal B (fachada em betão de 20 cm, lã mineral branca), em pasta própria $O/b
if ! grep -q "^FEITO" "$O/b/render-final.log" 2>/dev/null; then
  mkdir -p "$O/b"; cp -n "$O/geo.json" "$O/b/" 2>/dev/null
  if [ -f "$O/b/render/capitulos.txt" ]; then ARG=(--retomar 1); else ARG=(corte); fi
  diz "3b render-final.sh ${ARG[*]} (variante B)"
  ( POLI_OBRA=$O/b POLI_VARIANTE=B bash "$T/render-final.sh" "${ARG[@]}" ) & espera $!; diz "3b saiu com $?"; guarda
fi
# 4. ciclo com vida da capa, sobre o traçado novo
vida() {   # <vista> <res> <ficheiro mp4>
  local v=$1 res=$2 sai=$3 n; local d=$K/vida/$v   # d numa linha à parte: o bash expande $v antes de o local o definir
  [ -s "$sai" ] && return 0
  mkdir -p "$d"
  for t in 1 2 3; do nice -n 10 $PY -W ignore $K/codigo/vida.py tracar --vista $v --saida $d --amostras 48 --fios 4 >> $K/vida-$v.log 2>&1 && break; sleep 5; done
  n=$(ls $d/i*.npz 2>/dev/null | wc -l); diz "4 traçado $v: $n de 720"
  [ "$n" = 720 ] || return 1
  nice -n 10 $PY -W ignore $K/codigo/vida.py compor --vista $v --saida $K/tracado --tracado $d --res $res --grao 2.4 --fluxo 2>> $K/vida-$v.log | \
    ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb48le -s $res -r 24 -i - -an -c:v libx264 -preset slow -crf 18 -threads 4 -profile:v high -pix_fmt yuv420p \
      -g 240 -keyint_min 240 -sc_threshold 0 -bf 2 -vf "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int" \
      -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart -f mp4 "$sai.parte" && mv "$sai.parte" "$sai"
  [ -s "$sai" ] && diz "4 $sai pronto ($(($(stat -c %s "$sai") / 1024)) KB)"
}
( vida larga 1920x1080 $K/media/capa-vida.mp4 ) & espera $!; guarda
( vida alta 1080x1920 $K/media/capa-vida-m.mp4 ) & espera $!; guarda
diz "FIM fila-guardas"
