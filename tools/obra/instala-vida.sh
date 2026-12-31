#!/bin/bash
# Instala um ficheiro da capa (capa-vida.mp4 ou capa-vida-m.mp4) nas três apresentações, com marca de água e chaves novas.
# Uso: instala-vida.sh <ficheiro em $K/media>
set -e
K=/tmp/claude-0/s/453987530263/scratchpad/obra/fim/capa; R=/home/user/PoliLiving; f=$1
cd $R
for d in docs/obra-pombal-7f3k/media docs/obra-pombal-b-7f3k/ficheiros/media docs/habitacao-acessivel-9q2v/media; do
  n=$(echo $d | cut -d/ -f2); mkdir -p trabalho/guardas/anterior/$n
  [ -e $d/$f ] && cp --update=none $d/$f trabalho/guardas/anterior/$n/$f
  cp $K/media/$f $d/$f
done
mkdir -p trabalho/site/cycles/guardas && cp $K/media/$f trabalho/site/cycles/guardas/$f
python3 tools/marca/marca-agua.py docs/obra-pombal-7f3k/media docs/obra-pombal-b-7f3k/ficheiros/media docs/habitacao-acessivel-9q2v/media | tail -3
for p in docs/obra-pombal-7f3k/index.html docs/obra-pombal-b-7f3k/index.html docs/habitacao-acessivel-9q2v/index.html; do python3 tools/marca/rechavear.py $p | tail -1; done
