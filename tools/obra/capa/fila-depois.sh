#!/bin/bash
# depois dos filmes: a capa ao alto com a marcha de 13h22 (traçado, montagem e instalação na prévia). Retoma onde ficou.
O=${OBRA:?define OBRA=<pasta de trabalho da obra>}; . $O/fim/capa/codigo/amb.sh; C=$O/fim/capa/codigo; A=$O/vida/codigo-antigo; P=$O/../bl/bin/python
while pgrep -f "obra/fila-filmes.sh" >/dev/null; do sleep 30; done
echo "$(date +%H:%M) filmes acabados; traçado da capa ao alto (marcha de 13h22)"
mkdir -p $O/vida/alta-antigo
for t in 1 2 3; do nice -n 15 $P -W ignore $A/vida.py tracar --vista alta --saida $O/vida/alta-antigo --amostras 48 --fios 4 >> $O/vida/alta-antigo.log 2>&1 && break; sleep 5; done
n=$(ls $O/vida/alta-antigo/i*.npz 2>/dev/null | wc -l); echo "$(date +%H:%M) traçado alta-antigo: $n de 720"
[ "$n" = 720 ] || { echo "FALHOU traçado"; exit 1; }
while pgrep -f "render-final.sh" >/dev/null; do sleep 30; done
bash $O/vida/monta-antigo.sh alta && bash $O/vida/instala.sh alta
echo "$(date +%H:%M) FIM fila-depois"
