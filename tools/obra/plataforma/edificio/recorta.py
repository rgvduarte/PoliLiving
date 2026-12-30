#!/usr/bin/env python3
"""Recorta a imagem traçada pela caixa do alfa, com margem, e passa o JSON para as coordenadas do recorte. Escreve <vista>.webp e <vista>.json finais."""
import json, sys
from PIL import Image
pasta, vista = sys.argv[1], sys.argv[2]
im = Image.open(f'{pasta}/{vista}.png').convert('RGBA'); W, H = im.size
# a sombra no chão fica suave: só os píxeis semitransparentes (a sombra do apanhador) perdem metade do alfa
import numpy as np
ar = np.asarray(im).copy(); al = ar[..., 3].astype(float); lum = ar[..., :3].mean(-1)
sombra = (al < 250) & (lum < 60); al[sombra] *= 0.45; ar[..., 3] = al.astype('uint8'); im = Image.fromarray(ar)
a = im.getchannel('A').point(lambda v: 255 if v > 40 else 0); x0, y0, x1, y1 = a.getbbox()
m = int(0.03 * W); x0, y0, x1, y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
im = im.crop((x0, y0, x1, y1)); w, h = im.size
im.save(f'{pasta}/{vista}.webp', quality=90, method=6)
J = json.load(open(f'{pasta}/{vista}.json'))
tr = lambda p: [round((p[0] * W - x0) / w, 4), round((p[1] * H - y0) / h, 4)]
for k, v in J['fracoes'].items():
    v['poly'] = [[tr(p) for p in pl] for pl in v['poly']]; v['ancora'] = tr(v['ancora'])
J['res'] = [w, h]
json.dump(J, open(f'{pasta}/{vista}.final.json', 'w'), separators=(',', ':'))
print(vista, 'recorte', (x0, y0, x1, y1), 'final', (w, h))
