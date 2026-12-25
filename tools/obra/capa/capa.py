#!/usr/bin/env python3
"""Capa nova da apresentação: o edifício à hora azul, em ecrã inteiro, com as casas a acenderem-se.

  python capa.py tracar  --vista larga --res 2880x1620 --amostras 192 --fios 3 --saida <pasta>    traça uma vez, com um grupo de luz por casa
  python capa.py revelar --vista larga --saida <pasta> --imagem capa-g.webp:2880x1620 ...          compõe e grava a imagem final
  python capa.py filme   --vista larga --saida <pasta> --res 1920x1080 --destino <pasta de imagens> imagens do filme

Trabalha com base.py (cena do edifício), sem o alterar. $POLI_OBRA indica a pasta de trabalho.
Câmara de nível, com a objetiva deslocada: as prumadas ficam direitas. A lente e o deslocamento calculam-se para o edifício cair na
moldura pedida (frações da imagem).
Escolhas de cena, não são dados do projeto: céu, envolvente, candeeiros, mobília e quais as divisões com luz.
"""
import argparse, json, math, os, random, sys, time
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

# pos: câmara em eixos do projeto (x, y, z); rumo em graus (0 olha para a fachada, -z; positivo roda para +x);
# x: onde começa e acaba o edifício na largura; base: onde assenta (fração da altura, a partir de cima)
VISTAS = {
    'larga': dict(res=(2880, 1620), pos=(19.0, 1.45, 38.0), rumo=-21.0, x=(0.475, 0.93), base=0.87, ancora=(0.66, 0.62)),
    'alta': dict(res=(1080, 1920), pos=(15.0, 1.45, 38.0), rumo=-17.0, x=(0.09, 0.91), base=0.785, ancora=(0.5, 0.62)),
}
MARGEM = 1.035                   # quanto o filme se aproxima
CEU = dict(tipo='fisico', el=-4.0, az=-172.0, forca=1.0)


def cantos():
    return np.array([(x, y, z) for x in (-9.8, 9.8) for y in (-0.37, 13.98) for z in (-8.8, 8.8)], float)


class Camara:
    """Projeção de nível com objetiva deslocada; ajusta-se à moldura pedida."""

    def __init__(s, v, res, margem=1.0):
        s.p, s.r = np.array(v['pos'], float), math.radians(v['rumo'])
        s.w, s.h = res
        asp = s.w / s.h
        q = s.tangentes(cantos())
        a, b = q[:, 0].min(), q[:, 0].max()
        s.larg = (b - a) / (v['x'][1] - v['x'][0])           # largura do quadro a um metro
        s.x0 = a - v['x'][0] * s.larg                          # tangente no bordo esquerdo
        alt = s.larg / asp
        chao = q[:, 1].min() if 'chao' not in v else v['chao']
        s.y1 = chao + v['base'] * alt                          # tangente no bordo de cima
        # o quadro traçado é maior do que a imagem final: é daí que o filme parte
        ax, ay = v.get('ancora', (0.5, 0.5))
        s.x0 -= ax * (margem - 1) * s.larg
        s.y1 += ay * (margem - 1) * alt
        s.larg, s.alt = s.larg * margem, alt * margem
        alt = s.alt
        maior = max(s.larg, alt)
        s.lente = 36.0 / maior
        s.dx = (s.x0 + s.larg / 2) / maior
        s.dy = (s.y1 - alt / 2) / maior

    def tangentes(s, q):
        v = np.asarray(q, float) - s.p
        c, k = math.cos(s.r), math.sin(s.r)
        frente = v[..., 0] * k - v[..., 2] * c
        lado = v[..., 0] * c + v[..., 2] * k
        return np.stack([lado / frente, v[..., 1] / frente, frente], -1)

    def __call__(s, q):
        t = s.tangentes(q)
        return np.stack([(t[..., 0] - s.x0) / s.larg, (s.y1 - t[..., 1]) / s.alt], -1)


# ---------------------------------------------------------------- cena

# divisões da frente: nome -> (x dos pontos de luz no teto, x do vão junto ao candeeiro, x dos vãos). O piso 0 do lado direito tem o átrio e uma casa mais pequena
ESQUERDA = {'sala': ((-4.9, -2.9), -4.165, (-4.165, -2.75)), 'quarto': ((-8.1,), -7.15, (-7.15,))}
DIREITA = {'sala': ((-0.1, 2.2), 1.15, (-0.25, 1.15)), 'quarto2': ((5.0,), 4.15, (4.15,)), 'quarto': ((8.1,), 7.15, (7.15,))}
DIREITA_P0 = {'sala': ((3.2, 5.2), 4.15, (4.15,)), 'quarto': ((8.1,), 7.15, (7.15,))}


def divisoes():
    """(grupo de luz, piso, lado, divisão, pontos, vão do candeeiro, vãos): uma linha por divisão com janela para a frente."""
    return [('casa-%s%d-%s' % (l, f, n), f, l, n, *v) for f in range(4) for l, t in (('e', ESQUERDA), ('d', DIREITA if f else DIREITA_P0)) for n, v in t.items()]


SEPARA = False                   # só para afinar: a luz que sai pelos vãos em grupos à parte (sai-...)
SAI = 0.55                       # força da luz que sai por cada vão para a varanda, em relação à do teto
GRUPOS = ['ceu'] + [d[0] for d in divisoes()] + ['atrio', 'tras']


def _emissor(B, nome, forca):
    m, n, s = B._novo(nome)
    e = n.no('ShaderNodeEmission', {0: (1.0, 0.58, 0.27), 1: forca})
    n.t.links.new(e.outputs[0], s.inputs[0])
    return m


def _saida(B, forca):
    """A janela vista de fora como fonte de luz: emite só para a varanda e deixa passar tudo o resto. É a luz que a casa toda manda
    cá para fora (paredes, teto, cortinas), que com poucos ressaltos ficaria curta."""
    m, n, s = B._novo('capa-saida')
    fora = n.conta('SUBTRACT', 1.0, n.no('ShaderNodeNewGeometry').outputs['Backfacing'])
    e = n.no('ShaderNodeEmission', {0: (1.0, 0.55, 0.23), 1: n.conta('MULTIPLY', fora, forca)})
    x = n.no('ShaderNodeAddShader', {0: e.outputs[0], 1: n.no('ShaderNodeBsdfTransparent').outputs[0]})
    n.t.links.new(x.outputs[0], s.inputs[0])
    m.cycles.emission_sampling = 'FRONT'
    return m


def interiores(B, ed, cam):
    """Mobília simples do projeto e indicativa, e um candeeiro à vista em cada sala."""
    g = B.geometria()
    cor = dict(madeira=((0.30, 0.185, 0.10), 0.5), lacado=((0.72, 0.71, 0.68), 0.45), tecido=((0.30, 0.31, 0.30), 0.95), colchao=((0.78, 0.76, 0.72), 0.95),
               louca=((0.80, 0.80, 0.78), 0.25), vegetal=((0.045, 0.085, 0.025), 0.8), eletro=((0.03, 0.03, 0.032), 0.3))
    mats = {k: B._simples('capa-' + k, *v) for k, v in cor.items()}
    for k in g['mob']:
        if 'frente' not in k['fracao'] or 'varanda' in k['id'] or 'lavar' in k['nome'] or 'frigor' in k['nome'] or 'planta' in k['nome']:
            continue                                    # o vão da máquina e do frigorífico fica livre: não estão incluídos
        B.caixa('mob-' + k['id'], k['x'], k['y'], k['z'], mats[k['papel']], 'mobilia', 0.01)


def luzes(B, bpy, ed, cam):
    """Pontos de luz escondidos no teto e um candeeiro à vista em cada sala. Cada divisão no seu grupo de luz: quanto acende e
    com que tom decide-se depois, na composição, sem voltar a traçar."""
    for o in ed['luz'].values():
        o.hide_render = True
    tecto, fio = _emissor(B, 'capa-luz', 10.0), B._simples('capa-fio', (0.02, 0.02, 0.02), 0.5)
    chapa = B.Malha().caixa(-0.30, 0.30, -0.01, 0.01, -0.30, 0.30).fazer('emissor')

    def globo(r):
        n, m = 32, 16
        vs = [(r * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), r * math.cos(math.pi * j / m), r * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n)) for j in range(m + 1) for i in range(n)]
        return B.Malha()._junta(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], 0, True).fazer('globo', normais=True)

    def abajur(r0, r1, alt):
        """Quebra-luz de tecido, aberto em cima e em baixo."""
        n = 40
        vs = [(q * math.cos(2 * math.pi * i / n), y, q * math.sin(2 * math.pi * i / n)) for q, y in ((r1, -alt / 2), (r0, alt / 2)) for i in range(n)]
        return B.Malha()._junta(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 0, True).fazer('abajur', normais=True)
    # cada casa tem o seu candeeiro: (malha, meia altura, altura do centro, deslocação ao longo da fachada, força)
    tipos = [(globo(0.13), 0.13, 2.02, 0.0, 5.0), (abajur(0.17, 0.24, 0.22), 0.11, 1.95, 0.10, 1.5), (globo(0.10), 0.10, 1.80, -0.12, 6.0), (abajur(0.26, 0.26, 0.17), 0.085, 2.12, -0.05, 1.2)]
    qual = {'e0': 1, 'd0': 0, 'e1': 0, 'd1': 3, 'e2': 3, 'd2': 2, 'e3': 2, 'd3': 1}
    bolas = [_emissor(B, 'capa-candeeiro-%d' % k, t[4]) for k, t in enumerate(tipos)]
    N, PP = B.geometria()['niveis'], 3.24

    def poe(nome, me, p, mat, grupo, visivel):
        o = B._obj(nome, me, B.P(*p), [mat], 'luzes')
        o.lightgroup, o.visible_camera = grupo, visivel
    sai = _saida(B, SAI)
    def janela(g, x, f, l=0.68):
        v = [(-l / 2, 0.12, 0), (l / 2, 0.12, 0), (l / 2, 2.48, 0), (-l / 2, 2.48, 0)]
        poe('sai-%s-%.1f' % (g, x), B.Malha()._junta(v, [(0, 1, 2, 3)], 0).fazer('saida'), (x, f * PP, 7.55), sai, ('sai-' if SEPARA else '') + g, False)
    janela('atrio', -0.05, 0, 0.98)
    for g, f, lado, nome, xs, vao, vaos in divisoes():
        for x in vaos:
            janela(g, x, f)
        for x in xs:
            poe('luz-%s-%.1f' % (g, x), chapa, (x, f * PP + N['teto'] - 0.03, 5.0), tecto, g, False)
        if nome == 'sala':                              # na linha de vista da câmara, a pouco mais de um metro da janela
            k = qual['%s%d' % (lado, f)]
            me, meia, y, dx, _ = tipos[k]
            z = 6.35
            x = vao + dx + (vao - cam.p[0]) * (7.66 - z) / (cam.p[2] - 7.66)
            poe('candeeiro-' + g, me, (x, f * PP + y, z), bolas[k], g, True)
            t = B.Malha().tubo((0, meia, 0), (0, N['teto'] - y, 0), 0.006, 6)
            B._obj('fio-' + g, t.fazer('fio'), B.P(x, f * PP + y, z), [fio], 'luzes')
    for f in range(4):
        for x in (-8.1, -4.4, 1.0, 5.0, 8.1):           # as casas viradas para trás: da rua não se veem
            poe('luz-tras-%d-%.1f' % (f, x), chapa, (x, f * PP + N['teto'] - 0.03, -5.0), tecto, 'tras', False)
    for j, z in enumerate((6.4, 4.2, 2.2)):
        poe('luz-atrio-%d' % j, chapa, (0.0, N['teto'] - 0.03, z), tecto, 'atrio', False)


def _humido(B, nome, cor, laje=None, rug=(0.26, 0.60), manchas=1.0, brilho=0.5):
    """Chão liso depois da chuva: seco nas zonas altas, com brilho nas baixas. Reflete um pouco do céu e das janelas."""
    m, n, s = B._novo(nome)
    co = n.no('ShaderNodeTexCoord').outputs['Object']
    q = n.no('ShaderNodeSeparateColor', {0: n.imagem(B._mapa('chao'), B._escala(n, co, 1 / 9.0), caixa=False)}).outputs[0]
    f = n.conta('MULTIPLY', B._variacao(n, 'Asphalt031' if laje is None else 'Concrete047A', co, 1.6, 0.28), n.faixa(q, 0.8, 1.2, 0.84, 1.14))
    alt = n.conta('MULTIPLY', n.imagem(B.textura('Asphalt031' if laje is None else 'Concrete047A')['altura'], B._escala(n, co, 1 / 1.6), caixa=False), 0.0040 if laje is None else 0.0012)
    if laje:
        t = n.no('ShaderNodeTexBrick', {'Vector': co, 'Scale': 1.0, 'Mortar Size': 0.004, 'Mortar Smooth': 0.2, 'Brick Width': laje[0], 'Row Height': laje[1],
                                        'Color1': (0.90, 0.90, 0.90), 'Color2': (1.08, 1.08, 1.08), 'Mortar': (0.35, 0.35, 0.35), 'Bias': 0.0}, offset=0.5)
        f = n.conta('MULTIPLY', f, n.no('ShaderNodeRGBToBW', {0: t.outputs[0]}).outputs[0])
        alt = n.conta('ADD', alt, n.conta('MULTIPLY', t.outputs[1], -0.003))
    molha = n.faixa(q, 0.80, 1.20, 0.5 + 0.5 * manchas, 0.5 - 0.5 * manchas)
    b = n.no('ShaderNodeBump', {'Height': alt, 'Strength': n.faixa(molha, 0, 1, 1.0, 0.35), 'Distance': 1.0})
    c = n.vezes(cor, n.conta('MULTIPLY', f, n.faixa(molha, 0, 1, 1.0, 0.72)))
    B._principal(n, s, Base_Color=c, Roughness=n.faixa(molha, 0, 1, rug[1], rug[0]), Normal=b.outputs[0], Specular_IOR_Level=brilho)
    return m


def chao(B, bpy, t, v):
    """Do lado de cá da rua, um largo pavimentado em vez de relva: fundo calmo para o texto e para o botão."""
    B.pintar(t['estrada'], _humido(B, 'capa-asfalto', (0.052, 0.052, 0.054), None, (0.28, 0.50), 0.8))
    for k in ('passeio', 'passeio-oposto'):
        B.pintar(t[k], _humido(B, 'capa-' + k, (0.20, 0.195, 0.185), (0.40, 0.20), (0.34, 0.62), 0.7))
    B._obj('largo', B.Malha().plano(-62, 62, 22.30, 62, B.TERRENO + 0.002).fazer('largo'), (0, 0, 0), [_humido(B, 'capa-largo', (0.13, 0.128, 0.122), (1.20, 0.60), (0.34, 0.56), 0.7, 0.35)], 'terreno')
    import bmesh
    for k, o in t.items():
        if k.startswith('relva-'):                       # sem erva por cima do largo
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -20], context='FACES')
            bm.to_mesh(o.data)
            bm.free()


def arvores(B, t, v):
    """Do lado do título ficam só as árvores ao longe: a linha do horizonte desce e o céu respira."""
    import bmesh
    for k in [k for k in t if k.startswith('arv')]:
        o = t[k]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < v.get('arvores', -9) and (f.calc_center_median().length < 80 or f.calc_area() > 2.2 ** 2)], context='FACES')
        bm.to_mesh(o.data)
        bm.free()


def bosque(B, bpy, cam):
    """Mata nas encostas ao longe, com clareiras, só na parte que a câmara vê: sem ela a linha da serra ficava lisa e às esquinas."""
    f = np.random.default_rng(23)
    n = 150000
    d, t = np.sqrt(f.uniform(230.0 ** 2, 1250.0 ** 2, n)), f.uniform(0, 2 * math.pi, n)
    x, y = d * np.cos(t), d * np.sin(t)
    q = cam.tangentes(np.stack([x, 0 * x, -y], -1))
    u = (q[:, 0] - cam.x0) / cam.larg
    onda = [(f.uniform(0, 2 * math.pi), f.uniform(0, 2 * math.pi), k) for k in (1 / 260, 1 / 210, 1 / 120, 1 / 95, 1 / 60, 1 / 47)]
    mata = sum(np.sin((x * math.cos(a) + y * math.sin(a)) * k * 2 * math.pi + b) for a, b, k in onda)
    # mais cerrada no alto; uma ou outra árvore solta nas clareiras
    fica = (q[:, 2] > 0) & (u > -0.03) & (u < 1.03) & ((mata + (d - 500) / 260 > -0.2) | (f.random(n) < 0.05))
    mats = {}

    def com_bruma(k):
        m = B._mat[k].copy()
        t = m.node_tree
        s = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL')
        o = s.inputs[0].links[0].from_socket
        g = B._Nos(t)
        dist = g.no('ShaderNodeCameraData').outputs['View Distance']
        parte = g.conta('SUBTRACT', 1.0, g.conta('EXPONENT', g.conta('MULTIPLY', g.conta('POWER', g.conta('MULTIPLY', dist, 1 / 1500.0), 1.5), -1.0)))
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
        i = np.flatnonzero(fica & (np.arange(n) % 2 == j))
        pts = [(x[k], y[k], B._altura_encosta(x[k], y[k]) - 0.4, f.uniform(0, 6.28), f.uniform(0.9, 2.0)) for k in i]
        print('bosque', nome, len(pts), flush=True)
        B._espalhar('bosque-' + nome, me, [mats[k] for k in ms], pts)


def ceu(B, bpy, c):
    s = bpy.context.scene
    w = bpy.data.worlds.new('ceu-capa')
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes.clear()
    n = B._Nos(w.node_tree)
    if c['tipo'] == 'fisico':
        t = n.no('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING', sun_disc=False, sun_elevation=math.radians(c['el']), sun_rotation=0.0, altitude=c.get('alt', 100.0),
                 air_density=c.get('ar', 1.0), aerosol_density=c.get('po', 1.0), ozone_density=c.get('oz', 1.0))
        # azimute visto da fachada da entrada: 0 de frente, 90 do lado da empena T2, 180 atrás do edifício
        az = math.radians(c['az'])
        alvo = math.atan2(-math.cos(az), math.sin(az))       # direção do sol em Blender
        t.sun_rotation = math.pi / 2 - alvo
        cor = t.outputs[0]
    else:
        im = bpy.data.images.load(B._ceu(c['tipo']), check_existing=True)
        az = math.radians(c['az'])
        rot = (0.5 - c['u']) * 2 * math.pi - math.atan2(-math.cos(az), math.sin(az))
        mp = n.no('ShaderNodeMapping', {'Vector': n.no('ShaderNodeTexCoord').outputs['Generated'], 'Rotation': (0, 0, rot)})
        t = n.no('ShaderNodeTexEnvironment', {'Vector': mp.outputs[0]})
        t.image = im
        cor = t.outputs[0]
    bg = n.no('ShaderNodeBackground', {0: cor, 1: c['forca']})
    n.t.links.new(bg.outputs[0], n.no('ShaderNodeOutputWorld').inputs[0])
    w.lightgroup = 'ceu'
    w.cycles.sampling_method = 'MANUAL'
    w.cycles.sample_map_resolution = 1024


def tamanho(res):
    """Tamanho do quadro traçado para uma imagem final de res."""
    return tuple(2 * math.ceil(q * MARGEM / 2) for q in res)


def cena(v, res, amostras, fios, limiar, rapido=False):
    import base as B
    import bpy
    s = B.preparar('final', threads=fios)
    s.render.resolution_x, s.render.resolution_y = T = tamanho(res)
    c = s.cycles
    c.samples, c.adaptive_threshold, c.adaptive_min_samples, c.seed = amostras, limiar, min(16, amostras), 5
    c.max_bounces, c.diffuse_bounces, c.transparent_max_bounces = 8, 5, 24
    c.sample_clamp_indirect = 3.0
    ed = B.carregar_edificio()
    B.luz('crepusculo')
    for o in [o for o in bpy.data.objects if o.name.startswith('sol')]:
        bpy.data.objects.remove(o)
    t = B.terreno(relva=not rapido)
    chao(B, bpy, t, v)
    arvores(B, t, v)
    b = B._mat['serra'].node_tree.nodes['bruma'].inputs
    b[0].default_value, b[1].default_value = (0.30, 0.42, 0.62, 1), v.get('bruma', 0.035)
    for q in B._mat['serra'].node_tree.nodes:            # vista de rasante, a textura fina da encosta fazia riscas: fica lisa, só com as manchas largas
        if q.type == 'MAP_RANGE' and abs(q.inputs['To Max'].default_value - 1.35) < 1e-4:
            q.inputs['To Min'].default_value, q.inputs['To Max'].default_value = 0.96, 1.05
        if q.type == 'TEX_VORONOI':
            q.inputs['Scale'].default_value = 0.05
    cam = Camara(v, res, T[0] / res[0])
    if v.get('bosque', True):
        bosque(B, bpy, cam)
    vl = s.view_layers[0]
    for g in GRUPOS:
        vl.lightgroups.add(name=g)
    interiores(B, ed, cam)
    luzes(B, bpy, ed, cam)
    ceu(B, bpy, {**CEU, **v.get('ceu', {})})
    o = B.camara((0, 0, 0), (0, 1, 0), 35, vertical=False)
    o.location = B.P(*cam.p)
    o.rotation_euler = (math.pi / 2, 0, -cam.r)
    d = o.data
    d.sensor_fit, d.sensor_width, d.lens, d.shift_x, d.shift_y = 'AUTO', 36.0, cam.lente, cam.dx, cam.dy
    d.dof.use_dof = False
    return B, bpy, s, cam, ed


def tracar(a):
    v = dict(VISTAS[a.vista])
    if a.muda:
        v.update(eval(a.muda))
    if a.separa:
        globals()['SEPARA'] = True
        GRUPOS.extend(['sai-' + g for g in GRUPOS if g.startswith('casa') or g == 'atrio'])
    res = tuple(map(int, a.res.split('x'))) if a.res else v['res']
    t0 = time.time()
    B, bpy, s, cam, ed = cena(v, res, a.amostras, a.fios, a.limiar, a.rapido)
    print('câmara: lente %.1f mm, deslocamento %.3f %.3f' % (cam.lente, cam.dx, cam.dy), flush=True)
    vl = s.view_layers[0]
    s.cycles.use_denoising = False
    vl.cycles.denoising_store_passes = True
    vl.use_pass_position = True
    im = s.render.image_settings
    im.media_type = 'MULTI_LAYER_IMAGE'
    im.file_format, im.color_mode, im.color_depth, im.exr_codec = 'OPEN_EXR_MULTILAYER', 'RGBA', '16', 'ZIP'
    os.makedirs(a.saida, exist_ok=True)
    p = os.path.join(a.saida, a.nome or a.vista)
    s.render.filepath = p + '.bruto.exr'
    print('cena %.1f s' % (time.time() - t0), flush=True)
    t1 = time.time()
    if a.recorte:
        x0, y0, x1, y1 = map(float, a.recorte.split(','))
        s.render.use_border = s.render.use_crop_to_border = True
        s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, 1 - y1, 1 - y0
    s.render.film_transparent = True
    bpy.ops.render.render(write_still=True)
    print('traçado %.1f s' % (time.time() - t1), flush=True)
    # o céu à vista, sozinho: assim regula-se à parte da luz que dá ao edifício, como se faz com duas exposições
    s.render.film_transparent = False
    for o in bpy.data.objects:
        o.hide_render = True
    s.cycles.samples, s.cycles.use_adaptive_sampling = 8, False
    s.render.filepath = p + '.fundo.exr'
    bpy.ops.render.render(write_still=True)
    limpar(p, a.fios)
    print('limpo, total %.1f s' % (time.time() - t0), flush=True)


# ---------------------------------------------------------------- luz por grupos

def _canais(p):
    """Lê um EXR de camadas, uma passagem de cada vez, só quando é pedida."""
    import interiores as I
    i, onde, k = I._oiio().ImageInput.open(p), {}, 0
    while i.seek_subimage(k, 0):
        for j, x in enumerate(i.spec().channelnames):
            onde['.'.join(x.split('.')[-2:])] = (k, j, len(i.spec().channelnames))
        k += 1

    def c(nome, letras='RGB'):
        r = []
        for q in letras:
            k, j, n = onde['%s.%s' % (nome, q)]
            i.seek_subimage(k, 0)
            r.append(np.asarray(i.read_image(k, 0, j, j + 1, 'float'), np.float32).reshape(i.spec().height, i.spec().width))
        return np.nan_to_num(np.stack(r, -1))
    return c


def limpar(p, fios):
    """Tira o grão a cada grupo de luz em separado e guarda-os juntos."""
    import interiores as I
    c, f = _canais(p + '.bruto.exr'), _canais(p + '.fundo.exr')
    dn = I.Oidn(fios)
    A = np.clip(dn(c('Denoising Albedo'), nome=b'albedo'), 0, 1)
    N = dn(c('Denoising Normal', 'XYZ'), nome=b'normal')
    P = c('Position', 'XYZ')
    alfa = np.clip(c('Combined', 'A'), 0, 1)
    m = ((P[..., 1] < -8.95) & (P[..., 2] < -0.25) & (alfa[..., 0] > 0.5)).astype(np.float32)[..., None]          # o chão à frente do edifício
    e = ((np.abs(P[..., 0]) > 10.0) | (P[..., 1] > 8.95)).astype(np.float32)[..., None] * (1 - m)                  # árvores, relva e serra
    fora = {'chao': I._media_caixa(m, 1)[..., 0].astype(np.float16), 'longe': I._media_caixa(e, 1)[..., 0].astype(np.float16)}
    del P, m, e

    def guarda(q, x):
        fora[q] = dn(np.minimum(x, 60), A, N, True).astype(np.float16)
        print('  %-16s média %.5f  máximo %.2f' % (q, x.mean(), x.max()), flush=True)
    resto = c('Combined')
    for q in GRUPOS[1:]:
        x = c('Combined_' + q)
        resto -= x
        guarda(q, x)
    guarda('ceu', np.maximum(resto, 0))                  # tudo o que não é casa: o céu e a bruma da serra, que não tem grupo
    fora['fundo'] = (f('Combined') * (1 - alfa)).astype(np.float16)
    np.savez(p + '.npz', **fora)
    os.remove(p + '.bruto.exr')
    os.remove(p + '.fundo.exr')


# ---------------------------------------------------------------- composição

EXPOSICAO, TEMPERATURA, REVELACAO = 2.0, 6500, 'AgX - Medium High Contrast'
FUNDO = (0.42, 0.49, 0.42)           # o céu à vista
CEU_LUZ = (6.0, 3.7, 2.0)            # o que o céu dá ao edifício: mais aberto e menos azul do que o céu à vista
CEU_CHAO = (0.15, 0.25, 0.36)        # parte dessa luz que fica no chão da frente
CEU_LONGE = (0.36, 0.52, 0.80)        # e nas árvores e na serra, para o edifício se destacar
CEU_CURVA = {'larga': (0.124, 0.58), 'alta': (0.08, 0.25)}  # (luz que não muda, força): o céu à vista escurece mais depressa para cima do que para o horizonte
CHAO = {'larga': (0.80, 0.10), 'alta': (0.50, 0.024)}      # luz das casas no chão: quanto fica e onde começa a dobrar, para o texto se ler
VIDRO = 0.52                         # o céu refletido nos vidros é muito ciano: o vermelho não desce abaixo desta parte do verde
CASAS, ATRIO, TRAS = (9.0, 8.2, 5.4), (4.0, 3.6, 2.9), 3.0
# divisão: (quanto acende, tom de 0 mais amarelo a 1 mais claro, segundo em que acende). Ritmo irregular, que começa devagar e acelera
ACENDE = {
    'casa-d1-sala': (1.05, 0.35, 0.60), 'casa-e3-sala': (0.52, 0.80, 1.25), 'casa-e0-sala': (0.85, 0.15, 1.78),
    'atrio': (0.75, 0.90, 2.05),
    'casa-d3-quarto': (0.70, 0.55, 2.24), 'casa-d1-quarto2': (0.34, 0.05, 2.50), 'casa-d2-sala': (0.66, 0.70, 2.66), 'casa-e2-quarto': (0.30, 0.10, 2.86),
    'casa-d0-sala': (1.10, 0.85, 3.00), 'casa-e3-quarto': (0.16, 0.05, 3.16), 'casa-e1-sala': (1.00, 0.45, 3.26), 'casa-d3-sala': (0.78, 0.25, 3.40),
    'casa-d2-quarto': (0.82, 0.95, 3.50), 'casa-e2-sala': (1.22, 0.50, 3.60), 'casa-e0-quarto': (0.42, 0.65, 3.70), 'casa-d0-quarto': (0.30, 0.05, 3.80),
    'casa-d3-quarto2': (0.24, 0.20, 3.88), 'casa-e1-quarto': (0.48, 0.30, 3.98), 'casa-d1-quarto': (0.20, 0.05, 4.05), 'casa-d2-quarto2': (0.13, 0.05, 4.10),
}
SAI_COMPOE = (1.0, 1.0, 1.0)         # só com --separa
DURACAO, IPS = 5.5, 24


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def pesos(t=None):
    """Quanto pesa cada grupo no instante t do filme. Sem t: a imagem final."""
    t = DURACAO if t is None else t
    sai = np.array(SAI_COMPOE)
    noite = suave(t / 4.6)                               # entretanto o dia acaba de cair
    r = {'fundo': np.array(FUNDO) * (1.03 - 0.03 * noite), 'ceu': np.array(CEU_LUZ) * (1.22 - 0.22 * noite), 'tras': TRAS * noite}
    for g, (q, tom, quando) in ACENDE.items():
        u = min(max((t - quando) / 0.30, 0.0), 1.0)
        k = q * (1 - (1 - u) ** 3)                       # acende depressa e assenta
        r[g] = k * np.array(ATRIO if g == 'atrio' else CASAS) * (1 + (tom - 0.4) * np.array((-0.10, 0.06, 0.45)))
        r['sai-' + g] = r[g] * sai
    return r


def reveladora(bpy, exp=None, k=None, look=None):
    v = bpy.context.scene.view_settings
    v.view_transform, v.look = 'AgX', look or REVELACAO
    v.exposure, v.gamma = EXPOSICAO if exp is None else exp, 1.0
    v.use_white_balance, v.white_balance_temperature = True, k or TEMPERATURA
    s = bpy.context.scene.render.image_settings
    s.media_type = 'IMAGE'
    s.file_format, s.color_mode, s.color_depth, s.compression = 'PNG', 'RGB', '16', 0


class Revelador:
    """Linear para sRGB pela gestão de cor do Blender, com 16 bits. Devolve 0 a 1 em float."""

    def __init__(s, bpy, tmp):
        import interiores as I
        s.bpy, s.tmp, s.io, s.im = bpy, tmp, I._oiio(), None

    def __call__(s, a):
        h, w = a.shape[:2]
        if s.im is None or tuple(s.im.size) != (w, h):
            s.im = s.bpy.data.images.new('revelada', w, h, float_buffer=True)
            s.b = np.ones((h, w, 4), np.float32)
        s.b[..., :3] = a[::-1]
        s.im.pixels.foreach_set(s.b.ravel())
        s.im.save_render(s.tmp, scene=s.bpy.context.scene)
        o = s.io.ImageInput.open(s.tmp)
        r = np.asarray(o.read_image('float'), np.float32)[..., :3]
        o.close()
        os.remove(s.tmp)
        return r


class Luzes:
    """Soma dos grupos. Só refaz o que mudou desde a imagem anterior."""

    def __init__(s, p, vista):
        z = np.load(p + '.npz')
        s.g = {q: z[q].astype(np.float32) for q in z.files}
        L = np.array((0.2126, 0.7152, 0.0722), np.float32)
        lum = (s.g['fundo'] * np.array(FUNDO, np.float32)) @ L
        s.g['fundo'] = s.g['fundo'] * (np.maximum(lum, 1e-6) / CEU_CURVA[vista][0])[..., None] ** CEU_CURVA[vista][1] * (lum > 1e-6)[..., None]
        s.L, (parte, s.joelho) = L, CHAO[vista]
        ch, lo = s.g.pop('chao')[..., None], s.g.pop('longe', np.zeros((1, 1), np.float32))[..., None]
        s.g['ceu'][..., 0] = np.maximum(s.g['ceu'][..., 0], VIDRO * CEU_LUZ[1] / CEU_LUZ[0] * s.g['ceu'][..., 1])
        s.g['ceu'] = s.g['ceu'] * (1 + ch * (np.array(CEU_CHAO, np.float32) - 1)) * (1 + lo * (np.array(CEU_LONGE, np.float32) - 1))
        s.ch = ch
        for q in s.g:
            if q not in ('ceu', 'fundo'):
                s.g[q] = s.g[q] * (1 + ch * (parte - 1))
        s.w, s.soma = {}, 0.0

    def __call__(s, w):
        for q, x in s.g.items():
            novo = np.asarray(w.get(q, 0.0), np.float32) * np.ones(3, np.float32)
            d = novo - s.w.get(q, np.zeros(3, np.float32))
            if np.abs(d).max() > 1e-6:
                s.soma = s.soma + x * d
                s.w[q] = novo
        x, a = np.maximum(s.soma, 0), s.joelho           # as manchas de luz no chão dobram com suavidade, sem estourar
        lum = x @ s.L
        k = np.where(lum > a, (a + (lum - a) / (1 + (lum - a) / a)) / np.maximum(lum, 1e-6), 1)[..., None]
        return x * (1 + s.ch * (k - 1))


def grao(rng, h, w, forca):
    """Grão finíssimo, o mesmo nas três cores: tira os degraus de cor do céu ao passar para 8 bits."""
    return ((rng.random((h, w, 1), np.float32) + rng.random((h, w, 1), np.float32) - 1) * forca / 255).astype(np.float32)


def recorta(x, res, caixa):
    """Reduz com filtro largo (sem faiscar na rede) a parte pedida, com cantos em frações de píxel."""
    from PIL import Image
    if (caixa[2] - caixa[0], caixa[3] - caixa[1]) == tuple(res) and all(float(c).is_integer() for c in caixa):
        a, b, c, d = map(int, caixa)
        return x[b:d, a:c]
    return np.stack([np.asarray(Image.fromarray(x[..., k]).resize(res, Image.LANCZOS, box=caixa)) for k in range(3)], -1)


def moldura(v, T, u):
    """Parte do quadro traçado que se vê: u=0 inteiro, u=1 a imagem final."""
    k = 1 + (MARGEM - 1) * u
    fw, fh = T[0] / MARGEM, T[1] / MARGEM
    fw, fh = round(fw / 2) * 2, round(fh / 2) * 2
    w, h = T[0] + (fw - T[0]) * u, T[1] + (fh - T[1]) * u
    ax, ay = v['ancora']
    x, y = round(ax * (T[0] - fw)) * u, round(ay * (T[1] - fh)) * u
    return (x, y, x + w, y + h)


def revelar(a):
    """Imagens finais: --imagem caminho:LxA, tantas quantas for preciso."""
    import bpy
    from PIL import Image
    if a.muda:
        globals().update(eval(a.muda))
    reveladora(bpy)
    p = os.path.join(a.saida, a.nome or a.vista)
    x = Revelador(bpy, p + '-tmp%d.png' % os.getpid())(Luzes(p, a.vista)(pesos(a.instante)))
    rng = np.random.default_rng(9)
    for i in a.imagem:
        destino, res = i.rsplit(':', 1)
        if res == 'tudo':
            y = x
        else:
            y = recorta(x, tuple(map(int, res.split('x'))), moldura(VISTAS[a.vista], (x.shape[1], x.shape[0]), 1.0 if a.instante is None else suave(a.instante / DURACAO)))
        y = np.clip(y + grao(rng, *y.shape[:2], a.grao), 0, 1)
        im = Image.fromarray((y * 255 + 0.5).astype('u1'))
        k = dict(quality=a.qualidade, method=6) if destino.endswith('.webp') else {}
        im.save(destino, **k)
        print('GRAVADO', destino, im.size, os.path.getsize(destino) // 1024, 'KB', flush=True)


def filme(a):
    """Imagens do filme em bruto RGB de 16 bits pela saída padrão, para o ffmpeg."""
    import bpy
    if a.muda:
        globals().update(eval(a.muda))
    reveladora(bpy)
    p = os.path.join(a.saida, a.nome or a.vista)
    L, R = Luzes(p, a.vista), Revelador(bpy, p + '-tmp%d.png' % os.getpid())
    res = tuple(map(int, a.res.split('x')))
    n = round(DURACAO * IPS)
    rng, t0 = np.random.default_rng(9), time.time()
    for i in range(n):
        t = DURACAO * i / (n - 1)
        x = R(L(pesos(t)))
        u = suave(t / DURACAO)
        y = recorta(x, res, moldura(VISTAS[a.vista], (x.shape[1], x.shape[0]), 1.0 if i == n - 1 else u))
        y = np.clip(y + grao(rng, *y.shape[:2], a.grao), 0, 1)
        a.fluxo.write((y * 65535 + 0.5).astype('<u2').tobytes())
        if i % 12 == 0:
            print('filme %d/%d  %.0f s' % (i, n, time.time() - t0), file=sys.stderr, flush=True)
    a.fluxo.close()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('que', choices=['tracar', 'limpar', 'revelar', 'filme'])
    p.add_argument('--vista', default='larga')
    p.add_argument('--nome')
    p.add_argument('--res')
    p.add_argument('--amostras', type=int, default=192)
    p.add_argument('--limiar', type=float, default=0.02)
    p.add_argument('--fios', type=int, default=2)
    p.add_argument('--saida', required=True)
    p.add_argument('--imagem', action='append', default=[])
    p.add_argument('--instante', type=float)
    p.add_argument('--qualidade', type=int, default=90)
    p.add_argument('--grao', type=float, default=1.6)
    p.add_argument('--muda', help='dict(...) com valores a trocar, para ensaios')
    p.add_argument('--recorte', help='x0,y0,x1,y1 em frações, só para ver de perto')
    p.add_argument('--separa', action='store_true')
    p.add_argument('--rapido', action='store_true')
    a = p.parse_args()
    if a.que == 'filme':                                 # o Blender escreve mensagens na saída padrão: passam para a de erros
        a.fluxo = os.fdopen(os.dup(1), 'wb')
        os.dup2(2, 1)
    {'tracar': tracar, 'limpar': lambda a: limpar(os.path.join(a.saida, a.nome or a.vista), a.fios), 'revelar': revelar, 'filme': filme}[a.que](a)
