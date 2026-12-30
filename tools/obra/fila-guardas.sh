#!/bin/bash
# Guardas em perfis verticais (30 dez 2026): refaz os capítulos onde a guarda se vê de perto e faz cópia de segurança no GitHub.
# Retoma onde ficou: cada passo só corre se faltar o resultado. Correr como tarefa seguida pelo harness (morre às 2 h; relançar).
S=/tmp/claude-0/s/453987530263/scratchpad; O=$S/obra; REPO=/home/user/PoliLiving; T=$REPO/tools/obra
export POLI_OBRA=$O PY=$S/bl/bin/python FONTE=$T PYTHONDONTWRITEBYTECODE=1 FIOS=4
LOG=$O/fila-guardas.log
diz() { echo "$(date -u '+%Y-%m-%d %H:%M:%S')  $*" | tee -a "$LOG"; }
CAPS="varandas cobertura corte materiais-exterior sala cozinha quarto"

guarda() {   # cópia de segurança: media feita até agora para o ramo gd/trabalho-obra
  local D=$REPO/trabalho/guardas; mkdir -p "$D/media-final" "$D/capa"
  cp -p "$O"/media-final/* "$D/media-final/" 2>/dev/null
  cp -p "$O"/fim/capa/media/* "$D/capa/" 2>/dev/null
  cp -p "$O"/render-final.log "$LOG" "$D/" 2>/dev/null
  cd "$REPO" && git add -A trabalho tools/obra >/dev/null 2>&1
  if ! git diff --cached --quiet; then
    git -c user.name="Gonçalo Duarte" -c user.email="rgvduarte@gmail.com" commit -q -m "Trabalho das guardas: cópia de segurança $(date -u +%d/%m\ %H:%M)

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01NthysiKvXtFYcoy5bbqjfS" && for i in 1 2 3; do git push -q origin gd/trabalho-obra && break || sleep 20; done
    diz "cópia de segurança no GitHub (gd/trabalho-obra)"
  fi
  cd "$O"
}

diz "ARRANQUE fila-guardas (pid $$)"
cd "$O"
# 1. capítulos de pormenor com render-final.sh (imagens finais e clips)
if ! grep -q "^FEITO" "$O/render-final.log" 2>/dev/null; then
  if [ -f "$O/render/capitulos.txt" ]; then ARG=(--retomar v1); else ARG=($CAPS); fi
  diz "1 render-final.sh ${ARG[*]}"
  ( bash "$T/render-final.sh" "${ARG[@]}" ) & RF=$!
  while kill -0 $RF 2>/dev/null; do sleep 600; guarda; done
  wait $RF; diz "1 render-final.sh saiu com $?"
  guarda
fi
grep -q "^FEITO" "$O/render-final.log" 2>/dev/null || { diz "render-final não acabou (ver $O/render-final.log); paro aqui"; exit 1; }
# 2. capa nova (larga e alta) com as guardas novas
K=$O/fim/capa
if ! { [ -s $K/media/capa.mp4 ] && [ -s $K/media/capa-m.mp4 ] && [ -s $K/media/capa-g.webp ]; }; then
  diz "2 capa-nova.sh"
  cp -p $T/capa/capa-nova.sh $K/capa-nova.sh; ( cd $K && FIOS=4 bash capa-nova.sh ) & CN=$!
  while kill -0 $CN 2>/dev/null; do sleep 600; guarda; done
  wait $CN; diz "2 capa-nova.sh saiu com $?"
  guarda
fi
diz "FIM fila-guardas (falta o ciclo com vida da capa: passo à parte)"
