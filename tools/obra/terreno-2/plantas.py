"""Plantas do terreno 2 com o traço de atelier do design system PoliLiving: papel branco, curvas de nível em fio claro, ruas só pelas bermas,
   casas vizinhas em cinzento claro, árvores em círculos, zona verde tramada, limite do terreno a laranja (a cor da marca, para o que é nosso),
   os dois blocos a preto cheio e texto Aileron pequeno, sem halo. Corre depois de prepara.py, na pasta do estudo (cena.json).
   plantas.py <modo> <pasta das fontes> <json das fontes>     modo: sitio (a envolvente), implantacao (os blocos), lugares (o estacionamento)
   Sem referência à cedência do terreno (decisão do cliente de 26 dez 2026): a zona verde é só "Zona verde"."""
import json, math, sys, os, cv2, numpy as np, base64
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
modo = sys.argv[1]; assert modo in ('sitio', 'implantacao', 'lugares')
D = json.load(open('cena.json'))
ALTO = os.environ.get('ALTO') == '1'      # versão ao alto, para o telemóvel: 1080 x 1350, enquadramento apertado e letra maior
W, H = (1080, 1350) if ALTO else (1920, 1080); FS = 1.45 if ALTO else 1.0
INK, TXT2, PAPEL, LARANJA = '#141414', '#8a8780', '#ffffff', '#cd500e'
NIVEL, BERMA, CASA, ARV, VERDE, VERDE_L, LUG = '#e6e4df', '#b9b6b0', '#e9e7e2', '#d3cfc7', '#c9d5bd', '#b9c8ab', '#f6dccd'
if modo == 'sitio': E0, E1, NC = (-112.0, 112.0, -6.0) if ALTO else (-190.0, 170.0, -6.0)
else: E0, E1, NC = (-62.0, 14.0, -8.5) if ALTO else (-88.5, 58.5, -9.4)
e = W / (E1 - E0); N0 = NC + H / e / 2; SITIO = modo == 'sitio'
f = lambda p: (round((p[0] - E0) * e, 1), round((N0 - p[1]) * e, 1))
atr = lambda k: ' '.join(f'{a.replace("_", "-")}="{b}"' for a, b in k.items())
pg = lambda ps, **k: '<polygon points="%s" %s/>' % (' '.join('%s,%s' % f(p) for p in ps), atr(k))
ln = lambda ps, **k: '<polyline points="%s" %s/>' % (' '.join('%s,%s' % f(p) for p in ps), atr(k))
def contornos(geom, **k):       # as bermas de uma união de polígonos
    gs = getattr(geom, 'geoms', [geom]); return ''.join(ln(list(g.exterior.coords), fill='none', **k) + ''.join(ln(list(i.coords), fill='none', **k) for i in g.interiors) for g in gs if not g.is_empty)
ub, wb, c = np.array(D['ub']), np.array(D['wb']), np.array(D['centro']); L, PF = 19.62, 17.6; can = lambda x, a: (c + ub * x + wb * a)
terreno = Polygon(D['terreno'])
# a aresta poente do terreno e a sua normal para fora: os 17 lugares à face da rua ficam todos fora do limite, com 0,3 m de folga
_A, _B = np.array(D['terreno'][0]), np.array(D['terreno'][3]); _d = (_B - _A) / np.linalg.norm(_B - _A); FORA = np.array([_d[1], -_d[0]])
if np.dot(c - _A, FORA) > 0: FORA = -FORA
_pen = max(np.dot(np.array(q) - _A, -FORA).max() for q in D['frente'])
if _pen > -.3: D['frente'] = [[(np.array(q) + FORA * (_pen + .3)).tolist() for q in qq] for qq in D['frente']]
o = [f'<rect width="{W}" height="{H}" fill="{PAPEL}"/>']
# curvas de nível de metro a metro, do relevo original, em fio claro
gx = np.array(D['gx']); Z = np.array(D['ZZ0']) + D['base']; passo = (gx[-1] - gx[0]) / (len(gx) - 1)
n = int(round(gx[-1] - gx[0])); Zf = cv2.resize(Z.astype('f4'), (n + 1, n + 1), interpolation=cv2.INTER_CUBIC)
for nivel in range(int(math.floor(Z.min())) + 1, int(math.ceil(Z.max()))):
    cs, _ = cv2.findContours((Zf >= nivel).astype('u1'), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    for cc in cs:
        if len(cc) < 12: continue
        pts = [(gx[0] + p[0][0], gx[0] + p[0][1]) for p in cc[::3]]
        o.append(ln(pts + pts[:1], fill='none', stroke=NIVEL, stroke_width=.8, stroke_linejoin='round'))
# ruas pelas bermas; casas vizinhas em cinzento, sem contorno; árvores em círculos
ruas = unary_union([LineString(v).buffer(2.6, cap_style='round', join_style='round') for v in D['vias']])
o.append(contornos(ruas, stroke=BERMA, stroke_width=.9))
for h in D['casas']:
    if len(h['p']) > 2: o.append(pg(h['p'], fill=CASA))
for a in D['arvores']:
    if not terreno.contains(Point(a[0], a[1])):
        x, y = f(a); o.append(f'<circle cx="{x}" cy="{y}" r="{round(min(3.2, a[2] * .24) * e, 1)}" fill="none" stroke="{ARV}" stroke-width=".8"/>')
# zona verde tramada; dentro do terreno só linhas: caminho, passeio e lugares
tr = 8 if SITIO else 11
o.append(f'<defs><pattern id="trama" patternUnits="userSpaceOnUse" width="{tr}" height="{tr}" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="{tr}" stroke="{VERDE}" stroke-width=".9"/></pattern></defs>')
o.append(pg(D['verde'], fill='url(#trama)', stroke=VERDE_L, stroke_width=.9))
o.append(contornos(unary_union([Polygon(t) for t in D['via']]).simplify(.05), stroke=BERMA, stroke_width=.8))
o.append(contornos(unary_union([Polygon(t) for t in D['passeio']]).intersection(terreno).simplify(.05), stroke=BERMA, stroke_width=.8))      # o passeio é só dentro do terreno
for q in D['tras'] + D['frente']:
    if modo == 'lugares': o.append(pg(q, fill=LUG, stroke=LARANJA, stroke_width=.8))
    else: o.append(pg(q, fill='none', stroke=BERMA, stroke_width=.8))
# o limite do terreno, a laranja; os blocos, a preto
o.append(pg(D['terreno'], fill='none', stroke=LARANJA, stroke_width=1.6 if not SITIO else 1.3, stroke_dasharray='10 5' if not SITIO else '7 4', stroke_linejoin='round'))
for i in (-1, 0): o.append(pg([can(i * L, -PF / 2), can((i + 1) * L, -PF / 2), can((i + 1) * L, PF / 2), can(i * L, PF / 2)], fill=INK, stroke=PAPEL, stroke_width=1.6 if not SITIO else 1))
def tx(p, s, t=19, peso=400, anc='middle', rot=0, cor=INK, esp=0):
    t = round(t * FS, 1); esp = round(esp * FS, 1); x, y = f(p); return f'<text x="{x}" y="{y}" font-size="{t}" font-weight="{peso}" text-anchor="{anc}" fill="{cor}" dominant-baseline="middle"' + (f' letter-spacing="{esp}"' if esp else '') + (f' transform="rotate({rot} {x} {y})"' if rot else '') + f'>{s}</text>'
def mai(p, s, anc='middle', rot=0, t=13):      # etiqueta de contexto: maiúsculas pequenas e espaçadas, em cinzento
    return tx(p, s.upper(), t, 400, anc, rot, TXT2, round(t * .16, 1))
def chamada(a, b): x, y = f(b); return ln([a, b], fill='none', stroke=INK, stroke_width=.9) + f'<circle cx="{x}" cy="{y}" r="2.2" fill="{INK}"/>'
rb = -math.degrees(math.atan2(ub[1], ub[0]))
if not SITIO:
    for i in (-.5, .5):     # as entradas dos blocos, do lado da rua
        m = can(i * L, -PF / 2 - .2); o.append(pg([m - ub * .75 - wb * 1.4, m + ub * .75 - wb * 1.4, m], fill=LARANJA))
    o += [tx(can(-L / 2, .5), 'Bloco 1', 22, 600, rot=rb, cor=PAPEL), tx(can(-L / 2, 3.3), '16 casas', 17, 400, rot=rb, cor=PAPEL),
          tx(can(L / 2, .5), 'Bloco 2', 22, 600, rot=rb, cor=PAPEL), tx(can(L / 2, 3.3), '16 casas', 17, 400, rot=rb, cor=PAPEL)]
def cota(a, b, s, fora):
    a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); r = -math.degrees(math.atan2(d[1], d[0])); r = (r + 90) % 180 - 90; p, q = a + fora, b + fora
    if np.dot(n, (p + q) / 2 - c) < 0: n = -n
    return ln([p, q], fill='none', stroke=INK, stroke_width=.8) + ''.join(ln([z - (n - d) * .45, z + (n - d) * .45], fill='none', stroke=INK, stroke_width=.9) for z in (p, q)) + tx((p + q) / 2 + n * 1.4, s, 17, 600, rot=r)
if modo == 'implantacao':
    o.append(cota(can(-L, PF / 2), can(L, PF / 2), '39,2 m', wb * 2.0)); o.append(cota(can(L, -PF / 2), can(L, PF / 2), '17,6 m', ub * 1.8))
    for l in D['at']: o.append(ln(l, fill='none', stroke=TXT2, stroke_width=1.1, stroke_dasharray='9 6'))
    for l in D['mt']: o.append(ln(l, fill='none', stroke=TXT2, stroke_width=.9, stroke_dasharray='3 6'))
    def x_em(l, y):
        for (xa, ya), (xb, yb) in zip(l, l[1:]):
            if (ya - y) * (yb - y) <= 0 and ya != yb: return xa + (xb - xa) * (y - ya) / (yb - ya)
    xa = min(x_em(l, -49.4) for l in D['at'] if x_em(l, -49.4) is not None)
    o += [mai((xa - 1.5, -49.4), 'Alta tensão', 'end'), mai((-47, -21.8), 'Média tensão', 'end')]
if SITIO:
    o += [mai((40, 8), 'Zona verde'), mai((-47, -16), 'Rua Quinta dos Pereiras', rot=-86)]
    E50, NORTE = ((-104, -125), (-100, -100)) if ALTO else ((-114, -90), (-110, -70))
    ya, yb, yc = (47.5, 40.3, 33.6) if ALTO else (43.5, 38.6, 34.0)      # ao alto a letra é maior: linhas mais afastadas
    o += [tx((-64, ya), 'Terreno', 22, 600, anc='start'), tx((-64, yb), 'Rua Quinta dos Pereiras', 19, 400, anc='start'), tx((-64, yc), '2 158 m²', 19, 400, anc='start'), chamada((-46, yc - 3), (-27.5, 5.2))]
    xs, ys = f(E50); s = 50 * e
    o.append(f'<g stroke="{INK}" stroke-width=".9" fill="none"><path d="M{xs} {ys}h{s}M{xs} {ys-5}v10M{xs+s/2} {ys-3}v6M{xs+s} {ys-5}v10"/></g>' + mai((E50[0] + 50 + 2.5, E50[1]), '50 m', 'start'))
    xn, yn = f(NORTE)
elif ALTO:      # ao alto: as etiquetas de fora passam para cima e para baixo do terreno
    o += [mai((11.8, -6), 'Zona verde', rot=-73), mai((-47.5, -3), 'Rua Quinta dos Pereiras', rot=-86)]
    o += [tx((-60, 35.5), 'Terreno', 22, 600, anc='start'), tx((-60, 32.3), 'Rua Quinta dos Pereiras', 19, 400, anc='start'), tx((-60, 29.2), '2 158 m²', 19, 400, anc='start'), chamada((-45, 27.6), (-30, 6))]
    o += [tx((-55.5, -28), '17 lugares', 20, 600), tx((-55.5, -31.1), 'à face da rua', 18, 400), chamada((-49.5, -27.6), (-42.2, -26.4))]
    o += [tx((3, 35.3), '30 lugares', 20, 600), tx((3, 32.2), 'dentro do terreno', 18, 400), chamada((3, 30.2), (10.2, 18.6))]
    o += [mai((-17, -46.4), 'Entrada de carros'), chamada((-29.4, -46.4), (-35.6, -43.8))]
    if modo == 'lugares':
        pm = _A + (_B - _A) * .62 - FORA * 1.25
        o += [mai(tuple(pm), 'Passeio', rot=-86), tx((13, -50.5), '47 lugares no total', 20, 600, anc='end')]
    xs, ys = f((-60, 22.5)); s = 20 * e
    o.append(f'<g stroke="{INK}" stroke-width=".9" fill="none"><path d="M{xs} {ys}h{s}M{xs} {ys-5}v10M{xs+s/2} {ys-3}v6M{xs+s} {ys-5}v10"/></g>' + mai((-60 + 20 + 1.2, 22.5), '20 m', 'start'))
    xn, yn = f((-56.4, 13.5))
else:
    o += [mai((14, -3), 'Zona verde', 'start'), mai((-45.8, -3), 'Rua Quinta dos Pereiras', rot=-86)]
    o += [tx((-14, 30.6), 'Terreno', 22, 600, anc='start'), tx((-14, 27.5), 'Rua Quinta dos Pereiras', 19, 400, anc='start'), tx((-14, 24.6), '2 158 m²', 19, 400, anc='start'), chamada((-10, 22.4), (-8, 14.1))]
    o += [tx((-53.2, -28), '17 lugares', 20, 600), tx((-53.2, -31.1), 'à face da rua', 18, 400), chamada((-46.4, -27.6), (-41.6, -26.4))]
    o += [tx((19.5, -31.5), '30 lugares', 20, 600), tx((19.5, -34.6), 'dentro do terreno', 18, 400), chamada((11.4, -31.2), (-.6, -27.2))]
    o += [mai((-17, -46.4), 'Entrada de carros'), chamada((-29.4, -46.4), (-35.6, -43.8))]
    if modo == 'lugares':
        pm = _A + (_B - _A) * .62 - FORA * 1.25      # a meio da faixa do passeio, do lado de dentro do limite
        o += [mai(tuple(pm), 'Passeio', rot=-86), tx((19.5, -40.2), '47 lugares no total', 20, 600)]
    xs, ys = f((-47.6, 27.2)); s = 20 * e
    o.append(f'<g stroke="{INK}" stroke-width=".9" fill="none"><path d="M{xs} {ys}h{s}M{xs} {ys-5}v10M{xs+s/2} {ys-3}v6M{xs+s} {ys-5}v10"/></g>' + mai((-47.6 + 20 + 1.2, 27.2), '20 m', 'start'))
    xn, yn = f((-56.4, 19))
o.append(f'<g fill="none" stroke="{INK}" stroke-width=".9"><path d="M{xn} {yn+24}V{yn-20}M{xn-6} {yn-10}L{xn} {yn-22}L{xn+6} {yn-10}"/></g>' + f'<text x="{xn}" y="{yn-33}" font-size="{round(14 * FS, 1)}" font-weight="600" text-anchor="middle" fill="{INK}" letter-spacing="2">N</text>')
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
F = sys.argv[2]; fontes = ''.join(f"@font-face{{font-family:Aileron;font-weight:{w};src:url(data:font/{x};base64,{b64(F+'/'+n)})}}" for w, n, x in json.loads(sys.argv[3]))
open('planta-%s.html' % modo, 'w').write(f'<!doctype html><meta charset=utf-8><style>{fontes}*{{margin:0}}svg{{display:block;font-family:Aileron}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + ''.join(o) + '</svg>')
print('planta-%s.html' % modo)
