#!/usr/bin/env python3
"""Edifício da plataforma com envolvente: rua, relva, árvores, serra e céu, como uma fotografia.
Uso (a partir de POLI_BASE, com o python do Blender):
  hero2.py --vista frente|tras --saida pasta [--res 2400x1350] [--amostras 64] [--fios 2] [--hora tarde]
Grava <vista>.png (opaco) e <vista>.json com as frações projetadas (coordenadas 0..1), como o hero.py."""
import argparse, json, math, os, sys, time
sys.path.insert(0, os.environ['POLI_BASE'])
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
import base as B
a = argparse.ArgumentParser()
a.add_argument('--vista', choices=['frente', 'tras'], required=True); a.add_argument('--saida', required=True)
a.add_argument('--res', default='2400x1350'); a.add_argument('--amostras', type=int, default=64); a.add_argument('--fios', type=int, default=2)
a.add_argument('--el', type=float, default=16.0); a.add_argument('--az', type=float, default=158.0)
a.add_argument('--lente', type=float, default=50.0); a.add_argument('--dist', type=float, default=78.0)
a.add_argument('--alvo', type=float, default=0.42, help='altura do alvo da câmara, fração da altura do edifício (0,5 = meio)')
a.add_argument('--hora', default='tarde'); a.add_argument('--sol', type=float, default=None, help='azimute do sol'); a.add_argument('--sol-el', type=float, default=None)
a.add_argument('--rapido', action='store_true', help='sem erva nem árvores perto: para ensaios')
a.add_argument('--bosque', action='store_true', help='mata nas encostas ao longe, como na capa')
a = a.parse_args()
t0 = time.time()
W, H = map(int, a.res.split('x'))
s = B.preparar('final', threads=a.fios)
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100
c = s.cycles
c.samples, c.adaptive_threshold, c.adaptive_min_samples = a.amostras, 0.05, 8
c.max_bounces, c.diffuse_bounces, c.transparent_max_bounces = 8, 4, 24
c.sample_clamp_indirect = 3.0
c.use_denoising = True
ed = B.carregar_edificio(interior=False)
B.luz(a.hora, azimute=a.sol if a.sol is not None else (36 if a.vista == 'frente' else 216), elevacao=a.sol_el if a.sol_el is not None else 52)
B.terreno(relva=not a.rapido, arvores=True, envolvente=True, rua=True)
g = B.geometria(); D, N = g['dados'], g['niveis']
AZ = math.radians(a.az if a.vista == 'frente' else a.az - 180); EL = math.radians(a.el); DIST = a.dist
TGT = (0, N['terreno'] + (N['topo'] - N['terreno']) * a.alvo, 0)
pos = (TGT[0] + DIST * math.cos(EL) * math.sin(AZ), TGT[1] + DIST * math.sin(EL), TGT[2] - DIST * math.cos(EL) * math.cos(AZ))
o = B.camara(B.P(*pos), B.P(*TGT), a.lente)
o.data.type = 'PERSP'; o.data.lens = a.lente; o.data.sensor_fit = 'HORIZONTAL'; o.data.dof.use_dof = False
if a.bosque:
    import numpy as np, capa
    class _Cam:
        """O que capa.bosque precisa: tangentes como a Camara da capa e a largura do quadro a um metro."""
        def __init__(c, p, az, lente):
            c.p, c.r = np.array(p, float), math.radians(az - 180)
            c.larg = 2 * 18.0 / lente; c.x0 = -c.larg / 2
        def tangentes(c, q):
            v = np.asarray(q, float) - c.p
            co, k = math.cos(c.r), math.sin(c.r)
            frente = v[..., 0] * k - v[..., 2] * co
            lado = v[..., 0] * co + v[..., 2] * k
            return np.stack([lado / frente, v[..., 1] / frente, frente], -1)
    capa.bosque(B, bpy, _Cam(pos, math.degrees(AZ), a.lente))
s.camera = o
s.render.film_transparent = False
im = s.render.image_settings; im.file_format, im.color_mode, im.color_depth = 'PNG', 'RGB', '8'
os.makedirs(a.saida, exist_ok=True)
p = os.path.join(a.saida, a.vista + '.png'); s.render.filepath = p
print('cena %.1f s' % (time.time() - t0), flush=True)
bpy.ops.render.render(write_still=True)
print('traçado %.1f s' % (time.time() - t0), flush=True)
# projeção das frações
bpy.context.view_layer.update()
def proj(x, y, z):
    u, v, d = w2c(s, o, Vector(B.P(x, y, z))); return [u, 1 - v]
pav = lambda n: n * N['pp']
L = D['interior']; ZF = L['z']; XG = D['pegada']['x']
out = {'vista': a.vista, 'res': [W, H], 'fracoes': {}}
for f in range(4):
    y0, y1 = pav(f), pav(f) + N['sobLaje']
    for q in range(4):
        tipo, lado = ('T2' if q % 2 == 0 else 'T1'), ('tras' if q < 2 else 'frente')
        if lado != a.vista: continue
        fr = next(k for k in D['fracoes'] if k['id'] == f'{tipo}-{lado}')
        xs = [p_[0] for p_ in fr['contorno']]; x0, x1 = min(xs), max(xs)
        z = ZF if lado == 'frente' else -ZF
        polys = [[proj(x0, y0, z), proj(x1, y0, z), proj(x1, y1, z), proj(x0, y1, z)]]
        # empena visível: +x na vista da frente (T2), -x na vista de trás (T1)
        if (a.vista == 'frente' and tipo == 'T2') or (a.vista == 'tras' and tipo == 'T1'):
            xg = XG if a.vista == 'frente' else -XG
            za, zb = (0, ZF) if lado == 'frente' else (-ZF, 0)
            polys.append([proj(xg, y0, za), proj(xg, y0, zb), proj(xg, y1, zb), proj(xg, y1, za)])
        out['fracoes'][f'{f}.{q + 1}'] = {'poly': polys, 'ancora': proj((x0 + x1) / 2, y1 - 0.2, z)}
json.dump(out, open(os.path.join(a.saida, a.vista + '.json'), 'w'), indent=1)
print('fim %.1f s' % (time.time() - t0), flush=True)
