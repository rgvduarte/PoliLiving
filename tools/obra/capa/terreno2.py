#!/usr/bin/env python3
"""Estudo do terreno 2: do mapa ao edifício. Começa na fotografia aérea oficial, vista de cima, e desce até à rua.

  python terreno2.py imagem --quando 0..1 --res 960x540 --amostras 32 --saida x.png
  python terreno2.py filme  --imagens a-b --res 1920x1080 --amostras 32 --saida <pasta>

Do mapa oficial (cena.json, feito por terreno2/prepara.py): relevo, ruas, casas vizinhas, limites. Alturas das casas vizinhas, árvores e luzes: ilustrativas.
"""
import argparse, json, math, os, random, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import capa as K
import bairro as BR

DADOS = os.path.join(AQUI, '../../../terreno2')
IPS, DUR = 24, 12.0                                       # 12 s: os blocos veem-se de dia e depois de noite (pedido do cliente de 26 dez 2026)
N = round(IPS * DUR)
SOL = 1.6                                                # força do sol de dia (a exposição é a do crepúsculo)
FIO = 0.14                                               # meia largura do fio que marca o limite, em m
# instante, alvo (E, N, altura), distância, azimute da câmara visto do alvo (graus, 180 = a sul), elevação, lente
CHAVES = [(0.0, (4.0, -2.0, 0.0), 430.0, 180.0, 89.5, 36.0),
          (0.34, (2.0, -6.0, 0.0), 300.0, 190.0, 76.0, 36.0),
          (1.0, (-6.0, -4.0, 9.5), 122.0, 250.0, 14.5, 31.0)]


RUMO = CHAVES[-1][3] - 180.0                             # para onde olha no fim, a contar do norte


def camara(u):
    t = np.array([c[0] for c in CHAVES])
    v = np.array([(*c[1], math.log(c[2]), c[3], c[4], c[5]) for c in CHAVES], float)
    d = np.diff(v, axis=0) / np.diff(t)[:, None]
    m = np.zeros_like(v)
    for i in range(1, len(t) - 1):
        m[i] = np.where(d[i - 1] * d[i] > 0, 2 * d[i - 1] * d[i] / np.where(d[i - 1] + d[i] == 0, 1, d[i - 1] + d[i]), 0)
    i = max(0, min(np.searchsorted(t, u, 'right') - 1, len(t) - 2))
    h = t[i + 1] - t[i]
    s = (u - t[i]) / h
    q = (2 * s ** 3 - 3 * s ** 2 + 1) * v[i] + (s ** 3 - 2 * s ** 2 + s) * h * m[i] + (-2 * s ** 3 + 3 * s ** 2) * v[i + 1] + (s ** 3 - s ** 2) * h * m[i + 1]
    a, r, az, el, l = q[:3], math.exp(q[3]), math.radians(q[4]), math.radians(q[5]), q[6]
    return a + r * np.array((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el))), a, float(l)


def ritmo(i):
    u = i / (N - 1)
    a, b, p = 0.16, 0.40, 0.06                           # p: parado no mapa antes de descer
    u = max(0.0, (u - p) / (1 - p))
    area = 1 - a / 2 - b / 2
    return min((u * u / (2 * a) if u < a else (u - a / 2 if u < 1 - b else area - (1 - u) ** 2 / (2 * b))) / area, 1.0)


def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def foto(B, bpy, nome, verde=0.0):
    """A fotografia aérea por cima do relevo: a de perto a 12,5 cm, a de longe a 1 m, com passagem suave."""
    m, n, s = B._novo(nome)
    co = n.no('ShaderNodeNewGeometry').outputs['Position']
    def f(fich, lado):
        mp = n.no('ShaderNodeMapping', {'Vector': co, 'Location': (0.5, 0.5, 0), 'Scale': (1 / lado, 1 / lado, 0)})
        im = bpy.data.images.load(os.path.join(DADOS, 'tex', fich), check_existing=True)
        t = n.no('ShaderNodeTexImage', {'Vector': mp.outputs[0]}, extension='EXTEND', interpolation='Cubic')
        t.image = im
        return t.outputs[0]
    x = n.no('ShaderNodeSeparateXYZ', {0: co}).outputs
    d = n.conta('MAXIMUM', n.conta('ABSOLUTE', x[0]), n.conta('ABSOLUTE', x[1]))
    cor = n.mistura(n.faixa(d, 215, 248, 0, 1), f('perto.jpg', 500.0), f('longe.jpg', 3000.0))
    # a fotografia é de fim de verão; em vez do castanho avermelhado, o verde seco do resto do ano
    cor = n.no('ShaderNodeMix', {0: 1.0, 6: cor, 7: ((1.02, 1.34, 0.92, 1) if nome == 't2-foto' else (1.25, 1.22, 1.15, 1))}, data_type='RGBA', blend_type='MULTIPLY').outputs[2]
    if nome == 't2-foto':                                # ao perto, o grão que a fotografia já não tem
        cor = n.vezes(cor, n.conta('MULTIPLY', n.faixa(n.ruido(co, 5.0, 4.0, 0.7), 0.3, 0.7, 0.78, 1.22), n.faixa(n.ruido(co, 0.7, 3.0), 0.3, 0.7, 0.9, 1.1)))
                                                         # a zona verde cedida, com relva por cima do restolho
        mp = n.no('ShaderNodeMapping', {'Vector': co, 'Location': (0.5, 0.5, 0), 'Scale': (1 / 500.0, 1 / 500.0, 0)})
        k = n.no('ShaderNodeTexImage', {'Vector': mp.outputs[0]}, extension='EXTEND')
        k.image = bpy.data.images.load(os.path.join(DADOS, 'tex', 'verde.png'), check_existing=True)
        k.image.colorspace_settings.name = 'Non-Color'
        lum = n.no('ShaderNodeRGBToBW', {0: cor}).outputs[0]
        cor = n.mistura(n.conta('MULTIPLY', k.outputs[0], 0.8), cor, n.vezes((0.34, 0.62, 0.17), n.conta('MULTIPLY', lum, n.faixa(n.ruido(co, 0.35), 0.3, 0.7, 0.8, 1.2))))
    b = B._principal(n, s, Base_Color=cor, Roughness=0.9, Specular_IOR_Level=0.15)
    if nome == 't2-foto':
        bruma(B, n, s, b.outputs[0])
    return m


def bruma(B, n, s, o):
    """Ar entre a câmara e o que está longe, na cor da bruma da serra."""
    d = n.no('ShaderNodeVectorMath', {0: n.no('ShaderNodeNewGeometry').outputs['Position']}, operation='LENGTH').outputs['Value']
    parte = n.conta('SUBTRACT', 1.0, n.conta('EXPONENT', n.conta('MULTIPLY', n.conta('POWER', n.conta('MULTIPLY', d, 1 / 1500.0), 1.6), -1.0)))
    e = n.no('ShaderNodeEmission', {0: (0.30, 0.42, 0.62), 1: 0.035})
    n.t.links.new(n.no('ShaderNodeMixShader', {0: parte, 1: o, 2: e.outputs[0]}).outputs[0], s.inputs[0])


def tris(B, nome, lista, y, mat, bpy, col='terreno'):
    me = bpy.data.meshes.new(nome)
    v = [(p[0], p[1], y) for t in lista for p in t]
    me.from_pydata(v, [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(lista))])
    me.materials.append(None)
    me.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    bm.to_mesh(me); bm.free()
    return B._obj(nome, me, (0, 0, 0), [mat], col)


def casas(B, bpy, D, T):
    """As casas à volta: a planta é a do mapa; paredes caiadas, telhado com a fotografia, algumas janelas com luz."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon
    r = random.Random(9)
    pv, pf, tv, tf, jv, jf, ev, ef = [], [], [], [], [], [], [], []
    for k in D['casas']:
        p = [np.array(q) for q in k['p']]
        area = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2
        if area < 0:
            p = p[::-1]
        z0, h = k['z'] + T - 0.4, k['h'] + 0.4
        n = len(p)
        alto = min(1.9, 0.16 * math.sqrt(abs(area))) if k['t'] not in ('Telheiro',) and abs(area) < 420 else 0.0
        i0 = len(pv)
        pv += [(*q, z0) for q in p] + [(*q, z0 + h) for q in p]
        pf += [(i0 + i, i0 + (i + 1) % n, i0 + n + (i + 1) % n, i0 + n + i) for i in range(n)]
        # telhado: a planta triangulada com o meio mais alto
        lados = [(p[i], p[(i + 1) % n]) for i in range(n)]
        def dist(q):
            m = 1e9
            for a, b in lados:
                u = np.clip(np.dot(q - a, b - a) / max(np.dot(b - a, b - a), 1e-9), 0, 1)
                m = min(m, np.linalg.norm(q - a - u * (b - a)))
            return m
        def dentro(q):
            c = False
            for a, b in lados:
                if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]:
                    c = not c
            return c
        q0, q1 = np.min(p, 0), np.max(p, 0)
        pts = [Vector(q) for q in p]
        if alto:
            passo = max(0.8, math.sqrt(abs(area)) / 14)
            for x in np.arange(q0[0], q1[0], passo):
                for y in np.arange(q0[1], q1[1], passo):
                    q = np.array((x, y))
                    if dentro(q) and dist(q) > passo * 0.4:
                        pts.append(Vector(q))
        o = delaunay_2d_cdt(pts, [(i, (i + 1) % n) for i in range(n)], [list(range(n))], 1, 1e-4)
        i0 = len(tv)
        tv += [(v.x, v.y, z0 + h + 0.02 + (min(0.42 * dist(np.array(v)), alto) if alto else 0)) for v in o[0]]
        tf += [tuple(i0 + i for i in f) for f in o[2]]
        # janelas
        for a, b in lados:
            c = np.linalg.norm(b - a)
            if c < 3.2 or k['t'] in ('Telheiro', 'Barraca c/rep.', 'Edifício em ruínas'):
                continue
            d = (b - a) / c
            fora = np.array((d[1], -d[0])) * 0.03
            m = int(c // 3.4) or 1
            for i in range(m):
                for y in ([1.3] if h < 5 else ([1.3, 4.1] if h < 8 else [1.3, 4.1, 6.4])):
                    e = a + d * (c * (i + 0.5) / m) + fora
                    acesa = r.random() < 0.26
                    V, F = (ev, ef) if acesa else (jv, jf)
                    i0 = len(V)
                    V += [(*(e - d * 0.55), z0 + 0.4 + y - 0.55), (*(e + d * 0.55), z0 + 0.4 + y - 0.55), (*(e + d * 0.55), z0 + 0.4 + y + 0.6), (*(e - d * 0.55), z0 + 0.4 + y + 0.6)]
                    F.append((i0, i0 + 1, i0 + 2, i0 + 3))
    def faz(nome, v, f, mat):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(v, [], f)
        me.materials.append(None)
        me.update()
        return B._obj(nome, me, (0, 0, 0), [mat], 'terreno')
    faz('casas-paredes', pv, pf, B._simples('t2-cal', (0.40, 0.385, 0.355), 0.9))
    faz('casas-telhados', tv, tf, foto(B, bpy, 't2-telhado'))
    faz('casas-janelas', jv, jf, B._simples('t2-vidro', (0.02, 0.024, 0.03), 0.12))
    m, n, s = B._novo('t2-janela-luz')
    rnd = n.no('ShaderNodeNewGeometry').outputs['Random Per Island']
    e = n.no('ShaderNodeEmission', {0: n.no('ShaderNodeVectorMath', {0: (1.0, 0.56, 0.22), 'Scale': n.faixa(rnd, 0, 1, 0.35, 1.3)}, operation='SCALE').outputs[0], 1: 1.0})
    e.name = 'noite'
    n.t.links.new(e.outputs[0], s.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    faz('casas-luz', ev, ef, m)


def vila(B, bpy, D, T):
    """Os edifícios da vila ao fundo: plantas do mapa, alturas ilustrativas, janelas com luz."""
    r = random.Random(21)
    v, f, tv, tf, ev, ef = [], [], [], [], [], []
    for k in D['longe']:
        p = [np.array(q) for q in k['p']]
        n = len(p)
        if sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n)) < 0:
            p = p[::-1]
        z0, z1 = k['z'] + T - 1.0, k['z'] + T + k['h']
        i0 = len(v)
        v += [(*q, z0) for q in p] + [(*q, z1) for q in p]
        f += [(i0 + i, i0 + (i + 1) % n, i0 + n + (i + 1) % n, i0 + n + i) for i in range(n)]
        i0 = len(tv)
        tv += [(*q, z1 + 0.02) for q in p]
        tf.append(tuple(range(i0, i0 + n)))
        for a, b in zip(p, p[1:] + p[:1]):
            c = np.linalg.norm(b - a)
            if c < 4:
                continue
            d = (b - a) / c
            fora = np.array((d[1], -d[0])) * 0.06
            for i in range(int(c // 3.6)):
                for y in np.arange(1.6, k['h'] - 0.8, 3.0):
                    if r.random() < 0.17:
                        e, y0 = a + d * (3.6 * (i + 0.5)) + fora, k['z'] + T + y
                        i0 = len(ev)
                        ev += [(*(e - d * 0.6), y0 - 0.6), (*(e + d * 0.6), y0 - 0.6), (*(e + d * 0.6), y0 + 0.7), (*(e - d * 0.6), y0 + 0.7)]
                        ef.append((i0, i0 + 1, i0 + 2, i0 + 3))
    def cal(nome):
        m, n, s = B._novo(nome)
        q = B._principal(n, s, Base_Color=(0.36, 0.345, 0.32), Roughness=0.9)
        bruma(B, n, s, q.outputs[0])
        return m
    for nome, a, b, m in (('vila-paredes', v, f, cal('t2-vila')), ('vila-telhados', tv, tf, bpy.data.materials['t2-foto']), ('vila-luz', ev, ef, bpy.data.materials['t2-janela-luz'])):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(a, [], b)
        me.materials.append(None)
        me.update()
        B._obj(nome, me, (0, 0, 0), [m], 'terreno')
    # candeeiros da vila: pontos quentes ao pé dos edifícios
    M = B.Malha()
    for k in D['longe'][::2]:
        x, y = k['p'][0]
        M.caixa(x - 0.35, x + 0.35, k['z'] + T + 6.0, k['z'] + T + 6.5, -y - 0.35, -y + 0.35, 0.0)
    m, n, s = B._novo('t2-vila-candeeiro')
    e = n.no('ShaderNodeEmission', {0: (1.0, 0.58, 0.26), 1: 9.0})
    e.name = 'noite'
    n.t.links.new(e.outputs[0], s.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    B._obj('vila-candeeiros', M.fazer('vila-candeeiros'), (0, 0, 0), [m], 'terreno')


def surge(m):
    """Permite que o material apareça aos poucos: 0 não se vê, 1 vê-se todo."""
    t = m.node_tree
    if 'surge' in t.nodes:
        return
    s = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL')
    o = s.inputs[0].links[0].from_socket
    x = t.nodes.new('ShaderNodeMixShader')
    x.name = 'surge'
    x.inputs[0].default_value = 1.0
    t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0], x.inputs[1])
    t.links.new(o, x.inputs[2])
    t.links.new(x.outputs[0], s.inputs[0])


def carros(B, bpy, D, T):
    """Carros simples em parte dos lugares."""
    r = random.Random(5)
    vid = B._simples('t2-carro-vidro', (0.015, 0.017, 0.02), 0.08)
    for i, q in enumerate(D['tras'] + D['frente']):
        if r.random() > 0.55:
            continue
        q = np.array(q)
        c, d = q.mean(0), q[2] - q[1]
        a = math.atan2(d[1], d[0]) + (math.pi if r.random() < 0.5 else 0)
        cor = r.choice([(0.55, 0.55, 0.55), (0.42, 0.43, 0.45), (0.05, 0.055, 0.06), (0.12, 0.13, 0.15), (0.60, 0.60, 0.58), (0.05, 0.08, 0.16), (0.22, 0.03, 0.025)])
        k = 'carro-%d' % (hash(cor) % 997)
        me = bpy.data.meshes.get('carro')
        if me is None:
            M = B.Malha()
            M.caixa(-2.05, 2.05, 0.28, 0.86, -0.86, 0.86, 0.12, 0)
            v = [(-1.75, 0.84, -0.78), (1.05, 0.84, -0.78), (1.05, 0.84, 0.78), (-1.75, 0.84, 0.78), (-1.25, 1.42, -0.62), (0.35, 1.42, -0.62), (0.35, 1.42, 0.62), (-1.25, 1.42, 0.62)]
            M._junta(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 1)
            M._junta([(-1.27, 1.43, -0.64), (0.37, 1.43, -0.64), (0.37, 1.43, 0.64), (-1.27, 1.43, 0.64)], [(0, 1, 2, 3)], 0)
            for x in (-1.25, 1.25):
                for z in (-0.80, 0.80):
                    M.tubo((x, 0.31, z - 0.1), (x, 0.31, z + 0.1), 0.31, 14, 1, True)
            me = M.fazer('carro', 2, True)
            me.name = 'carro'
        tinta = bpy.data.materials.get(k) or B._simples(k, cor, 0.25, 0.3)
        B._obj('carro-%d' % i, me, (c[0], c[1], T + 0.01), [tinta, vid], 'terreno', rot=(0, 0, a))


def cena(res, amostras, fios, limiar=0.02):
    import base as B
    import bpy
    D = json.load(open(os.path.join(DADOS, 'cena.json')))
    s = B.preparar('final', threads=fios)
    s.render.resolution_x, s.render.resolution_y = res
    c = s.cycles
    c.samples, c.adaptive_threshold, c.adaptive_min_samples, c.seed = amostras, limiar, min(12, amostras), 5
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 6, 3, 3, 16
    c.sample_clamp_indirect = 2.5
    T = B.TERRENO
    ed = B.carregar_edificio()
    B.luz('crepusculo')
    for o in [o for o in bpy.data.objects if o.name.startswith('sol')]:
        bpy.data.objects.remove(o)
    cam = K.Camara(dict(K.VISTAS['larga']), (2880, 1620), K.MARGEM)
    K.interiores(B, ed, cam)
    K.luzes(B, bpy, ed, cam)
    K.varandas(B, bpy)
    B._obj('faixa', B._anel_ret((-9.81, 9.81, -9.45, 9.45), (-9.7, 9.7, -8.55, 8.55), T - 0.02).fazer('faixa'), (0, 0, 0), ['brita'], 'terreno')
    BR.luz_por_casa(B, bpy)
    bloco = bpy.data.collections.new('bloco')
    for o in list(bpy.data.objects):
        for q in list(o.users_collection):
            q.objects.unlink(o)
        bloco.objects.link(o)
    BR.cores(B, bpy)
    ang = math.radians(D['ang'] - 180.0)
    for k, (x, y) in enumerate(D['blocos'][::-1]):
        e = bpy.data.objects.new('bloco-%d' % k, None)
        e.instance_type, e.instance_collection = 'COLLECTION', bloco
        e.location, e.rotation_euler = (x, y, 0), (0, 0, ang)
        e['bloco'], e['cor'], e['quando'] = float(k + 1), 0.0, 0.0
        s.collection.objects.link(e)
    # relevo com a fotografia
    g, Z = np.array(D['gx']), np.array(D['ZZ'])
    n = len(g)
    XX, YY = np.meshgrid(g, g)
    me = bpy.data.meshes.new('relevo')
    i = np.arange((n - 1) * n).reshape(n - 1, n)[:, :-1].ravel()
    me.from_pydata(np.stack([XX.ravel(), YY.ravel(), Z.ravel() + T - 0.03], 1).tolist(), [], np.stack([i, i + 1, i + n + 1, i + n], 1).tolist())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(None)
    me.update()
    B._obj('relevo', me, (0, 0, 0), [foto(B, bpy, 't2-foto')], 'terreno')
    casas(B, bpy, D, T)
    vila(B, bpy, D, T)
    tris(B, 't2-relva', D['relva'], T - 0.005, 'relva', bpy)
    tris(B, 't2-via', D['via'], T + 0.00, K._humido(B, 't2-asfalto', (0.052, 0.052, 0.054), None, (0.24, 0.46), 0.9), bpy)
    tris(B, 't2-lugares', D['lugares'], T + 0.012, K._humido(B, 't2-lug', (0.10, 0.10, 0.098), (0.20, 0.10), (0.34, 0.62), 0.6), bpy)
    tris(B, 't2-passeio', D['passeio'], T + 0.03, K._humido(B, 't2-pas', (0.20, 0.195, 0.185), (0.40, 0.20), (0.34, 0.62), 0.7), bpy)
    risca = []
    for q in D['tras'] + D['frente']:
        q = np.array(q)
        for a, b in ((q[1], q[2]), (q[0], q[3])):
            d = (b - a) / np.linalg.norm(b - a)
            p = np.array((-d[1], d[0])) * 0.05
            w = [a - p, b - p, b + p, a + p]
            risca += [[w[0], w[1], w[2]], [w[0], w[2], w[3]]]
    tris(B, 't2-riscas', risca, T + 0.022, B._simples('t2-tinta', (0.62, 0.62, 0.60), 0.7), bpy)
    carros(B, bpy, D, T)
    for q in [q for q in bpy.data.objects if q.name.startswith(('t2-relva', 't2-via', 't2-lugares', 't2-passeio', 't2-riscas', 'carro-'))]:
        for w in q.material_slots:
            if w.material.name == 'relva' or w.material.name.startswith('relva'):
                w.material = bpy.data.materials.get('t2-relva-mat') or w.material.copy()
                w.material.name = 't2-relva-mat'
            surge(w.material)
    # limite do terreno: um fio de luz
    m, no, sm = B._novo('t2-limite')
    f = no.no('ShaderNodeEmission', {0: (1.0, 0.97, 0.92), 1: 1.6})
    f.name = 'fio'
    no.t.links.new(f.outputs[0], sm.inputs[0])
    m.cycles.emission_sampling = 'NONE'
    lim = []
    q = [np.array(p) for p in D['terreno']]
    alt = lambda x, y: float(np.interp(0, [0, 1], [0, 0]))
    for a, b in zip(q, q[1:] + q[:1]):
        d = (b - a) / np.linalg.norm(b - a)
        p = np.array((-d[1], d[0])) * FIO
        w = [a - p - d * FIO, b - p + d * FIO, b + p + d * FIO, a + p - d * FIO]
        lim += [[w[0], w[1], w[2]], [w[0], w[2], w[3]]]
    tris(B, 't2-limite', lim, T + 0.12, m, bpy)
    # a serra ao fundo, virada para onde a câmara acaba
    e = B._encostas()
    q = np.empty(len(e.vertices) * 3, 'f')
    e.vertices.foreach_get('co', q)
    q = q.reshape(-1, 3)
    q[:, :2] *= 5.0
    q[:, 2] = (q[:, 2] + 0.46) * 2.2 + T - 16.0
    e.vertices.foreach_set('co', q.ravel())
    B._obj('serra', e, (0, 0, 0), ['serra'], 'terreno', rot=(0, 0, -math.radians(RUMO)))
    b = B._mat['serra'].node_tree.nodes['bruma'].inputs
    b[0].default_value, b[1].default_value = (0.30, 0.42, 0.62, 1), 0.035
    # árvores nos sítios das que se veem na fotografia
    pl = B._plantas()
    r = random.Random(3)
    pts = {}
    for x, y, raio, z in D['arvores']:
        longe = '-longe' if math.hypot(x, y) > 120 else ''
        pts.setdefault(('arvore-a' if r.random() < 0.55 else 'arvore-b') + longe, []).append((x, y, z + T - 0.06, r.uniform(0, 6.28), min(max(raio, 1.0), 6.0) * 0.72 + 0.1))
    # as novas, na relva e na zona verde
    from mathutils.geometry import tessellate_polygon
    ub, wb, ce = np.array(D['ub']), np.array(D['wb']), np.array(D['centro'])
    for a, b, e in ((-26.5, -12.0, 1.7), (-10, -12.2, 1.5), (3.0, -13.0, 1.6), (13.5, -14.5, 1.8), (22.5, -13.5, 1.7), (24.5, -3.0, 1.6), (25.5, 7.5, 1.5)):
        p = ce + ub * a + wb * b
        pts.setdefault('arvore-b', []).append((p[0], p[1], T - 0.02, r.uniform(0, 6.28), e))
    for nome, l in pts.items():
        B._espalhar('veg-' + nome, *pl[nome], l)
        print(nome, len(l), flush=True)
    # candeeiros ao longo das ruas do mapa
    B._colecao('candeeiros')
    BR.candeeiro(B, bpy)
    col = bpy.data.collections['candeeiros']
    s.collection.children.unlink(col)
    gz = lambda x, y: float(Z[min(np.searchsorted(g, y), n - 1), min(np.searchsorted(g, x), n - 1)])
    postos = []
    for via in D['vias']:
        v = np.array(via)
        acum = 14.0
        for a, b in zip(v[:-1], v[1:]):
            l = np.linalg.norm(b - a)
            if l < 0.5:
                continue
            d = (b - a) / l
            while acum < l:
                p = a + d * acum + np.array((-d[1], d[0])) * 4.0
                if all(np.linalg.norm(p - q[0]) > 20 for q in postos) and np.linalg.norm(p) < 135:
                    postos.append((p, math.atan2(d[1], d[0])))
                acum += 28.0
            acum -= l
    for i, (p, a) in enumerate(postos):
        o = bpy.data.objects.new('candeeiro-%d' % i, None)
        o.instance_type, o.instance_collection = 'COLLECTION', col
        o.location, o.rotation_euler = (p[0], p[1], gz(*p) + T), (0, 0, a)
        s.collection.objects.link(o)
    print('candeeiros', len(postos), flush=True)
    ceu = dict(K.CEU)
    ceu['az'] = ceu['az'] - RUMO                          # o clarão fica ao fundo do quadro final
    K.ceu(B, bpy, ceu)
    w = s.world.node_tree
    bg = next(q for q in w.nodes if q.type == 'BACKGROUND')
    no = B._Nos(w)
    cor = bg.inputs[0].links[0].from_socket
    lp = no.no('ShaderNodeLightPath').outputs['Is Camera Ray']
    dia = no.no('ShaderNodeValue')
    dia.name = 'dia'
    # de dia o céu é claro e neutro; ao anoitecer passa ao clarão da capa (nó 'noite', animado em mover)
    noite_w = no.no('ShaderNodeValue')
    noite_w.name = 'noite'
    noite_w.outputs[0].default_value = 1.0
    # de dia: o mesmo céu, quase sem cor e um pouco mais claro, para a luz ficar na mesma ordem de grandeza
    cor_luz = no.no('ShaderNodeMix', {0: noite_w.outputs[0], 6: no.no('ShaderNodeHueSaturation', {'Color': cor, 'Saturation': 0.25, 'Value': 1.4}).outputs[0], 7: cor}, data_type='RGBA').outputs[2]
    cor_vista = no.no('ShaderNodeMix', {0: noite_w.outputs[0], 6: no.no('ShaderNodeHueSaturation', {'Color': cor, 'Saturation': 0.35, 'Value': 2.0}).outputs[0], 7: cor}, data_type='RGBA').outputs[2]
    g1 = no.no('ShaderNodeBackground', {0: no.no('ShaderNodeMix', {0: 1.0, 6: cor_luz, 7: (*tuple(float(q) * 1.5 for q in K.CEU_LUZ), 1.0)}, data_type='RGBA', blend_type='MULTIPLY').outputs[2], 1: dia.outputs[0]})
    g2 = no.no('ShaderNodeBackground', {0: no.no('ShaderNodeMix', {0: 1.0, 6: cor_vista, 7: (*tuple(float(q) for q in K.FUNDO), 1.0)}, data_type='RGBA', blend_type='MULTIPLY').outputs[2], 1: 1.0})
    w.links.new(no.no('ShaderNodeMixShader', {0: lp, 1: g1.outputs[0], 2: g2.outputs[0]}).outputs[0], next(q for q in w.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
    # sol de tarde, de sudoeste, que se apaga com a noite
    from mathutils import Vector
    l = bpy.data.lights.new('sol-dia', 'SUN')
    l.energy, l.color, l.angle = SOL, (1.0, 0.94, 0.86), math.radians(0.7)
    sol = bpy.data.objects.new('sol-dia', l)
    s.collection.objects.link(sol)
    az, el = math.radians(-45.0), math.radians(38.0)
    sol.rotation_euler = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler()
    o = B.camara((0, 0, 0), (0, 1, 0), 35, vertical=False)
    o.data.dof.use_dof = False
    o.data.clip_end = 6000
    return B, bpy, s, o


def mover(B, bpy, o, u, t):
    from mathutils import Vector
    p, a, l = camara(u)
    o.location = p
    o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    o.data.lens, o.data.shift_x, o.data.shift_y = l, 0, 0
    o.data.sensor_fit, o.data.sensor_width = 'HORIZONTAL', 36.0
    for m in bpy.data.materials:
        if m.use_nodes and 'agora' in m.node_tree.nodes:
            m.node_tree.nodes['agora'].outputs[0].default_value = t
    noite = suave((u - 0.50) / 0.38)                      # dia até meio do filme, noite fechada no fim
    n = bpy.data.materials['t2-limite'].node_tree.nodes['fio']
    # forte no mapa, discreto ao pé; de noite esbate-se para não parecer uma luz (pedido do cliente de 26 dez 2026)
    n.inputs[1].default_value = (5.0 + (0.7 - 5.0) * suave((u - 0.25) / 0.6)) * (1.0 - 0.8 * noite)
    bpy.context.scene.world.node_tree.nodes['dia'].outputs[0].default_value = 2.4 + (0.75 - 2.4) * noite
    bpy.context.scene.world.node_tree.nodes['noite'].outputs[0].default_value = noite
    sol = bpy.data.objects['sol-dia']
    sol.data.energy = SOL * (1 - noite) ** 1.5
    sol.hide_render = noite >= 0.999
    bpy.context.scene.view_settings.exposure = 0.85 + (1.6 - 0.85) * noite
    for m in bpy.data.materials:
        if m.use_nodes and 'noite' in m.node_tree.nodes:
            q = m.node_tree.nodes['noite']
            if 'base' not in m:
                m['base'] = float(q.inputs[1].default_value)
            q.inputs[1].default_value = m['base'] * noite
        if m.use_nodes and 'surge' in m.node_tree.nodes:
            m.node_tree.nodes['surge'].inputs[0].default_value = suave((t - 1.0) / 0.8)
    # os blocos nascem no mapa, um a seguir ao outro
    for k in range(2):
        e = bpy.data.objects['bloco-%d' % k]
        q = suave((t - 1.3 - 0.45 * k) / 1.3)
        e.scale = (1, 1, max(q, 0.001))
        e.hide_render = q <= 0
        e['quando'] = 2.6 + 0.8 * k


def main():
    p = argparse.ArgumentParser()
    p.add_argument('que', choices=['imagem', 'filme'])
    p.add_argument('--quando', type=float, default=1.0)
    p.add_argument('--imagens', default='0-%d' % (N - 1))
    p.add_argument('--passo', type=int, default=1)
    p.add_argument('--lista', help='índices de imagens separados por vírgula; substitui --imagens e --passo')
    p.add_argument('--res', default='1920x1080')
    p.add_argument('--amostras', type=int, default=32)
    p.add_argument('--fios', type=int, default=4)
    p.add_argument('--saida', required=True)
    a = p.parse_args()
    t0 = time.time()
    B, bpy, s, o = cena(tuple(map(int, a.res.split('x'))), a.amostras, a.fios)
    K.reveladora(bpy)
    s.render.use_persistent_data = True
    print('cena %.1f s' % (time.time() - t0), flush=True)
    if a.que == 'imagem':
        i = round(a.quando * (N - 1))
        fila = [(ritmo(i), DUR + 1 if a.quando >= 1 else i / IPS, a.saida)]
    else:
        os.makedirs(a.saida, exist_ok=True)
        if a.lista:
            indices = [int(x) for x in a.lista.split(',')]
        else:
            i0, i1 = map(int, a.imagens.split('-'))
            indices = range(i0, i1 + 1, a.passo)
        fila = [(ritmo(i), i / IPS, os.path.join(a.saida, 'b%04d.png' % i)) for i in indices]
    for u, t, f in fila:
        if a.que == 'filme' and os.path.exists(f):
            continue
        t1 = time.time()
        mover(B, bpy, o, u, t)
        s.render.filepath = f + '.parte.png'
        bpy.ops.render.render(write_still=True)
        os.replace(f + '.parte.png', f)
        print('GRAVADO %s %.1f s' % (os.path.basename(f), time.time() - t1), flush=True)


if __name__ == '__main__':
    main()
