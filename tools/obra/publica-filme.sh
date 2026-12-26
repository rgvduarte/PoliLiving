#!/bin/bash
# publica-filme.sh "<mensagem>" <id>...: põe filmes finais já vistos na página, testa, publica e confirma
set -e; O=${OBRA:?}; M="$1"; shift; export NODE_PATH=/opt/node-tools/node_modules POLI_OBRA=$O
P=$O/previa/docs/obra-pombal-7f3k; for i in "$@"; do cp $O/media-final/$i.mp4 $P/media/$i.mp4; done
(cd $O/previa/tools/obra && timeout 60 node gerar-pagina.js --com-valores | tail -1); grep -q noindex $P/index.html
# só podem sair os três valores que o cliente deu a 26 dez 2026
python3 -I - "$P/index.html" <<'PY'
import re,sys
v=set(re.sub(r'\s','',x) for x in re.findall(r'\d[\d\s\u00a0]*€',open(sys.argv[1],encoding='utf-8').read())); assert v=={'2389600€','149350€','140317€','160964€'},v
PY
cd $O; (for m in 1920x1080 390x664; do timeout 70 node red/duo/cortes.js $O/previa/docs $m > cortes-$m.txt 2>&1 & done; wait)
for m in 1920x1080 390x664; do tail -1 cortes-$m.txt | grep -q "^total 0" || { echo "PARADO: cortes $m"; tail -4 cortes-$m.txt; exit 1; }; done; echo "cortes ok"
cd $O/pub-wt; rm -rf docs/obra-pombal-7f3k; cp -r $P docs/; for f in $O/previa/tools/obra/*.{js,json,py,sh}; do cp $f tools/obra/; done
git add -A docs/obra-pombal-7f3k tools/obra; git diff --cached --stat | tail -4
if git diff --cached -- docs tools | grep '^+' | grep -qiE "$(printf '%s' '(15''0|60''0) ?(mil|00''0)|2,4 mi''lh|gm''ail|/tmp/cl''aude')"; then echo 'PARADO: conteúdo privado'; exit 1; fi
printf '%s\n\nCo-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01NthysiKvXtFYcoy5bbqjfS\n' "$M" | git commit -q -F -
git fetch -q origin gd/laughing-thompson-c7002e; git merge-base --is-ancestor FETCH_HEAD HEAD; for i in 1 2 3 4; do git push -q origin HEAD:gd/laughing-thompson-c7002e && break; sleep $((2**i)); done; git log --oneline -1
git -C /home/user/PoliLiving merge -q --ff-only gd/pub-obra || echo "AVISO: pasta principal por atualizar"
H=$(sha1sum docs/obra-pombal-7f3k/index.html | cut -c1-12); for i in $(seq 1 14); do R=$(curl -s -m 10 "https://poli.living/obra-pombal-7f3k/?v=$RANDOM" | sha1sum | cut -c1-12); [ $R = $H ] && { echo "no ar $R"; exit 0; }; sleep 6; done; echo "ainda não no ar: $H $R"
