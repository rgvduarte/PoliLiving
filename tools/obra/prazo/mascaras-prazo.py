#!/usr/bin/env python3
"""Onde estão, em cada imagem, a grua, a peça que ela leva e a sombra da peça: contornos para montar-prazo.py os tirar do filme do prazo.

    <python com bpy> mascaras-prazo.py <pasta com montagem.py e base.py> <saída.json>

Não traça nada: monta a cena, põe-na em cada instante e projeta as caixas dos objetos na câmara. Demora poucos minutos num só processador.
Só é preciso repetir quando mudarem o calendário, a grua ou a câmara em montagem.py. Coordenadas em frações da imagem, de cima para baixo.
Saída: {"assinatura": sha1 de montagem.py, "duracoes": {id: segundos}, "predio": contorno da obra, "grelha": [largura, altura],
"pousos": {id: [[imagem em que uma peça chega ao sítio, contornos dela]]}, "capitulos": {id: [{"o": contornos da grua e da peça, "s": sombra da peça} por imagem]}}. Cada contorno é [x0, y0, x1, y1, ...]; a sombra é uma
grelha de bits (zlib, base64) e calcula-se com raios: da câmara ao que se vê, e daí ao sol, a ver se a peça está no caminho.
"""
import base64, hashlib, json, os, sys, time, zlib
import numpy as np
from PIL import Image, ImageDraw

codigo, saida = os.path.abspath(sys.argv[1]), sys.argv[2]
SEM_SOMBRA = os.environ.get('SEM_SOMBRA')          # ensaio rápido, sem os raios
sys.dont_write_bytecode = True
sys.path.insert(0, codigo)
import montagem as M

CAPS = ('nucleo', 'paredes', 'lajes', 'fachada', 'varandas')
GRELHA = (384, 216)
ATE = {'varandas': 3.8}          # daqui para a frente o filme usa as imagens tal como estão (PEGA, em montar-prazo.py)


def involucro(p):
    """Contorno convexo de uma nuvem de pontos."""
    p = sorted(set(map(tuple, np.round(p, 5))))
    if len(p) < 3:
        return p
    def meia(q):
        r = []
        for c in q:
            while len(r) > 1 and (r[-1][0] - r[-2][0]) * (c[1] - r[-2][1]) - (r[-1][1] - r[-2][1]) * (c[0] - r[-2][0]) <= 0:
                r.pop()
            r.append(c)
        return r
    return meia(p)[:-1] + meia(p[::-1])[:-1]


M._blender()
M.prepara('prova', 1)


class Obra(M.Obra):
    levadas = []

    def ica(s, cap, chaves, larga, objs, *a, chega=None, **k):
        r = super().ica(cap, chaves, larga, objs, *a, chega=chega, **k)
        i = s.icadas[-1]
        s.levadas.append((cap, max(0.04, i.ta - 0.9) if chega is None else chega, i.tf, objs if isinstance(objs, (list, tuple)) else [objs]))
        return r


def sombra(q, pecas):
    """Que pixéis da grelha estão na sombra das peças."""
    lx, ly = GRELHA
    X, Y = np.meshgrid((np.arange(lx) + 0.5) / lx, (np.arange(ly) + 0.5) / ly)
    d = np.stack([(X - 0.5) * 2 * q.tan, ((0.5 - Y) / q.asp + q.desl) * 2 * q.tan, np.ones_like(X)], -1) @ q.R
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    dep, cena = M.bpy.context.evaluated_depsgraph_get(), M.bpy.context.scene
    o, r = M.Vector(M.B.P(*q.p)), np.zeros((ly, lx), bool)
    # só vale a pena olhar para onde a sombra pode cair: cada caixa estendida ao longo do sol até ao chão
    im = Image.new('L', (lx, ly)); des = ImageDraw.Draw(im)
    for p in pecas:
        c = np.array([p.matrix_world @ M.Vector(v) for v in p.bound_box])
        pts = np.stack([c[:, 0], c[:, 2], -c[:, 1]], -1)
        xy, _ = q(np.concatenate([pts, pts - sol * ((pts[:, 1:2] + 1.3) / sol[1])]))
        h = [(x * lx, y * ly) for x, y in involucro(xy)]
        des.polygon(h, fill=255); des.line(h + h[:1], fill=255, width=4)
    toca, onde = [], []
    for j, i in zip(*np.nonzero(np.asarray(im))):
        v = d[j, i]
        v = M.Vector((v[0], -v[2], v[1]))
        ha, p, n, *_ = cena.ray_cast(dep, o, v)
        if ha:
            toca.append((j, i)); onde.append(tuple(p + n * 0.03 if n.dot(v) < 0 else p - n * 0.03))
    if not toca:
        return None
    toca, onde = np.array(toca), np.array(onde)
    s = np.array([sol[0], -sol[2], sol[1]])
    na = np.zeros(len(onde), bool)
    for p in pecas:
        m = np.array(p.matrix_world.inverted())
        l, u = np.array(p.bound_box).min(0) - 0.05, np.array(p.bound_box).max(0) + 0.05
        O, D = onde @ m[:3, :3].T + m[:3, 3], m[:3, :3] @ s
        D = np.where(np.abs(D) < 1e-9, 1e-9, D)
        t0_, t1_ = (l - O) / D, (u - O) / D
        na |= (np.minimum(t0_, t1_).max(1) < np.maximum(t0_, t1_).min(1)) & (np.maximum(t0_, t1_).min(1) > 0.02)
    r[toca[na, 0], toca[na, 1]] = True
    return r if r.any() else None


def plano(q, pts):
    xy, d = q(np.asarray(pts, float))
    return [round(float(v), 4) for v in np.ravel(involucro(xy))] if d.min() > 0.5 else None


t0 = time.time()
sol = M.B.luz('tarde').rotation_euler.to_matrix() @ M.Vector((0, 0, 1))
sol = np.array([sol.x, sol.z, -sol.y])                    # para onde está o sol, em eixos do projeto
obra = Obra()
print('cena montada em %.0f s, %d peças levadas pela grua' % (time.time() - t0, len(obra.levadas)), flush=True)
grua = [o for o, _ in obra.continuo]
for o in M.bpy.data.objects:                              # o que não se traça também não pode parar os raios
    o.hide_viewport = o.hide_render or o.hide_viewport
malhas = lambda os_: [p for o in os_ for p in [o] + obra.filhos.get(o, []) if p.type == 'MESH' and not p.get('sem_caixa')]


def contornos(q, pecas):
    fs = []
    for p in pecas:
        c = np.array([p.matrix_world @ M.Vector(v) for v in p.bound_box])
        fs.append(plano(q, np.stack([c[:, 0], c[:, 2], -c[:, 1]], -1)))
    return [f for f in fs if f]


r, pousos = {}, {}
for cap in CAPS:
    n = M.n_imagens(cap)
    if cap in ATE:
        n = int(ATE[cap] * M.IPS) + 1
    dt = M.CAPITULOS[cap]['dur'] / (M.n_imagens(cap) - 1)
    r[cap], pousos[cap] = [], []
    for i in range(n):
        t = i * dt
        obra.aplica(cap, t)
        q = M.Projecao(M.camara_em(cap, t))
        fig = {'o': [], 's': None}
        levam = [o for c, a, b, os_ in obra.levadas if c == cap and a <= t < b for o in os_]
        fig['o'] = contornos(q, malhas([o for o in grua if obra.atual[o]['ver']] + levam))
        if levam and not SEM_SOMBRA:
            m = sombra(q, malhas(levam))
            if m is not None:
                fig['s'] = base64.b64encode(zlib.compress(np.packbits(m).tobytes(), 9)).decode()
        r[cap].append(fig)
    # peças que chegam ao sítio: a imagem em que chegam (as que assentam sozinhas, a meio da descida, que é curta) e o contorno delas já no sítio
    obra.aplica(cap, t)
    das_grua = {o for c, _, _, os_ in obra.levadas for o in os_}
    chega = [(b, os_) for c, _, b, os_ in obra.levadas if c == cap]
    chega += [(t0_ + min(d_, 0.24) / 2, [o for o in os_ if o not in das_grua]) for k, t0_, d_, os_, _, nasce in obra.ev if nasce and M.ORDEM[k] == cap]
    for b, os_ in chega:
        i = max(0, int(np.ceil(b / dt - 1e-6)))
        os_ = [o for o in os_ if obra.atual.get(o, {}).get('ver')]
        if i < n and os_:
            pousos[cap].append([i, contornos(q, malhas(os_))])
    pousos[cap].sort(key=lambda p: p[0])
    print('%s: %d imagens, %.0f s' % (cap, n, time.time() - t0), flush=True)
ass = hashlib.sha1(open(os.path.join(codigo, 'montagem.py'), 'rb').read()).hexdigest()
q = M.Projecao(M.OBRA)
predio = plano(q, [(x, y, z) for x in (-10.1, 10.0) for y in (-0.45, 14.3) for z in (-9.0, 9.0)])
lev = [[c, round(float(a), 3), round(float(b), 3)] for c, a, b, _ in obra.levadas]
json.dump({'assinatura': ass, 'duracoes': {c: M.CAPITULOS[c]['dur'] for c in ('terreno',) + CAPS}, 'levadas': lev, 'predio': predio, 'grelha': GRELHA, 'pousos': pousos, 'capitulos': r}, open(saida, 'w'), separators=(',', ':'))
