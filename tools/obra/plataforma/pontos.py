#!/usr/bin/env python3
"""Marcas e zonas dos ecrãs do capítulo "plataforma": escreve pontos.json e prova/pontos-*.png.

Para cada ecrã: a marca (x, y; ao alto xm, ym) e a zona a ver de perto (v; ao alto vm), como [x, y, parte da largura], tudo de 0 a 1.
O centro da zona é procurado para que, nas janelas de imagem da apresentação, nenhum texto fique cortado na margem e o alvo caiba todo.
As contas da janela são as de enquadrar() na página. Lê os textos de ecras.json, escrito por capturar-plataforma.js.
"""
import json, os
from PIL import Image, ImageDraw
AQ = os.path.dirname(os.path.abspath(__file__)); E = json.load(open(os.path.join(AQ, 'ecras.json')))
# Janelas da imagem: ecrã, largura e altura da janela, densidade
J = [('1920x1080', 1306, 1080, 1), ('2560x1440', 1741, 1440, 1), ('1440x900', 979, 900, 2), ('1366x768', 929, 768, 1), ('1280x720', 870, 720, 1.5), ('1024x768', 717, 678, 2), ('844x390', 490, 390, 3)]
# marca, alvo [x0, y0, x1, y1] em frações e larguras a experimentar; sem alvo, a zona é a que está escrita (e só se confirma);
# sem nada, o ecrã já está todo à vista e aproximar cortava texto
P = {
 'estado':      ((.8000, .5050), None, (.728, .4425, .33)),
 'alertas':     ((.2820, .4260), None, (.535, .650, .42)),
 'energia':     ((.5950, .3750), None, ()),
 'casa':        ((.3680, .5150), (.285, .315, .648, .868), (.40, .42, .44, .38)),
 'privacidade': ((.8650, .6730), (.566, .238, .911, .832), (.44, .435, .43, .42)),
 'registo':     ((.7600, .3680), None, ()),
}
M = {'estado': (.680, .655), 'alertas': (.930, .330), 'energia': (.5410, .5850), 'casa': (.325, .466), 'privacidade': (.850, .665), 'registo': (.900, .622)}


def textos(i, forma):
    b = E[i][forma]; W, H = b['vista']['width'], b['vista']['height']
    return [(t['x'] / W, t['y'] / H, t['d'] / W, t['b'] / H, t['t']) for t in b['textos']]


def vista(v, j):
    _, w, h, d = j; a = 16 / 9; cobre = max(w, h * a); L = max(cobre, min(w / v[2], max(1.35 * cobre, 2.1 * 2880 / d)))
    lw, lh = w / L, h / (L / a); x = min(max(v[0] - lw / 2, 0), 1 - lw); y = min(max(v[1] - lh / 2, 0), 1 - lh)
    return x, y, x + lw, y + lh


def corta(r, T):
    x0, y0, x1, y1 = r; e, T = .0015, [(a - .002, b - .005, c + .002, d + .005, n) for a, b, c, d, n in T]     # com uma folga à volta da letra
    return [t[4] for t in T if t[2] > x0 + e and t[0] < x1 - e and t[3] > y0 + e and t[1] < y1 - e and (t[0] < x0 - e or t[2] > x1 + e or t[1] < y0 - e or t[3] > y1 + e)]


def procura(alvo, larg, T):
    melhor = None
    for l in larg:
        for i in range(120):
            for k in range(220):
                v = (.2 + i * .005, .25 + k * .002, l); n = 0; sobra = 0
                for j in J:
                    r = vista(v, j)
                    if r[0] > alvo[0] or r[1] > alvo[1] or r[2] < alvo[2] or r[3] < alvo[3]: n += 10
                    n += len(corta(r, T))
                    if n and melhor and n > melhor[0]: break
                p = (n, abs(v[0] - (alvo[0] + alvo[2]) / 2) + abs(v[1] - (alvo[1] + alvo[3]) / 2) + 2 * (l - larg[0] if l > larg[0] else 0))
                if melhor is None or p < melhor[:2]: melhor = p + (v,)
        if melhor[0] == 0: break
    return melhor


S = {}
for i, ((x, y), alvo, larg) in P.items():
    T = textos(i, 'baixo') + ([(.25, .3, .534, .99, 'tabela')] if i in ('estado', 'privacidade') else []); v, n = None, 0
    if alvo: n, _, v = procura(alvo, larg, T); v = [round(q, 3) for q in v]
    elif larg: v = list(larg)
    toca = [t[4] for t in T if t[4] != 'tabela' and t[0] - .013 < x < t[2] + .013 and t[1] - .022 < y < t[3] + .022]
    mx, my = M[i]; TM = textos(i, 'alto'); tm = [t[4] for t in TM if t[0] - .045 < mx < t[2] + .045 and t[1] - .036 < my < t[3] + .036]
    S[i] = {'imagem': 'plataforma' if i == 'estado' else 'plataforma-privacidade-registo' if i == 'registo' else 'plataforma-' + i, 'x': x, 'y': y, 'v': v, 'xm': mx, 'ym': my, 'vm': [.5, .5, 1]}
    if v: print(i, 'zona', v, 'corta', {j[0]: corta(vista(v, j), T) for j in J if corta(vista(v, j), T)})
    print(i, 'marca sobre texto:', toca, 'ao alto:', tm)
    nome = S[i]['imagem']; im = Image.open(os.path.join(AQ, 'media', nome + '.webp')).convert('RGB'); d = ImageDraw.Draw(im)
    if v:
        for j, c in ((J[0], (0, 90, 200)), (J[2], (0, 150, 90)), (J[6], (180, 0, 160))): r = vista(v, j); d.rectangle((r[0] * 1920, r[1] * 1080, r[2] * 1920, r[3] * 1080), outline=c, width=4)
    d.ellipse((x * 1920 - 20, y * 1080 - 20, x * 1920 + 20, y * 1080 + 20), fill=(205, 80, 14), outline=(255, 255, 255), width=4)
    a = Image.open(os.path.join(AQ, 'media', nome + '-m.webp')).convert('RGB'); d = ImageDraw.Draw(a); d.ellipse((mx * 1080 - 40, my * 1350 - 40, mx * 1080 + 40, my * 1350 + 40), fill=(205, 80, 14), outline=(255, 255, 255), width=6)
    a = a.resize((864, 1080)); F = Image.new('RGB', (1920 + 874, 1080), (200, 200, 200)); F.paste(im, (0, 0)); F.paste(a, (1930, 0)); F.save(os.path.join(AQ, 'prova', f'pontos-{i}.png'))
# Os cinco pontos sobre a imagem do capítulo, para o caso de se quererem marcas em vez de só pílulas
S['sobre-plataforma'] = {'Estado': [.446, .753], 'Alertas': [.8230, .3790], 'Energia': [.7560, .3930], 'Casa': [.8000, .5050], 'Privacidade': [.7200, .7590]}
json.dump(S, open(os.path.join(AQ, 'pontos.json'), 'w'), ensure_ascii=False, indent=1)
