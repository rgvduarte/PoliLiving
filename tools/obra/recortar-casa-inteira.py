"""Recorta as imagens finais da casa inteira (interiores.py --capitulo casa-inteira) ao que não é fundo, com margem, e instala em media/.
Uso: python3 -I recortar-casa-inteira.py <pasta com casa-inteira.png e casa-inteira-m.png> <docs/obra-pombal-7f3k/media>"""
import sys, os, json, numpy as np
from PIL import Image
F, M = sys.argv[1], sys.argv[2]
RECORTES = {}                                   # fração da imagem renderizada que ficou: as âncoras (interiores.py --ancoras) corrigem-se por isto
def recorta(png, prop, margem=.05):
    im = Image.open(png).convert('RGB'); a = np.asarray(im).astype(int)
    fundo = a[2, 2]; dif = np.abs(a - fundo).sum(2) > 40
    ys, xs = np.where(dif); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w, h = x1 - x0, y1 - y0; w2, h2 = w * (1 + 2 * margem), h * (1 + 2 * margem)
    if w2 / h2 < prop: w2 = h2 * prop
    else: h2 = w2 / prop
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    W, H = im.size; w2, h2 = min(w2, W), min(h2, H)
    if w2 / h2 < prop - 1e-6: h2 = w2 / prop
    if w2 / h2 > prop + 1e-6: w2 = h2 * prop
    l = min(max(cx - w2 / 2, 0), W - w2); t = min(max(cy - h2 / 2, 0), H - h2)
    c = im.crop((int(l), int(t), int(l + w2), int(t + h2))); print(png.split('/')[-1], 'caixa', (x0, y0, x1, y1), 'recorte', c.size)
    RECORTES[png.split('/')[-1][:-4]] = {'l': round(int(l) / W, 5), 't': round(int(t) / H, 5), 'w': round(int(l + w2) / W - int(l) / W, 5), 'h': round(int(t + h2) / H - int(t) / H, 5)}
    return c
g = recorta(F + '/casa-inteira.png', 16 / 9)
g.resize((2880, 1620), Image.LANCZOS).save(M + '/casa-inteira-g.webp', quality=88, method=6)
g.resize((1920, 1080), Image.LANCZOS).save(M + '/casa-inteira.webp', quality=88, method=6)
# ao alto a página dá à imagem a altura W/proporção que o texto deixar: recorte à proporção da própria casa (quase quadrada), com margem,
# para a casa encher a faixa sem se cortar; o fundo liso continua para os lados
def prop_casa(png, margem=.05):
    a = np.asarray(Image.open(png).convert('RGB')).astype(int); dif = np.abs(a - a[2, 2]).sum(2) > 40; ys, xs = np.where(dif)
    return min(1.3, max(.9, (xs.max() - xs.min()) / (ys.max() - ys.min())))
pm = prop_casa(F + '/casa-inteira-m.png'); m = recorta(F + '/casa-inteira-m.png', pm)
m.resize((1080, round(1080 / pm)), Image.LANCZOS).save(M + '/casa-inteira-m.webp', quality=88, method=6); print('ao alto', round(pm, 3), (1080, round(1080 / pm)))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recorte-casa-inteira.json'), 'w') as f:
    json.dump(RECORTES, f, indent=1); f.write('\n')
print('recortes', RECORTES)
