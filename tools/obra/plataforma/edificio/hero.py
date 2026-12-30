#!/usr/bin/env python3
"""Imagens fixas do edifício para a plataforma: duas vistas (frente-direita e trás-esquerda), fundo transparente, luz de tarde,
e um JSON com a projeção de cada fração (polígonos das faces visíveis e a âncora da marca) em frações da imagem recortada.
  hero.py --vista frente|tras --saida pasta [--res 2000x1250] [--amostras 48] [--fios 2]
"""
import argparse, json, math, os, sys, time
sys.path.insert(0, os.environ['POLI_BASE'])
import numpy as np

a = argparse.ArgumentParser()
a.add_argument('--vista', default='frente'); a.add_argument('--saida', required=True)
a.add_argument('--res', default='2000x1250'); a.add_argument('--amostras', type=int, default=48); a.add_argument('--fios', type=int, default=2)
a.add_argument('--el', type=float, default=30.0, help='elevação da câmara, graus')
a.add_argument('--az', type=float, default=135.0, help='azimute da vista de frente, graus; a de trás usa az - 180')
a.add_argument('--lente', type=float, default=0.0, help='distância focal em mm; 0 = ortográfica')
a.add_argument('--dist', type=float, default=140.0); a.add_argument('--escala', type=float, default=46.0, help='ortho_scale')
a = a.parse_args()
W, H = map(int, a.res.split('x'))
import base as B, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c

t0 = time.time()
s = B.preparar('final', threads=a.fios)
s.render.resolution_x, s.render.resolution_y = W, H
c = s.cycles
c.samples, c.adaptive_threshold, c.adaptive_min_samples = a.amostras, 0.05, 8
c.use_denoising = True
ed = B.carregar_edificio(interior=False)
B.luz('tarde', azimute=36 if a.vista == 'frente' else 216, elevacao=52)
# chão: só apanha a sombra
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.37))
ch = bpy.context.active_object; ch.name = 'sombra'; ch.is_shadow_catcher = True
# câmara ortográfica, como a da plataforma: azimute 135 (frente) ou -45 (trás), elevação 30
g = B.geometria(); D, N = g['dados'], g['niveis']
AZ = math.radians(a.az if a.vista == 'frente' else a.az - 180); EL = math.radians(a.el); DIST = a.dist
TGT = (0, (N['terreno'] + N['topo']) / 2, 0)
pos = (TGT[0] + DIST * math.cos(EL) * math.sin(AZ), TGT[1] + DIST * math.sin(EL), TGT[2] - DIST * math.cos(EL) * math.cos(AZ))
o = B.camara(B.P(*pos), B.P(*TGT), a.lente or 35)
if a.lente: o.data.type = 'PERSP'; o.data.lens = a.lente
else: o.data.type = 'ORTHO'; o.data.ortho_scale = a.escala
o.data.sensor_fit = 'HORIZONTAL'; o.data.dof.use_dof = False  # o shift_y que B.camara põe nas câmaras baixas fica: verticais direitas
s.camera = o
s.render.film_transparent = True
s.view_settings.view_transform = s.view_settings.view_transform  # fica o do perfil
im = s.render.image_settings; im.file_format, im.color_mode, im.color_depth = 'PNG', 'RGBA', '8'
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
