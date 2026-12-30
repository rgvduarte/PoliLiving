#!/usr/bin/env python3
"""Mete em docs/plataforma.html, entre /* HERO-INICIO */ e /* HERO-FIM */, as projeções das frações das duas vistas fixas do edifício
(frente.final.json e tras.final.json, escritos por hero.py + recorta.py, ou frente.json e tras.json inteiros, de hero2.py).   hero-json.py <pasta com os .final.json>"""
import json, re, sys
pasta = sys.argv[1]
import os
H = {v: json.load(open(next(f for f in (f'{pasta}/{v}.final.json', f'{pasta}/{v}.json') if os.path.exists(f)))) for v in ('frente', 'tras')}
js = 'const HERO = ' + json.dumps({v: {'res': H[v]['res'], 'f': H[v]['fracoes']} for v in H}, separators=(',', ':')) + ';'
p = 'docs/plataforma.html'; s = open(p, encoding='utf-8').read()
s2 = re.sub(r'/\* HERO-INICIO \*/.*?/\* HERO-FIM \*/', '/* HERO-INICIO */ ' + js + ' /* HERO-FIM */', s, flags=re.S)
assert s2 != s or js in s
open(p, 'w', encoding='utf-8').write(s2); print('HERO atualizado', {v: H[v]['res'] for v in H})
