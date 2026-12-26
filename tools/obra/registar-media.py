#!/usr/bin/env python3
"""Regista como definitivos os ficheiros de media que não passam por montar-clips.sh (capa e plataforma), para gerar-pagina.js --final os aceitar.
   registar.py <registo-media.json> <origem> <ficheiro> [...]    a origem é o ficheiro de que as imagens saíram; se mudar, o gerador avisa"""
import hashlib, json, os, sys, time
reg, origem, fs = sys.argv[1], os.path.realpath(sys.argv[2]), sys.argv[3:]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
q = json.load(open(reg)) if os.path.exists(reg) else {}
so, quando = sha(origem), time.strftime('%Y-%m-%d %H:%M:%S')
for f in fs: q[sha(f)] = {'ficheiro': os.path.basename(f), 'feito': quando, 'imagem': origem, 'imagem_sha1': so, 'provisorio': False}
json.dump(q, open(reg + '.parte', 'w'), ensure_ascii=False, indent=1, sort_keys=True); os.replace(reg + '.parte', reg)
print(len(fs), 'registados')
