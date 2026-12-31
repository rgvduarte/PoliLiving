#!/bin/bash
# Resto da fila das guardas (31 dez 2026): ciclo com vida da capa (vida-fim.sh) e depois o clip do corte da Obra Pombal B.
# Retoma onde ficou. Correr como tarefa seguida pelo harness (morre às 2 h; relançar).
S=/tmp/claude-0/s/453987530263/scratchpad; O=$S/obra; REPO=/home/user/PoliLiving; T=$REPO/tools/obra
export POLI_OBRA=$O PY=$S/bl/bin/python FONTE=$T PYTHONDONTWRITEBYTECODE=1 FIOS=4
LOG=$O/resto.log
diz() { echo "$(date -u '+%Y-%m-%d %H:%M:%S')  $*" | tee -a "$LOG"; }
cd "$O"
diz "ARRANQUE resto (pid $$)"
grep -q "FIM vida-fim" $O/vida-fim.log 2>/dev/null || bash $O/vida-fim.sh
# clip do corte do B: pasta de render própria do render-final.sh; a imagem já feita à mão fica em b/render-imagem
if [ ! -f $O/b/render/capitulos.txt ]; then
  [ -e $O/b/render/corte.png ] && [ ! -e $O/b/render-imagem ] && mv $O/b/render $O/b/render-imagem
  [ -n "$(ls -A $O/b/media-final 2>/dev/null)" ] && [ ! -e $O/b/media-final-imagem ] && mv $O/b/media-final $O/b/media-final-imagem
  ARG=(corte)
else ARG=(--retomar 1); fi
if ! grep -q "^FEITO" $O/b/render-final.log 2>/dev/null; then
  diz "corte B: render-final.sh ${ARG[*]}"
  ( POLI_OBRA=$O/b POLI_VARIANTE=B bash "$T/render-final.sh" "${ARG[@]}" ); diz "corte B saiu com $?"
fi
ls -la $O/b/media-final/ 2>/dev/null | awk '{print $5,$9}' | tee -a "$LOG"
diz "FIM resto"
