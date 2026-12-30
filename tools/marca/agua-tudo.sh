#!/bin/bash
# Marca d'água em toda a media publicada e chaves de cache das apresentações. Correr a partir da raiz do repositório.
set -u
cd "$(dirname "$0")/../.."
diz(){ echo "$(date '+%F %T')  $*"; }
for d in docs/media docs/obra-pombal-7f3k/media docs/habitacao-acessivel-9q2v/media docs/obra-pombal-b-7f3k/ficheiros/media; do
  diz "pasta $d"; python3 tools/marca/marca-agua.py "$d" | tail -1
done
for p in docs/obra-pombal-7f3k/index.html docs/habitacao-acessivel-9q2v/index.html docs/obra-pombal-b-7f3k/index.html; do python3 tools/marca/rechavear.py "$p"; done
diz "FIM agua-tudo"
