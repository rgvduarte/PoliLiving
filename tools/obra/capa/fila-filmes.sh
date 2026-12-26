#!/bin/bash
# filmes dos dois capítulos finais, um de cada vez: imagens pares, depois as ímpares onde a câmara anda depressa (repasse.py),
# montagem com interpolação (montar-interp.sh). Retoma onde ficou: imagens já gravadas não se repetem. Não publica.
O=${OBRA:?define OBRA=<pasta de trabalho da obra>}; . $O/fim/capa/codigo/amb.sh; C=$O/fim/capa/codigo; P=$O/../bl/bin/python
passo(){ local nome=$1; shift; for t in 1 2 3; do nice -n 12 $P -W ignore "$@" >> $O/filmes/$nome.log 2>&1 && return 0; sleep 5; done; echo "FALHOU $nome"; return 1; }
filme(){ # <id> <script> <N> <amostras>
  local id=$1 py=$2 N=$3 am=$4 lista
  passo $id $py filme --imagens 0-$((N - 1)) --passo 2 --res 1920x1080 --amostras $am --fios 4 --saida $O/filmes/$id || return 1
  lista=$(python3 -I $O/filmes/repasse.py $O/filmes/$id $N 0.60); echo "$(date +%H:%M) pares de $id feitas; repasse: ${lista:-nenhum}"
  [ -z "$lista" ] || passo $id-repasse $py filme --lista $lista --res 1920x1080 --amostras $am --fios 4 --saida $O/filmes/$id || return 1
  bash $O/filmes/montar-interp.sh $id $N >> $O/filmes/$id-monta.log 2>&1 && echo "$(date +%H:%M) montado $id" || echo "FALHOU montagem $id"
}
mkdir -p $O/filmes/bairro $O/filmes/terreno-2
filme bairro $C/bairro.py 240 24
filme terreno-2 $C/terreno2.py 288 32
echo "$(date +%H:%M) FIM fila-filmes"
