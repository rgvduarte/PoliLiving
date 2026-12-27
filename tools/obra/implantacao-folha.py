"""Dados da folha de implantação (folha 05 do PDF das plantas) a partir do estudo do terreno da Rua Quinta dos Pereiras.
   Lê o cena.json do estudo (pasta de trabalho, fora do repositório: $POLI_OBRA/terreno2/cena.json, ou o caminho dado) e escreve, ao lado deste
   ficheiro, implantacao-folha.json: tudo em metros, no referencial do estudo (norte para cima), já recortado à janela da folha. É este JSON,
   pequeno e guardado no repositório, que gerar-plantas.js lê; só é preciso voltar a correr isto se o estudo mudar.
     python3 tools/obra/implantacao-folha.py [cena.json]
   A leitura é a mesma de terreno-2/plantas.py: curvas de nível de metro a metro, ruas pelas bermas (faixa de 5,2 m), casas vizinhas, árvores,
   zona verde, lugares (os 17 à face da rua ficam fora do limite, com 0,3 m de folga), via e passeio dentro do terreno, linhas elétricas."""
import json, math, os, sys, cv2, numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiLineString, box
from shapely.ops import unary_union

AQUI = os.path.dirname(os.path.abspath(__file__))
TRAB = os.environ.get('POLI_OBRA') or os.path.join(AQUI, '.trabalho')
fonte = sys.argv[1] if len(sys.argv) > 1 else os.path.join(TRAB, 'terreno2', 'cena.json')
D = json.load(open(fonte))
JANELA = (-78.0, -62.0, 50.0, 40.0)                      # x0, y0, x1, y1 em metros: 128 x 102 m, que a 1:500 dá 256 x 204 mm
B = box(*JANELA)
r1 = lambda v: round(float(v), 2)
pts = lambda g: [[r1(x), r1(y)] for x, y in g.coords]
def linhas(geom):
    """Lista de polilinhas de uma geometria qualquer (linhas, anéis de polígonos), já cortada à janela."""
    g = geom.intersection(B)
    out = []
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        if p.geom_type == 'Polygon': out.append(pts(p.exterior)); out += [pts(i) for i in p.interiors]
        elif p.geom_type == 'LineString': out.append(pts(p))
        elif hasattr(p, 'geoms'): out += linhas(p)
    return [l for l in out if len(l) > 1]
def poligonos(geom):
    g = geom.intersection(B)
    return [pts(p.exterior) for p in getattr(g, 'geoms', [g]) if not p.is_empty and p.geom_type == 'Polygon']

ub, wb, c = np.array(D['ub']), np.array(D['wb']), np.array(D['centro']); L, PF = 19.62, 17.6
can = lambda x, a: c + ub * x + wb * a
terreno = Polygon(D['terreno'])
# os 17 lugares à face da rua ficam fora do limite do terreno, com 0,3 m de folga (como em terreno-2/plantas.py)
A, Bq = np.array(D['terreno'][0]), np.array(D['terreno'][3]); d = (Bq - A) / np.linalg.norm(Bq - A); FORA = np.array([d[1], -d[0]])
if np.dot(c - A, FORA) > 0: FORA = -FORA
pen = max(np.dot(np.array(q) - A, -FORA).max() for q in D['frente'])
frente = [[(np.array(q) + FORA * (pen + .3)).tolist() for q in qq] for qq in D['frente']] if pen > -.3 else D['frente']

# curvas de nível de metro a metro, do relevo original, reamostrado a 1 m; só a zona à volta da janela
gx = np.array(D['gx']); Z = np.array(D['ZZ0']) + D['base']; passo = (gx[-1] - gx[0]) / (len(gx) - 1)
i0, i1 = int((JANELA[0] - 40 - gx[0]) // passo), int((JANELA[2] + 40 - gx[0]) // passo) + 2
j0, j1 = int((JANELA[1] - 40 - gx[0]) // passo), int((JANELA[3] + 40 - gx[0]) // passo) + 2
Zc = Z[j0:j1, i0:i1]; x0, y0 = gx[i0], gx[j0]; nx, ny = int(round((i1 - i0 - 1) * passo)), int(round((j1 - j0 - 1) * passo))
Zf = cv2.resize(Zc.astype('f4'), (nx + 1, ny + 1), interpolation=cv2.INTER_CUBIC)
niveis = []
for nivel in range(int(math.floor(Zf.min())) + 1, int(math.ceil(Zf.max()))):
    cs, _ = cv2.findContours((Zf >= nivel).astype('u1'), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    for cc in cs:
        if len(cc) < 12: continue
        p = [(x0 + q[0][0], y0 + q[0][1]) for q in cc[::3]]
        for l in linhas(LineString(p + p[:1])): niveis.append({'z': nivel, 'p': l})

ruas = unary_union([LineString(v).buffer(2.6, cap_style='round', join_style='round') for v in D['vias']])
via = unary_union([Polygon(t) for t in D['via']]).simplify(.05)
passeio = unary_union([Polygon(t) for t in D['passeio']]).intersection(terreno).simplify(.05)
saida = {
    'leitura': 'metros, norte para cima, no referencial do estudo do terreno; janela: x0, y0, x1, y1 da folha a 1:500',
    'janela': list(JANELA), 'terreno': [[r1(x), r1(y)] for x, y in D['terreno']], 'area_terreno': round(terreno.area),
    'blocos': [[[r1(v) for v in can(i * L, -PF / 2)], [r1(v) for v in can((i + 1) * L, -PF / 2)], [r1(v) for v in can((i + 1) * L, PF / 2)], [r1(v) for v in can(i * L, PF / 2)]] for i in (-1, 0)],
    'bloco': {'comprimento': L, 'profundidade': PF, 'centro': [r1(v) for v in c], 'ub': [round(float(v), 5) for v in ub], 'wb': [round(float(v), 5) for v in wb],
              'rotulos': [[r1(v) for v in can(i * L / 2, 0)] for i in (-1, 1)]},
    'entradas': [{'p': [r1(v) for v in can(i * L, -PF / 2 - .2)], 'u': [round(float(v), 5) for v in ub], 'w': [round(float(v), 5) for v in wb]} for i in (-.5, .5)],
    'lugares_frente': [[[r1(a), r1(b)] for a, b in q] for q in frente], 'lugares_tras': [[[r1(a), r1(b)] for a, b in q] for q in D['tras']],
    'via': linhas(via.boundary), 'passeio': linhas(passeio.boundary), 'ruas': linhas(ruas.boundary),
    'casas': [p for h in D['casas'] if len(h['p']) > 2 for p in poligonos(Polygon(h['p']))],
    'arvores': [[r1(a[0]), r1(a[1]), r1(min(3.2, a[2] * .24))] for a in D['arvores'] if B.contains(Point(a[0], a[1])) and not terreno.contains(Point(a[0], a[1]))],
    'verde': poligonos(Polygon(D['verde'])), 'verde_borda': linhas(Polygon(D['verde']).boundary),      # a berma só pela linha real, nunca pelo corte da janela
    'at': [l for q in D['at'] for l in linhas(LineString(q))], 'mt': [l for q in D['mt'] for l in linhas(LineString(q))],
    'niveis': niveis,
}
alvo = os.path.join(AQUI, 'implantacao-folha.json')
with open(alvo, 'w', encoding='utf-8') as f:
    json.dump(saida, f, ensure_ascii=False, separators=(',', ':'))
    f.write('\n')
print(alvo, round(os.path.getsize(alvo) / 1024), 'kB;', len(niveis), 'curvas,', len(saida['casas']), 'casas,', len(saida['arvores']), 'árvores,', len(saida['lugares_frente']) + len(saida['lugares_tras']), 'lugares')
