#!/usr/bin/env bash
S=/tmp/claude-0/s/453987530263/scratchpad
export POLI_OBRA=$S/obra POLI_BASE=$S/obra/fim/capa/codigo PYTHONDONTWRITEBYTECODE=1
cd $POLI_BASE || exit 1
for v in frente tras; do
  [ -s $S/plat/hero/final2/$v.json ] && continue
  nice -n 10 $S/bl/bin/python -W ignore $S/plat/hero/hero2.py --vista $v --saida $S/plat/hero/final2 --res 2400x1350 --amostras 64 --fios 3 --el 6 --alvo 0.5 --dist 95 --lente 55 --bosque 2>&1 | grep -E "^fim|^cena|^traçado|bosque|Traceback|line "
done
echo FIM hero2
