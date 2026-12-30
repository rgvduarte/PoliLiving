#!/usr/bin/env bash
S=/tmp/claude-0/s/453987530263/scratchpad
export POLI_OBRA=$S/obra POLI_BASE=$S/obra/fim/capa/codigo PYTHONDONTWRITEBYTECODE=1
cd $POLI_BASE || exit 1
for v in frente tras; do
  [ -s $S/plat/hero/final/$v.final.json ] && continue
  nice -n 10 $S/bl/bin/python -W ignore $S/plat/hero/hero.py --vista $v --saida $S/plat/hero/final --res 2400x1500 --amostras 64 --fios 2 --lente 50 --el 16 --az 158 --dist 78 2>&1 | grep -E "fim|Error|erro"
  python3 -I $S/plat/hero/recorta.py $S/plat/hero/final $v
done
echo FIM hero
