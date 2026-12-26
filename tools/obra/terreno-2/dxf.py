"""Implantação do terreno 2 em DXF, para o arquiteto abrir no CAD. Coordenadas PT-TM06/ETRS89 (EPSG:3763), metros.
   Sai de cena.json (metros, origem no pino) somando o pino (X, Y de consulta.py).   dxf.py <saída.dxf>"""
import json, math, sys, cv2, numpy as np, ezdxf
from ezdxf.enums import TextEntityAlignment
D = json.load(open('cena.json')); X, Y = -42990.4, 26770.91
ub, wb, c = np.array(D['ub']), np.array(D['wb']), np.array(D['centro']); L, PF = 19.62, 17.6; can = lambda x, a: (c + ub * x + wb * a)
g = lambda p: (round(float(p[0]) + X, 3), round(float(p[1]) + Y, 3))     # ao milímetro
doc = ezdxf.new('R2010', setup=True); doc.header['$INSUNITS'] = 6; doc.header['$MEASUREMENT'] = 1
msp = doc.modelspace()
CAM = {'TERRENO': (30, 'DASHED', 0.5), 'BLOCOS': (7, 'CONTINUOUS', 0.7), 'BLOCOS-TEXTO': (7, 'CONTINUOUS', 0.18), 'ESTACIONAMENTO': (8, 'CONTINUOUS', 0.25),
       'ACESSO-E-PASSEIO': (8, 'CONTINUOUS', 0.25), 'ZONA-VERDE': (3, 'CONTINUOUS', 0.25), 'EDIFICIOS-EXISTENTES': (9, 'CONTINUOUS', 0.25), 'EIXOS-DAS-VIAS': (9, 'DASHDOT', 0.18),
       'LINHAS-ELETRICAS': (1, 'DASHED', 0.25), 'CURVAS-DE-NIVEL': (9, 'CONTINUOUS', 0.13), 'COTAS': (7, 'CONTINUOUS', 0.18), 'NOTAS': (7, 'CONTINUOUS', 0.18)}
for n, (cor, tl, esp) in CAM.items():
    doc.layers.add(n, color=cor, linetype=tl, lineweight=int(esp * 100))
def pol(ps, camada, fechado=True): msp.add_lwpolyline([g(p) for p in ps], close=fechado, dxfattribs={'layer': camada})
pol(D['terreno'], 'TERRENO')
for i in (-1, 0): pol([can(i * L, -PF / 2), can((i + 1) * L, -PF / 2), can((i + 1) * L, PF / 2), can(i * L, PF / 2)], 'BLOCOS')
rb = math.degrees(math.atan2(ub[1], ub[0]))
for i, nome in ((-L / 2, 'BLOCO 1'), (L / 2, 'BLOCO 2')):
    msp.add_text(nome, height=1.6, rotation=rb, dxfattribs={'layer': 'BLOCOS-TEXTO'}).set_placement(g(can(i, 1.2)), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_text('16 CASAS', height=1.0, rotation=rb, dxfattribs={'layer': 'BLOCOS-TEXTO'}).set_placement(g(can(i, -1.4)), align=TextEntityAlignment.MIDDLE_CENTER)
for q in D['tras'] + D['frente']: pol(q, 'ESTACIONAMENTO')
for kk in ('via', 'passeio'):
    for t in D[kk]: pol(t, 'ACESSO-E-PASSEIO')
pol(D['verde'], 'ZONA-VERDE')
for h in D['casas']:
    if len(h['p']) > 2: pol(h['p'], 'EDIFICIOS-EXISTENTES')
for v in D['vias']: pol(v, 'EIXOS-DAS-VIAS', False)
for l in D['at'] + D['mt']: pol(l, 'LINHAS-ELETRICAS', False)
gx = np.array(D['gx']); Z = np.array(D['ZZ0']) + D['base']; n = int(round(gx[-1] - gx[0])); Zf = cv2.resize(Z.astype('f4'), (n + 1, n + 1), interpolation=cv2.INTER_CUBIC)
for nivel in range(int(math.floor(Z.min())) + 1, int(math.ceil(Z.max()))):
    for cc in cv2.findContours((Zf >= nivel).astype('u1'), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)[0]:
        if len(cc) < 12: continue
        pts = [(gx[0] + p[0][0], gx[0] + p[0][1]) for p in cc]
        if all(abs(p[0]) < 160 and abs(p[1]) < 120 for p in pts[::5]): msp.add_lwpolyline([g(p) for p in pts], close=True, dxfattribs={'layer': 'CURVAS-DE-NIVEL', 'elevation': float(nivel)})
dim = msp.add_aligned_dim(p1=g(can(-L, PF / 2)), p2=g(can(L, PF / 2)), distance=3.0, dxfattribs={'layer': 'COTAS'}); dim.render()
dim = msp.add_aligned_dim(p1=g(can(L, -PF / 2)), p2=g(can(L, PF / 2)), distance=3.0, dxfattribs={'layer': 'COTAS'}); dim.render()
t = np.array(D['terreno']); o = (t[:, 0].min() + X, t[:, 1].min() + Y - 6)
for k, s in enumerate(('POLILIVING. TERRENO 2, RUA QUINTA DOS PEREIRAS, POMBAL. ESTUDO PRELIMINAR DE IMPLANTACAO, DEZEMBRO DE 2026.',
                       'SISTEMA PT-TM06/ETRS89 (EPSG:3763), METROS. LIMITES, RELEVO, EDIFICIOS E LINHAS ELETRICAS DO MAPA PUBLICO DO MUNICIPIO; A CONFIRMAR POR LEVANTAMENTO.',
                       'DOIS BLOCOS DE 19,62 X 17,60 M, 4 PISOS, 32 CASAS (18 T1 E 14 T2). 47 LUGARES: 30 NO TERRENO E 17 A FACE DA RUA.')):
    msp.add_text(s, height=0.9, dxfattribs={'layer': 'NOTAS'}).set_placement((o[0], o[1] - 1.6 * k), align=TextEntityAlignment.LEFT)
doc.saveas(sys.argv[1]); print(sys.argv[1], len(msp))
