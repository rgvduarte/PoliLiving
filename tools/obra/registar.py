"""Regista ficheiros de media aprovados como definitivos em registo-media.json (só bookkeeping da pasta de trabalho).
   python3 -I registar.py <media> <registo> <ficheiro>...        origem = o próprio ficheiro
   python3 -I registar.py <media> <registo> --refrescar <origem> <ficheiro>...   mantém a entrada e atualiza o sha da origem (já se verificou que o ficheiro continua certo)"""
import hashlib, json, os, sys, time
from PIL import Image
media, reg = sys.argv[1:3]; args = sys.argv[3:]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
q = json.load(open(reg))
origem = None
if args and args[0] == '--refrescar': origem = os.path.realpath(args[1]); args = args[2:]
for f in args:
    p = os.path.join(media, f); h = sha(p)
    if origem:
        r = q.get(h)
        if not r: sys.exit('sem entrada para ' + f)
        r['imagem'] = origem; r['imagem_sha1'] = sha(origem); r['provisorio'] = False; print('refrescado', f); continue
    e = {'ficheiro': f, 'feito': time.strftime('%Y-%m-%d %H:%M:%S'), 'imagem': os.path.realpath(p), 'imagem_sha1': h, 'provisorio': False, 'nota': 'aprovado na página publicada; origem = o próprio ficheiro'}
    try: e['imagem_tamanho'] = '%dx%d' % Image.open(p).size
    except Exception: pass
    q[h] = e; print('registado', f)
json.dump(q, open(reg + '.parte', 'w'), ensure_ascii=False, indent=1, sort_keys=True); os.replace(reg + '.parte', reg)
