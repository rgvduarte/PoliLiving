#!/usr/bin/env python3
"""Último capítulo: do bloco ao bairro, à mesma hora azul da capa. A câmara parte do bloco e recua até se verem várias fileiras.

  python bairro.py imagem --quando 1 --res 960x540 --amostras 48 --saida x.png       uma imagem (quando: 0 a 1 do movimento)
  python bairro.py filme  --imagens 0-239 --res 1920x1080 --amostras 40 --saida <pasta>   imagens em bruto, com retoma

O edifício é o da capa (capa.py e base.py), repetido por instâncias: uma só malha em memória.
Escolhas de cena, não são dados do projeto: implantação, ruas, árvores, candeeiros, céu e quais as casas com luz.
"""
import argparse, math, os, random, sys, time
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import capa as K

IPS, DUR = 24, 10.0
N = round(IPS * DUR)
LADO, INTERVALO, PASSO_Z = 19.62, 14.0, 50.0             # blocos encostados pelas empenas cegas, intervalo entre grupos, distância entre fileiras
PAREDE = ('reboco',)
# por fileira, os grupos da direita para a esquerda: quantos blocos cada um. O bloco da capa é o da ponta direita de um grupo de três
GRUPOS = [(53.24, (2, 3, 2)), (48.0, (3, 2, 2)), (40.0, (2, 3, 2))]
CENTRO = (-20.0, -50.0)                                    # meio do bairro, em eixos do projeto (x, z)


def fileira(f):
    """(centros dos blocos, centros dos intervalos entre grupos) de uma fileira."""
    x, ns = GRUPOS[f]
    b, v = [], []
    for g, n in enumerate(ns):
        if g:
            v.append(x - LADO / 2 - INTERVALO / 2)
            x -= LADO + INTERVALO
        for k in range(n):
            if k:
                x -= LADO
            b.append(round(x, 2))
    return b, v


FILEIRAS = range(len(GRUPOS))


def lugares():
    """(ordem na fileira, fileira, x, z), do bloco da capa para fora."""
    r = [(k, f, x, -f * PASSO_Z) for f in FILEIRAS for k, x in enumerate(fileira(f)[0])]
    return sorted(r, key=lambda q: math.hypot(q[2], q[3] * 0.8))


# ---------------------------------------------------------------- câmara

# instante, posição (x, y, z), alvo (x, y, z), lente em mm (quadro de 36 mm)
CHAVES = [(0.0, (17.5, 1.7, 40.0), (1.0, 6.4, 0.0), 40.0),
          (0.30, (22.0, 7.0, 56.0), (1.0, 7.0, 0.0), 37.0),
          (1.0, (50.0, 40.0, 104.0), (-13.0, 7.0, -40.0), 32.0)]


def camara(u):
    t = np.array([c[0] for c in CHAVES])
    def curva(v):
        """Passa pelas chaves sem quebras (Hermite monótona por eixo)."""
        v = np.array(v, float)
        d = np.diff(v, axis=0) / np.diff(t)[:, None]
        m = np.zeros_like(v)
        for i in range(1, len(t) - 1):
            m[i] = np.where(d[i - 1] * d[i] > 0, 2 * d[i - 1] * d[i] / np.where(d[i - 1] + d[i] == 0, 1, d[i - 1] + d[i]), 0)
        i = min(np.searchsorted(t, u, 'right') - 1, len(t) - 2)
        i = max(i, 0)
        h = t[i + 1] - t[i]
        s = (u - t[i]) / h
        return (2 * s ** 3 - 3 * s ** 2 + 1) * v[i] + (s ** 3 - 2 * s ** 2 + s) * h * m[i] + (-2 * s ** 3 + 3 * s ** 2) * v[i + 1] + (s ** 3 - s ** 2) * h * m[i + 1]
    return curva([c[1] for c in CHAVES]), curva([c[2] for c in CHAVES]), float(curva([(c[3],) for c in CHAVES])[0])


def ritmo(i):
    """Arranca e pára devagar."""
    u = i / (N - 1)
    a, b = 0.10, 0.42                                    # quanto dura o arranque e a chegada
    area = 1 - a / 2 - b / 2
    d = lambda x: x * x / (2 * a) if x < a else (x - a / 2 if x < 1 - b else 1 - a / 2 - b / 2 - (1 - x) ** 2 / (2 * b))
    return min(d(u) / area, 1.0)


# ---------------------------------------------------------------- cena

def luz_por_casa(B, bpy):
    """Quais as divisões com luz, em que tom e quando acendem: decide-se no material, pela divisão e pelo bloco."""
    final = K.pesos(None)
    for m in bpy.data.materials:
        if not (m.name.startswith('capa-luz') or m.name.startswith('capa-candeeiro') or m.name.startswith('capa-saida')) or not m.use_nodes:
            continue
        t = m.node_tree
        n = B._Nos(t)
        e = next(q for q in t.nodes if q.type == 'EMISSION')
        atr = lambda nome, tipo: n.no('ShaderNodeAttribute', attribute_name=nome, attribute_type=tipo).outputs
        sala, bloco = atr('sala', 'OBJECT')['Fac'], atr('bloco', 'INSTANCER')['Fac']
        agora = n.no('ShaderNodeValue')
        agora.name = 'agora'
        r = n.no('ShaderNodeTexWhiteNoise', {'Vector': n.no('ShaderNodeCombineXYZ', {0: sala, 1: bloco, 2: 3.0}).outputs[0]}, noise_dimensions='3D')
        q = n.no('ShaderNodeSeparateColor', {0: r.outputs['Color']}).outputs
        # bloco da capa: os pesos da capa. Os outros: ao acaso, com o átrio sempre aceso
        acesa = n.conta('GREATER_THAN', n.conta('ADD', q[0], atr('fixa', 'OBJECT')['Fac']), 0.36)
        quando = n.conta('ADD', atr('quando', 'INSTANCER')['Fac'], n.conta('MULTIPLY', q[1], 1.6))
        sobe = n.conta('MINIMUM', n.conta('MAXIMUM', n.conta('MULTIPLY', n.conta('SUBTRACT', agora.outputs[0], quando), 2.4), 0.0), 1.0)
        outros = n.conta('MULTIPLY', n.conta('MULTIPLY', acesa, sobe), n.conta('ADD', 0.45, n.conta('MULTIPLY', q[2], 0.75)))
        e_capa = n.conta('LESS_THAN', bloco, 0.5)
        peso = n.conta('ADD', n.conta('MULTIPLY', e_capa, atr('peso', 'OBJECT')['Fac']), n.conta('MULTIPLY', n.conta('SUBTRACT', 1.0, e_capa), outros))
        forca = e.inputs[1]
        antes = forca.links[0].from_socket if forca.links else forca.default_value
        t.links.new(n.conta('MULTIPLY', antes, peso), forca)
        c = K.CASAS
        base = tuple(e.inputs[0].default_value)[:3]
        e.inputs[0].default_value = (base[0] * c[0], base[1] * c[1], base[2] * c[2], 1)
    salas = {}
    for o in bpy.data.objects:
        if o.lightgroup and o.lightgroup != 'ceu':
            g = o.lightgroup
            o['sala'] = float(salas.setdefault(g, len(salas) + 1))
            o['peso'] = float(final[g][0] / K.CASAS[0]) if g in final and np.ndim(final[g]) else (float(np.mean(final.get(g, 0))) if g in final else 0.0)
            o['fixa'] = 1.0 if g == 'atrio' else 0.0
            if g == 'tras':
                o['peso'] = 0.5
            o.lightgroup = ''


def cores(B, bpy):
    """As três cores do capítulo da fachada, escolhidas bloco a bloco."""
    feito = 0
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for q in [q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED']:
            if not m.name.startswith(PAREDE):
                continue
            n, e = B._Nos(m.node_tree), q.inputs['Base Color']
            c = n.no('ShaderNodeAttribute', attribute_name='cor', attribute_type='INSTANCER').outputs['Fac']
            antes = e.links[0].from_socket if e.links else tuple(e.default_value)[:3]
            def tinge(a, cor, k):
                f = n.conta('COMPARE', c, k, 0.1)
                b = tuple(x / y for x, y in zip(cor, (0.80, 0.79, 0.765))) + (1,)
                v = n.no('ShaderNodeMix', {0: 1.0, 6: a if not isinstance(a, tuple) else (*a, 1), 7: b}, data_type='RGBA', blend_type='MULTIPLY').outputs[2]
                return n.no('ShaderNodeMix', {0: f, 6: a if not isinstance(a, tuple) else (*a, 1), 7: v}, data_type='RGBA').outputs[2]
            m.node_tree.links.new(tinge(tinge(antes, (0.430, 0.240, 0.055), 1.0), (0.191, 0.091, 0.047), 2.0), e)
            feito += 1
    print('paredes com cor:', feito, flush=True)


def candeeiro(B, bpy):
    """Candeeiro de rua, simples: poste, braço e luminária. Indicativo."""
    M = B.Malha()
    M.caixa(-0.05, 0.05, 0.0, 6.4, -0.05, 0.05, 0.0)
    M.caixa(-0.05, 0.05, 6.32, 6.40, -0.05, 1.3, 0.0)
    corpo = B._obj('rua-poste', M.fazer('rua-poste'), (0, 0, 0), [B._simples('rua-metal', (0.05, 0.052, 0.056), 0.45, 0.6)], 'candeeiros')
    m, n, s = B._novo('rua-luz')
    e = n.no('ShaderNodeEmission', {0: (1.0, 0.70, 0.42), 1: 190.0})
    n.t.links.new(e.outputs[0], s.inputs[0])
    m.cycles.emission_sampling = 'FRONT'
    v = [(-0.10, 6.31, 0.75), (0.10, 6.31, 0.75), (0.10, 6.31, 1.28), (-0.10, 6.31, 1.28)]
    luz = B._obj('rua-luz', B.Malha()._junta(v, [(3, 2, 1, 0)], 0).fazer('rua-luz'), (0, 0, 0), [m], 'candeeiros')
    return corpo, luz


def cena(res, amostras, fios, limiar=0.02):
    import base as B
    import bpy
    s = B.preparar('final', threads=fios)
    s.render.resolution_x, s.render.resolution_y = res
    c = s.cycles
    c.samples, c.adaptive_threshold, c.adaptive_min_samples, c.seed = amostras, limiar, min(12, amostras), 5
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 6, 3, 3, 16
    c.sample_clamp_indirect = 2.5
    ed = B.carregar_edificio()
    B.luz('crepusculo')
    for o in [o for o in bpy.data.objects if o.name.startswith('sol')]:
        bpy.data.objects.remove(o)
    antes = set(bpy.data.objects)
    v = dict(K.VISTAS['larga'])
    cam = K.Camara(v, (2880, 1620), K.MARGEM)
    K.interiores(B, ed, cam)
    K.luzes(B, bpy, ed, cam)
    K.varandas(B, bpy)
    B._obj('faixa', B._anel_ret((-10.45, 10.45, -9.45, 9.45), (-9.7, 9.7, -8.55, 8.55), B.TERRENO - 0.02).fazer('faixa'), (0, 0, 0), ['brita'], 'terreno')
    luz_por_casa(B, bpy)
    # o bloco inteiro numa coleção, para se repetir
    bloco = bpy.data.collections.new('bloco')
    for o in list(bpy.data.objects):
        for q in list(o.users_collection):
            q.objects.unlink(o)
        bloco.objects.link(o)
    cores(B, bpy)
    r = random.Random(4)
    for k, (cl, f, x, z) in enumerate(lugares()):
        e = bpy.data.objects.new('bloco-%d' % k, None)
        e.instance_type, e.instance_collection = 'COLLECTION', bloco
        e.location = B.P(x, 0, z)
        e['bloco'] = float(0 if k == 0 else k)
        e['cor'] = float([[1, 0, 0, 0, 0, 2, 2], [0, 0, 0, 2, 2, 1, 1], [2, 2, 0, 0, 0, 1, 1]][f % 3][cl % 7])
        e['quando'] = 2.0 + 0.052 * math.hypot(x, z * 0.8) - 1.0 if k else 0.0
        s.collection.objects.link(e)
    envolvente(B, bpy, s)
    K.ceu(B, bpy, K.CEU)
    w = s.world.node_tree
    bg = next(q for q in w.nodes if q.type == 'BACKGROUND')
    n = B._Nos(w)
    cor = bg.inputs[0].links[0].from_socket
    # o céu à vista e a luz que ele dá regulam-se à parte, como na capa
    lp = n.no('ShaderNodeLightPath').outputs['Is Camera Ray']
    dado = n.vezes(cor, 1.0) if False else cor
    g1 = n.no('ShaderNodeBackground', {0: n.no('ShaderNodeMix', {0: 1.0, 6: cor, 7: (*tuple(float(q) for q in K.CEU_LUZ), 1.0)}, data_type='RGBA', blend_type='MULTIPLY').outputs[2], 1: 1.0})
    g2 = n.no('ShaderNodeBackground', {0: n.no('ShaderNodeMix', {0: 1.0, 6: cor, 7: (*tuple(float(q) for q in K.FUNDO), 1.0)}, data_type='RGBA', blend_type='MULTIPLY').outputs[2], 1: 1.0})
    mx = n.no('ShaderNodeMixShader', {0: lp, 1: g1.outputs[0], 2: g2.outputs[0]})
    saida = next(q for q in w.nodes if q.type == 'OUTPUT_WORLD')
    w.links.new(mx.outputs[0], saida.inputs[0])
    o = B.camara((0, 0, 0), (0, 1, 0), 35, vertical=False)
    o.data.dof.use_dof = False
    return B, bpy, s, o


def envolvente(B, bpy, s):
    """Ruas, passeios, relva, árvores e candeeiros, com as medidas da rua do modelo."""
    T = B.TERRENO
    x0, x1 = min(q[2] for q in lugares()) - 15.0, max(q[2] for q in lugares()) + 15.0
    xa, xb = x0 - 9.0, x1 + 9.0                          # eixos das duas ruas que fecham o bairro
    asf, pas = K._humido(B, 'b-asfalto', (0.052, 0.052, 0.054), None, (0.24, 0.46), 0.9), K._humido(B, 'b-passeio', (0.20, 0.195, 0.185), (0.40, 0.20), (0.34, 0.62), 0.7)
    zf = [-f * PASSO_Z for f in FILEIRAS]
    ruas = [z + 16.65 for z in zf] + [zf[-1] - PASSO_Z + 16.65]
    R, L = B.Malha(), B.Malha()
    for z in ruas:
        fora = 260 if z == ruas[0] else 3.5
        R.plano(xa - fora, xb + fora, z - 3.5, z + 3.5, T - 0.125)
        L.caixa(xa + 5.5, xb - 5.5, T - 0.25, T, z - 7.14, z - 3.5, 0.02)
        L.caixa(xa + 5.5, xb - 5.5, T - 0.25, T, z + 3.5, z + 5.65, 0.02)
    for x in (xa, xb):
        R.plano(x - 3.5, x + 3.5, ruas[-1] - 3.5, ruas[0] + 3.5, T - 0.120)
    # passeio até à porta de cada bloco já faz parte do passeio da frente
    B._obj('ruas', R.fazer('ruas'), (0, 0, 0), [asf], 'terreno')
    B._obj('passeios', L.fazer('passeios', normais=True), (0, 0, 0), [pas], 'terreno')
    M = B.Malha()
    for z in ruas:
        k = xa + 8
        while k < xb - 8:
            M.plano(k, k + 2.0, z - 0.06, z + 0.06, T - 0.118)
            k += 5.0
    B._obj('marcas', M.fazer('marcas'), (0, 0, 0), ['marcacao'], 'terreno')
    B._obj('relva', B.Malha().plano(xa - 45, xb + 45, ruas[-1] - 45, 85, T - 0.13).fazer('relva-b'), (0, 0, 0), ['relva'], 'terreno')
    # do lado de cá da primeira rua, a praça da capa e depois jardim
    B._obj('praca', B.Malha().plano(xa + 5.5, xb - 5.5, ruas[0] + 5.65, ruas[0] + 21.0, T + 0.002).fazer('praca'), (0, 0, 0), [K._humido(B, 'b-praca', (0.13, 0.128, 0.122), (0.60, 0.40), (0.24, 0.52), 0.7, 0.5)], 'terreno')
    # entre ruas a relva fica à cota do passeio
    G = B.Malha()
    for z in ruas:
        G.plano(xa + 5.5, xb - 5.5, z - PASSO_Z + 5.65, z - 7.14, T - 0.03)
    B._obj('jardins', G.fazer('jardins'), (0, 0, 0), ['relva'], 'terreno')
    e = B._encostas()
    q = np.empty(len(e.vertices) * 3, 'f')
    e.vertices.foreach_get('co', q)
    q = q.reshape(-1, 3)
    q[:, :2] *= 2.3
    q[:, 2] = (q[:, 2] + 0.46) * 1.35 + T - 0.6
    q[:, 1] += -CENTRO[1]
    e.vertices.foreach_set('co', q.ravel())
    B._obj('serra', e, (0, 0, 0), ['serra'], 'terreno')
    b = B._mat['serra'].node_tree.nodes['bruma'].inputs
    b[0].default_value, b[1].default_value = (0.30, 0.42, 0.62, 1), 0.035
    r = random.Random(12)
    pl = B._plantas()
    pts = {k: [] for k in pl}
    def livre(x, z, folga):
        for z0 in ruas:
            if abs(z - z0 + 0.75) < 6.6 + folga * 0.4:
                return False
        if abs(x - xa) < 5 or abs(x - xb) < 5:
            return False
        return all(abs(x - q[2]) > 10.6 + folga or abs(z - q[3]) > 9.6 + folga for q in lugares())
    # árvores nos jardins de trás e entre blocos
    for f, z in enumerate(zf):
        b, v = fileira(f)
        for x in v + [max(b) + 15.5, min(b) - 15.5]:
            for dz in (-6.0, 3.5):
                if r.random() < 0.9:
                    pts['arvore-a' if r.random() < 0.6 else 'arvore-b'].append((x + r.uniform(-0.8, 0.8), -(z + dz + r.uniform(-1.5, 1.5)), T - 0.04, r.uniform(0, 6.28), r.uniform(1.9, 2.5)))
        for k in range(15):
            x, w = r.uniform(xa + 7, xb - 7), z - r.uniform(13.5, 21.0)
            if livre(x, w, 1.6):
                pts[r.choice(('arvore-a', 'arvore-b'))].append((x, -w, T - 0.04, r.uniform(0, 6.28), r.uniform(1.7, 2.6)))
        for k in range(26):
            x, w = r.uniform(xa + 7, xb - 7), z - r.uniform(10.8, 22.0)
            if livre(x, w, 0.6):
                pts[r.choice(('arbusto-a', 'arbusto-c', 'arbusto-e'))].append((x, -w, T - 0.04, r.uniform(0, 6.28), r.uniform(0.8, 1.3)))
    # fora do bairro: mata rala à volta e do lado de cá da primeira rua
    k = 0
    while k < 900:
        x, z = r.uniform(-400, 400), r.uniform(-520, 95)
        if xa - 8 < x < xb + 8 and ruas[-1] - 10 < z < 30:
            continue
        if any(abs(z - q) < 7 for q in ruas) or abs(x - xa) < 7 or abs(x - xb) < 7:
            continue
        if z > 0 and (x > -20 and r.random() < 0.985 or z > 60):
            k += 1
            continue
        d = math.hypot(x, z - CENTRO[1])
        a = math.sin(x / 47) + math.sin(z / 39 + 1.3) + math.sin((x + z) / 71)
        if a < -0.2 and r.random() < 0.8:
            k += 1
            continue
        h = B._altura_encosta(x / 2.3, -(z - CENTRO[1]) / 2.3)
        pts['arvore-a-longe' if r.random() < 0.55 else 'arvore-b-longe'].append((x, -z, (h + 0.46) * 1.35 + T - 0.5, r.uniform(0, 6.28), r.uniform(1.2, 2.4)))
        k += 1
    for k in range(16):                                  # duas linhas de árvores na praça
        x = xa + 13 + k * 12.2
        if x < xb - 10 and not -18 < x < 44:               # abertas onde passa a câmara
            for w, q in ((ruas[0] + 12.0, 1.7), (ruas[0] + 19.0, 1.9)):
                pts['arvore-a' if (k + int(w)) % 3 else 'arvore-b'].append((x + r.uniform(-0.4, 0.4), -w, T - 0.02, r.uniform(0, 6.28), q * r.uniform(0.9, 1.12)))
    # candeeiros
    for nome, (me, mats) in pl.items():
        if pts[nome]:
            B._espalhar('veg-' + nome, me, mats, pts[nome])
    mata(B, bpy)
    # luz rasteira nos jardins entre blocos, para a noite não os apagar
    m, n, sm = B._novo('b-jardim-luz')
    n.t.links.new(n.no('ShaderNodeEmission', {0: (1.0, 0.72, 0.42), 1: 26.0}).outputs[0], sm.inputs[0])
    J = B.Malha()
    for f, z in enumerate(zf):
        for x0 in fileira(f)[1]:
            for dz in (-6.5, -1.0, 4.5):
                x = x0 + (1.6 if dz == -1.0 else -1.6)
                J.caixa(x - 0.06, x + 0.06, T + 0.42, T + 0.56, z + dz - 0.06, z + dz + 0.06, 0.0)
    B._obj('jardim-luz', J.fazer('jardim-luz'), (0, 0, 0), [m], 'terreno')
    B._colecao('candeeiros')
    candeeiro(B, bpy)
    col = bpy.data.collections['candeeiros']
    s.collection.children.unlink(col)
    for i, z in enumerate(ruas):
        for c in range(-5, 3):
            o = bpy.data.objects.new('candeeiro-%d-%d' % (i, c), None)
            o.instance_type, o.instance_collection = 'COLLECTION', col
            o.location = B.P(15.0 + c * 25.0, T, z + 4.6)
            o.rotation_euler = (0, 0, math.pi)           # do lado de lá do passeio, virado para a rua
            s.collection.objects.link(o)


def mata(B, bpy):
    """Mata nas encostas ao longe, com clareiras, como na capa: sem ela a serra ficava lisa."""
    f = np.random.default_rng(23)
    n = 90000
    d, a = np.sqrt(f.uniform(150.0 ** 2, 1500.0 ** 2, n)), f.uniform(0.15 * math.pi, 0.95 * math.pi, n)
    x, y = d * np.cos(a), d * np.sin(a)
    onda = [(f.uniform(0, 2 * math.pi), f.uniform(0, 2 * math.pi), k) for k in (1 / 420, 1 / 330, 1 / 190, 1 / 150, 1 / 90, 1 / 70)]
    cerrada = sum(np.sin((x * math.cos(p) + y * math.sin(p)) * k * 2 * math.pi + b) for p, b, k in onda)
    fica = (cerrada + (d - 420) / 260 > 0.1) | (f.random(n) < 0.05)
    mats = {}

    def com_bruma(k):
        m = B._mat[k].copy()
        t = m.node_tree
        s = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL')
        o = s.inputs[0].links[0].from_socket
        g = B._Nos(t)
        dist = g.no('ShaderNodeCameraData').outputs['View Distance']
        parte = g.conta('SUBTRACT', 1.0, g.conta('EXPONENT', g.conta('MULTIPLY', g.conta('POWER', g.conta('MULTIPLY', dist, 1 / 1700.0), 1.5), -1.0)))
        e = B._mat['serra'].node_tree.nodes['bruma'].inputs
        e = g.no('ShaderNodeEmission', {0: tuple(e[0].default_value), 1: e[1].default_value})
        t.links.new(g.no('ShaderNodeMixShader', {0: parte, 1: o, 2: e.outputs[0]}).outputs[0], s.inputs[0])
        return m
    pl = B._plantas()
    for j, nome in enumerate(('arvore-a-longe', 'arvore-b-longe')):
        me, ms = pl[nome]
        for k in ms:
            if k not in mats:
                mats[k] = com_bruma(k)
        pts = [(x[k] + CENTRO[0], y[k] - CENTRO[1], (B._altura_encosta(x[k] / 2.3, y[k] / 2.3) + 0.46) * 1.35 + B.TERRENO - 1.0, f.uniform(0, 6.28), f.uniform(1.4, 2.8)) for k in np.flatnonzero(fica & (np.arange(n) % 2 == j))]
        print('mata', nome, len(pts), flush=True)
        B._espalhar('mata-' + nome, me, [mats[k] for k in ms], pts)


def mover(B, bpy, o, u, t):
    from mathutils import Vector
    p, a, l = camara(u)
    o.location = B.P(*p)
    o.rotation_euler = (Vector(B.P(*a)) - Vector(B.P(*p))).to_track_quat('-Z', 'Y').to_euler()
    o.data.lens, o.data.shift_x, o.data.shift_y = l, 0, 0
    o.data.sensor_fit, o.data.sensor_width = 'HORIZONTAL', 36.0
    for m in bpy.data.materials:
        if m.use_nodes and 'agora' in m.node_tree.nodes:
            m.node_tree.nodes['agora'].outputs[0].default_value = t


def main():
    p = argparse.ArgumentParser()
    p.add_argument('que', choices=['imagem', 'filme'])
    p.add_argument('--quando', type=float, default=1.0)
    p.add_argument('--imagens', default='0-%d' % (N - 1))
    p.add_argument('--passo', type=int, default=1)
    p.add_argument('--lista', help='índices de imagens separados por vírgula; substitui --imagens e --passo')
    p.add_argument('--res', default='1920x1080')
    p.add_argument('--amostras', type=int, default=48)
    p.add_argument('--fios', type=int, default=4)
    p.add_argument('--saida', required=True)
    a = p.parse_args()
    t0 = time.time()
    B, bpy, s, o = cena(tuple(map(int, a.res.split('x'))), a.amostras, a.fios)
    K.reveladora(bpy)
    s.render.use_persistent_data = True
    print('cena %.1f s' % (time.time() - t0), flush=True)
    if a.que == 'imagem':
        fila = [(a.quando, DUR + 1 if a.quando >= 1 else a.quando * DUR, a.saida)]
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
