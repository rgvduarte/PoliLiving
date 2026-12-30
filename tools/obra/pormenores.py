#!/usr/bin/env python3
"""Pormenores da apresentação da obra: corte, plantas e materiais-exterior.

Corre com um Python que tenha o módulo bpy (Blender 5.3 ou superior):

  python tools/obra/pormenores.py --capitulo corte --perfil final --saida <pasta>            tudo o que o clip precisa
  python tools/obra/pormenores.py --capitulo corte --perfil final --imagens 0-59 --saida .   só uma parte (a contar de 0)
  python tools/obra/pormenores.py --capitulo corte --imagem-final --saida <pasta>            só a última, 1920x1080, mais amostras
  python tools/obra/pormenores.py --capitulo plantas --imagem-final --vertical --saida .     <id>-m.png, 1080x1350, para o telemóvel
  python tools/obra/pormenores.py --compor --capitulo corte --saida <pasta>                  escreve as imagens do clip (sem traçar)
  python tools/obra/pormenores.py --ancoras                                                  posição dos pontos em ancoras.json

--capitulo aceita vários ids separados por vírgulas, ou todos. materiais-exterior não tem clip: são cinco painéis traçados à parte e
juntos numa imagem, ao largo e ao alto, sempre com --imagem-final.
Perfis: prova 640x360, media 1280x720, final (ou clip) 1600x900. --res, --amostras e --fios mudam o que for preciso.

O QUE FICA EM DISCO
    <saida>/<id>/bruto/eNN.png     estados traçados; os que já existem são saltados, por isso o mesmo comando retoma
    <saida>/<id>.png, <id>-m.png   imagens finais
    <saida>/<id>/<id>-NNNN.png     imagens compostas a 1920x1080, a 24 por segundo; a última é a imagem final

PARA A PÁGINA (compõe o que faltar e junta)
  PY=<python com bpy> tools/obra/montar-clips.sh <pasta> <destino> corte plantas plantas-m materiais-exterior materiais-exterior-m

ESTADOS. As câmaras estão paradas. Cada imagem do clip aponta para um estado da cena e só os estados se traçam. No corte, juntar é
separar ao contrário; nas plantas, a cor das casas entra por mistura de duas imagens. O corte tem 38 estados para 129 imagens e as
plantas 42 para 106. Na composição, o clip começa na imagem final do capítulo anterior, se ela estiver em <saida>, e acaba na sua.

O QUE É DO PROJETO E O QUE NÃO É
    Do projeto (folhas 3, 11 e 13): todas as espessuras e a ordem das camadas do corte, os alvéolos, a separação de 0,20 m entre a
    laje da casa e a da varanda, as saliências de apoio de 0,15 x 0,15 m, paredes, vãos, portas, núcleo e escada das plantas.
    Dos acabamentos de referência: grés 60 x 60, teto em placa de gesso, rodapé, tinta branca, epóxi da varanda.
    Escolha de cena, sem valor de projeto: malha de aço e ondulação do isolamento (só a forma do sistema), cordões de aço da laje,
    perfis do teto e do forro, recuo de cada camada no corte (para se ver a que está por baixo), altura a que as plantas são
    cortadas (1,25 m), tons das casas, luz e terreno.
    O corte é feito a x = 8,90, na parede cheia do quarto junto à empena, e não a x = 7,35 (folha 13): ali o corte passa pela porta e
    a parede só aparece na verga. A composição é a mesma. A empena nunca é cortada.
"""
import argparse, json, math, os, shutil, sys, time
import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
import base as B

AQUI = B.AQUI
P = B.P
PERFIS = {'prova': ((640, 360), 12), 'media': ((1280, 720), 16), 'final': ((1920, 1080), 20), 'imagem-final': ((2880, 1620), 48)}
PERFIS['clip'] = PERFIS['final']
VERTICAL = (1080, 1350)


def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def _existe(p):
    return os.path.exists(p) and os.path.getsize(p) > 0


# ---------------------------------------------------------------- malhas

def solido(nome, contorno, furos, eixo, a0, a1, material, bisel=0.0015, dv=(0, 0), **props):
    """Sólido por extrusão de um contorno com furos. eixo 'x': contorno em (z, y); 'y': em (x, z); 'z': em (x, y).
    Origem no centro da caixa que o envolve, em coordenadas do projeto."""
    c = bpy.data.curves.new(nome, 'CURVE')
    c.dimensions, c.fill_mode = '2D', 'BOTH'
    c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = (a1 - a0) / 2 - bisel, bisel, 0, -bisel
    u0, u1 = min(p[0] for p in contorno), max(p[0] for p in contorno)
    v0, v1 = min(p[1] for p in contorno), max(p[1] for p in contorno)
    cu, cv, ca = (u0 + u1) / 2, (v0 + v1) / 2, (a0 + a1) / 2
    for anel in [contorno] + list(furos):
        s = c.splines.new('POLY')
        s.points.add(len(anel) - 1)
        for q, (u, v) in zip(s.points, anel):
            q.co = (u - cu, v - cv, 0, 1)
        s.use_cyclic_u = True
    t = bpy.data.objects.new(nome, c)
    bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    bpy.data.curves.remove(c)
    troca = {'x': lambda u, v, w: (w, v, u), 'y': lambda u, v, w: (u, w, v), 'z': lambda u, v, w: (u, v, w)}[eixo]
    for v in me.vertices:
        v.co = P(*troca(*v.co))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(32))
    me.materials.clear()
    me.materials.append(None)
    return B._obj(nome, me, P(*troca(cu, cv, ca)), [material], 'pormenor', **props)


def tubos(nome, segmentos, raio, material, n=8):
    m = B.Malha()
    for a, b in segmentos:
        m.tubo(a, b, raio, n, 0, True)
    return B._obj(nome, m.fazer(nome), (0, 0, 0), [material], 'pormenor')


def ret(a0, a1, b0, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def circulo(u, v, r, n=48):
    return [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ---------------------------------------------------------------- materiais

def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexa(h):
    return tuple(_lin(int(h[k:k + 2], 16) / 255) for k in (1, 3, 5))


def _foto(n, ident, co, metros, forca=1.0, sat=0.3, res='2k', cor=None):
    """Variação de cor de uma fotografia de material, à volta de 1 em cada canal, e o relevo dela."""
    t = dict(B.textura(ident, res))
    t['cor'] = cor or t['cor']
    im = bpy.data.images.load(t['cor'], check_existing=True)
    a = np.empty(im.size[0] * im.size[1] * 4, 'f')
    im.pixels.foreach_get(a)
    a = a.reshape(-1, 4)[::11, :3]
    med = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).mean(0)
    q = B._escala(n, co, 1 / metros)
    c = n.no('ShaderNodeVectorMath', {0: n.imagem(t['cor'], q, True), 1: tuple(1 / max(v, 1e-3) for v in med)}, operation='MULTIPLY').outputs[0]
    c = n.no('ShaderNodeHueSaturation', {'Saturation': sat, 'Color': c}).outputs[0]
    c = n.no('ShaderNodeVectorMath', {0: (1 - forca,) * 3, 1: n.vezes(c, forca)}, operation='ADD').outputs[0]
    return c, n.imagem(t['altura'], q)


def _vezes2(n, a, b):
    return n.no('ShaderNodeVectorMath', {0: a, 1: b}, operation='MULTIPLY').outputs[0]


def m_betao_serrado(nome, cor, corte, metros=0.55, forca=0.9, poros=1.0):
    """Betão liso nas faces moldadas e serrado, com a brita à vista, nas faces cortadas (normal segundo x)."""
    m, n, s = B._novo(nome)
    co, r = B._coordenadas(n)
    fa, ha, _ = B._mapeado(n, 'betao-macro', co, 4.0)
    fb, hb, _ = B._mapeado(n, 'betao-micro', co, 1.15)
    f = n.conta('MULTIPLY', fa, fb)
    liso = n.vezes(cor, f)
    fc, hc = _foto(n, 'concrete_floor_01', co, metros, forca, 0.35)
    serr = _vezes2(n, fc, corte)
    nx = n.conta('ABSOLUTE', n.no('ShaderNodeSeparateXYZ', {0: n.no('ShaderNodeNewGeometry').outputs['True Normal']}).outputs[0])
    k = n.conta('GREATER_THAN', nx, 0.98)
    h = n.no('ShaderNodeMix', {0: k, 2: n.conta('MULTIPLY', n.conta('ADD', ha, hb), poros), 3: n.conta('MULTIPLY', hc, 0.0006)}).outputs[0]
    B._principal(n, s, cor, Base_Color=n.mistura(k, liso, serr), Roughness=n.faixa(k, 0, 1, 0.84, 0.66), Normal=B._relevo(n, h), Specular_IOR_Level=0.35)
    return m


def m_projetado(nome, cor, corte):
    """Betão projetado e talochado: grão grosso na face, serrado no corte."""
    m, n, s = B._novo(nome)
    co, r = B._coordenadas(n)
    a = n.ruido(co, 42, 5, 0.62)
    b = n.ruido(co, 5, 3, 0.5)
    f = n.conta('MULTIPLY', n.faixa(a, 0.3, 0.7, 0.88, 1.10), n.faixa(b, 0.3, 0.7, 0.93, 1.06))
    fc, _ = _foto(n, 'concrete_floor_01', co, 0.28, 0.6, 0.3)
    nx = n.conta('ABSOLUTE', n.no('ShaderNodeSeparateXYZ', {0: n.no('ShaderNodeNewGeometry').outputs['True Normal']}).outputs[0])
    k = n.conta('GREATER_THAN', nx, 0.98)
    h = n.conta('MULTIPLY_ADD', a, 0.006, n.conta('MULTIPLY', b, 0.012))
    h = n.conta('MULTIPLY', h, n.faixa(k, 0, 1, 1, 0))
    B._principal(n, s, cor, Base_Color=n.mistura(k, n.vezes(cor, f), _vezes2(n, fc, corte)), Roughness=0.9, Normal=B._relevo(n, h), Specular_IOR_Level=0.25)
    return m


def m_eps(nome, cor=(0.70, 0.725, 0.745)):
    """Isolamento em pérolas soldadas: células de 3 a 5 mm com o bordo mais escuro."""
    m, n, s = B._novo(nome)
    co, r = B._coordenadas(n)
    v = n.no('ShaderNodeTexVoronoi', {'Vector': co, 'Scale': 210.0})
    d = v.outputs['Distance']
    tom = n.no('ShaderNodeSeparateColor', {0: v.outputs['Color']}).outputs[0]
    f = n.conta('MULTIPLY', n.faixa(d, 0.25, 0.75, 1.03, 0.80), n.faixa(tom, 0, 1, 0.94, 1.05))
    h = n.conta('MULTIPLY', d, -0.0016)
    B._principal(n, s, cor, Base_Color=n.vezes(cor, f), Roughness=0.62, Normal=B._relevo(n, h), Specular_IOR_Level=0.35, Subsurface_Weight=0.0)
    return m


def m_gres(nome, cor=(0.52, 0.51, 0.49)):
    """Grés porcelânico cinza claro, mate, com salpicado fino."""
    m, n, s = B._novo(nome)
    co, r = B._coordenadas(n)
    f = 1.0
    c = cor
    for esc, lim, tom in ((150.0, 0.86, (0.23, 0.225, 0.215)), (95.0, 0.90, (0.74, 0.73, 0.70)), (260.0, 0.84, (0.36, 0.34, 0.31))):
        v = n.no('ShaderNodeTexVoronoi', {'Vector': co, 'Scale': esc})
        q = n.no('ShaderNodeSeparateColor', {0: v.outputs['Color']})
        k = n.conta('MULTIPLY', n.conta('GREATER_THAN', q.outputs[0], lim), n.conta('LESS_THAN', v.outputs['Distance'], n.faixa(q.outputs[1], 0, 1, 0.22, 0.46)))
        c = n.mistura(k, c, tom)
    B._principal(n, s, cor, Base_Color=c, Roughness=0.46, Specular_IOR_Level=0.45)
    return m


def m_tinta(nome, cor=(0.80, 0.79, 0.765), forca=1.0):
    return B._tinta(nome, cor, forca)


def m_epoxi(nome, cor=(0.250, 0.254, 0.252)):
    """Epóxi com areia de quartzo semeada: grãos de 0,5 a 1,2 mm cobertos pela resina."""
    m, n, s = B._novo(nome)
    co, r = B._coordenadas(n)
    alt, som = 0.0, 0.0
    tons = None
    for esc, lim in ((700.0, 0.42), (1150.0, 0.38)):
        v = n.no('ShaderNodeTexVoronoi', {'Vector': co, 'Scale': esc})
        q = n.no('ShaderNodeSeparateColor', {0: v.outputs['Color']})
        g = n.conta('MULTIPLY', n.faixa(v.outputs['Distance'], 0.10, 0.55, 1, 0), n.conta('GREATER_THAN', q.outputs[0], lim))
        alt = g if alt == 0.0 else n.conta('MAXIMUM', alt, n.conta('MULTIPLY', g, 0.7))
        tons = n.faixa(q.outputs[1], 0, 1, 0.84, 1.18) if tons is None else tons
    f = n.conta('MULTIPLY', n.faixa(alt, 0, 1, 0.82, 1.16), tons)
    larga = n.no('ShaderNodeSeparateColor', {0: n.imagem(B._mapa('chao'), B._escala(n, co, 1 / 2.4), caixa=False)}).outputs[0]
    f = n.conta('MULTIPLY', f, n.faixa(larga, 0.8, 1.2, 0.94, 1.06))
    B._principal(n, s, cor, Base_Color=n.vezes(cor, f), Roughness=0.40, Normal=B._relevo(n, n.conta('MULTIPLY', alt, 0.00075)), Specular_IOR_Level=0.5)
    return m


_feitos = {}


def mat(nome):
    """Materiais deste ficheiro, criados quando são precisos; os outros vêm de base.py."""
    if nome not in _feitos:
        _feitos[nome] = {
            'laje': lambda: m_betao_serrado('laje', (0.300, 0.298, 0.290), (0.235, 0.232, 0.222)),
            'camada': lambda: m_betao_serrado('camada', (0.400, 0.396, 0.382), (0.385, 0.378, 0.360), 0.40, 0.75, 1.5),
            'projetado': lambda: m_projetado('projetado', (0.430, 0.425, 0.410), (0.400, 0.394, 0.378)),
            'eps': lambda: m_eps('eps'),
            'la': lambda: B._simples('la', (0.80, 0.79, 0.74) if VARIANTE == 'B' else (0.300, 0.250, 0.150), 0.95),   # B: lã mineral branca
            'gres': lambda: m_gres('gres'),
            'gesso': lambda: B._simples('gesso', (0.74, 0.73, 0.70), 0.9),
            'branco': lambda: m_tinta('branco', (0.82, 0.815, 0.795)),
            'rodape': lambda: B._simples('rodape', (0.80, 0.80, 0.79), 0.35),
            'aco': lambda: B._aluminio('aco', (0.46, 0.45, 0.43), 0.38),
            'galvanizado': lambda: B._aluminio('galvanizado', (0.60, 0.61, 0.62), 0.42),
            'epoxi_perto': lambda: m_epoxi('epoxi_perto'),
        }.get(nome, lambda: B.materiais()[nome])()
    return _feitos[nome]


# ---------------------------------------------------------------- corte

X0 = 8.90                    # plano de corte
XC = 9.32                    # onde acaba a laje do canto: deixa ver a saliência em que as lajes pousam
MODULO, FUROS, RAIO = 1.20, (-0.4463, -0.2231, 0.0, 0.2231, 0.4463), 0.0915   # laje alveolar, medida na folha 13
PISO1 = 3.24
Y_LAJE, Y_CAMADA, Y_GRES = 2.91, 3.16, 3.23
CORTE = []                   # (objeto, posição, desvio (z, y), início, fim)
VARIANTE = os.environ.get('POLI_VARIANTE', 'A')   # B (Obra Pombal B): fachada em painel de betão pré-fabricado de 20 cm, lã mineral de 11,5 cm e placa de 1,5 cm
Z_FACHADA_INT, Z_VARANDA = (7.445, 7.645) if VARIANTE == 'B' else (7.40, 7.60)   # onde acaba a laje da casa e onde começa a da varanda


def _move(o, dz=0.0, dy=0.0, a=0.0, b=1.0):
    CORTE.append((o, o.location.copy(), dz, dy, a, b))
    return o


def _perfil_laje(z1, y0=Y_LAJE, largura=MODULO):
    """Contorno e furos de um módulo que acaba em z1 (do lado da fachada). largura: módulo mais curto (a da varanda na variante B)."""
    zc, e = z1 - largura / 2, (largura - MODULO) / 2
    lado = [(0.598 + e, 0.0), (0.598 + e, 0.022), (0.587 + e, 0.040), (0.587 + e, 0.120), (0.578 + e, 0.138), (0.578 + e, 0.198), (0.590 + e, 0.214), (0.590 + e, 0.238), (0.582 + e, 0.250)]
    c = [(zc + a, y0 + b) for a, b in lado] + [(zc - a, y0 + b) for a, b in lado[::-1]]
    return c, [circulo(zc + f, y0 + 0.123, RAIO) for f in FUROS], zc


def _laje(nome, z1, x0, x1=9.594, largura=MODULO):
    c, f, zc = _perfil_laje(z1, largura=largura)
    o = solido(nome, c, f, 'x', x0, x1, mat('laje'), 0.0025)
    # cordões de aço nas nervuras, à face do corte
    seg = [((x0 - 0.0025, Y_LAJE + 0.034, zc + u), (x0 + 0.05, Y_LAJE + 0.034, zc + u)) for u in (-0.548, -0.3347, -0.1116, 0.1116, 0.3347, 0.548)]
    t = tubos(nome + '-cordoes', seg, 0.0055, mat('aco'), 12)
    return [o, t]


def _irregular(x0, x1, y0, y1, amp, semente, passo=0.02):
    """Retângulo em (x, y) com o bordo x0 irregular, como uma camada interrompida à mão."""
    r = np.random.default_rng(semente)
    k = max(3, int((y1 - y0) / passo))
    ys = np.linspace(y0, y1, k)
    d = np.convolve(r.normal(0, 1, k + 6), np.hanning(7) / 3, 'valid') * amp
    return [(x1, y0), (x1, y1)] + [(x0 + float(q), float(y)) for y, q in zip(ys[::-1], d[::-1])]


def cena_corte():
    CORTE.clear()
    xe = 9.594
    # empena ao fundo, com a junta real entre painéis (z = 6,20), as saliências de apoio e a pintura
    for i, (z0, z1) in enumerate(((3.80, 6.19), (6.21, 8.80))):
        B.caixa('empena-%d' % i, (9.6, 9.8), (0.6, 7.0), (z0, z1), 'betao', 'pormenor', 0.005)
        B.caixa('apoio-%d' % i, (9.45, 9.605), (Y_LAJE - 0.15, Y_LAJE), (z0, min(z1, Z_FACHADA_INT)), 'betao', 'pormenor', 0.006)
    B.caixa('junta', (9.606, 9.7), (0.6, 7.0), (6.185, 6.215), 'junta', 'pormenor', 0)
    B.caixa('apoio-varanda', (9.447, 9.605), (Y_LAJE - 0.153, Y_LAJE), (Z_VARANDA, 8.792), mat('branco'), 'pormenor', 0.006)
    B.caixa('pintura-quarto', (9.597, 9.601), (3.245, 7.0), (3.0, 7.33), mat('branco'), 'pormenor', 0)
    B.caixa('pintura-em-baixo', (9.597, 9.601), (0.6, 2.715), (3.0, 7.33), mat('branco'), 'pormenor', 0)
    B.caixa('pintura-varanda', (9.597, 9.601), (3.21, 7.0), (7.60, 8.793), mat('branco'), 'pormenor', 0)
    B.caixa('pintura-varanda-baixo', (9.597, 9.601), (0.6, Y_LAJE), (7.60, 8.793), mat('branco'), 'pormenor', 0)

    # lajes: cortadas todas no mesmo plano, para se lerem à mesma cota; só a do canto, à esquerda, fica recuada para se ver o apoio
    for o in _laje('laje-a', Z_FACHADA_INT, X0) + _laje('laje-b', 6.20, X0) + _laje('laje-c', 5.00, XC):
        _move(o, -0.10, 0.07, 0.0, 0.75)
    for o in _laje('laje-varanda', 8.80, X0, largura=8.80 - Z_VARANDA):
        _move(o, 0.15, 0.07, 0.0, 0.75)

    # camada de betão, com as línguas que enchem as juntas
    x1 = 9.02
    j = [(6.2 + 0.020, Y_CAMADA), (6.2 + 0.020, Y_LAJE + 0.20), (6.2 + 0.011, Y_LAJE + 0.12), (6.2 + 0.011, Y_LAJE + 0.045),
         (6.2 - 0.011, Y_LAJE + 0.045), (6.2 - 0.011, Y_LAJE + 0.12), (6.2 - 0.020, Y_LAJE + 0.20), (6.2 - 0.020, Y_CAMADA)]
    c = [(Z_FACHADA_INT - 0.002, Y_CAMADA + 0.001), (Z_FACHADA_INT - 0.002, Y_GRES), (6.07, Y_GRES), (6.07, Y_CAMADA + 0.001)] + j[::-1]
    _move(solido('camada', c, [], 'x', x1, xe, mat('camada'), 0.0025), -0.10, 0.20, 0.0, 0.80)
    c = [(Z_VARANDA + 0.002, Y_CAMADA + 0.001), (8.798, Y_CAMADA + 0.001), (8.798, 3.205), (Z_VARANDA + 0.002, 3.205)]
    _move(solido('camada-varanda', c, [], 'x', x1, xe, mat('camada'), 0.003), 0.15, 0.19, 0.0, 0.80)
    _move(solido('epoxi', ret(7.65, 8.79, 3.2055, 3.210), [], 'x', 9.17, xe, mat('epoxi_perto'), 0.001), 0.15, 0.27, 0.0, 0.85)

    # grés 60 x 60, com a fiada a começar na empena
    xs, zs = [9.17, 9.6 - 0.0], [7.315, 6.715, 6.26]
    for i in range(len(zs) - 1):
        _move(B.caixa('gres-%d' % i, (xs[0], xe), (Y_GRES + 0.001, PISO1), (zs[i + 1] + 0.001, zs[i] - 0.001), mat('gres'), 'pormenor', 0.0008), -0.10, 0.32, 0.0, 0.85)
    _move(B.caixa('gres-junta', (xs[0] + 0.004, xe), (Y_GRES + 0.0005, PISO1 - 0.0012), (6.264, 7.313), 'interior', 'pormenor', 0), -0.10, 0.32, 0.0, 0.85)
    _move(B.caixa('rodape-empena', (9.583, 9.597), (PISO1, PISO1 + 0.10), (6.32, 7.301), mat('rodape'), 'pormenor', 0.003), -0.10, 0.32, 0.0, 0.85)

    if VARIANTE == 'B':
        _fachada_b(xe)
    else:
        _fachada_a(xe)

    # teto falso: placa, perfis e varões
    m = B.Malha()
    for z in (7.13, 6.63, 6.13, 5.63, 5.13):
        xa = X0 + 0.06 if z > 5.0 else XC - 0.06
        m.caixa(xa, xe, 2.7155, 2.7165, z - 0.030, z + 0.030)
        for a in (-0.030, 0.029):
            m.caixa(xa, xe, 2.7155, 2.7425, z + a, z + a + 0.001)
    _move(B._obj('perfis-teto', m.fazer('perfis'), (0, 0, 0), [mat('galvanizado')], 'pormenor'), -0.28, -0.13, 0.0, 0.95)
    seg = [((xa, 2.72, z), (xa, 2.908, z)) for z, xa in ((7.13, 9.25), (6.63, 9.25), (6.13, 9.38), (5.63, 9.38))]
    _move(tubos('varoes', seg, 0.002, mat('aco'), 6), -0.28, -0.13, 0.0, 0.95)
    for i, (z0, z1, xa) in enumerate(((6.12, 7.313, X0 + 0.02), (4.92, 6.118, X0 + 0.02), (3.7, 4.918, XC - 0.10))):
        _move(B.caixa('teto-%d' % i, (xa, xe), (2.700, 2.715), (z0, z1), mat('gesso'), 'pormenor', 0.0015), -0.28, -0.13, 0.0, 0.95)
        _move(B.caixa('teto-tinta-%d' % i, (xa, xe), (2.6992, 2.700), (z0, z1), mat('branco'), 'pormenor', 0), -0.28, -0.13, 0.0, 0.95)

    # varanda: pintura por baixo, poste e rede
    _move(B.caixa('teto-varanda', (9.20, 9.44), (Y_LAJE - 0.003, Y_LAJE - 0.0003), (7.65, 8.74), mat('branco'), 'pormenor', 0), 0.15, 0.07, 0.0, 0.75)
    _move(B.caixa('poste', (9.5675, 9.6325), (0.6, 7.0), (8.8, 8.865), 'alu', 'pormenor', 0.003), 0.21, 0.0, 0.0, 0.9)
    for q, y in enumerate((2.91, -0.33)):
        me = B._rede(1.0, 1.5, 0.03, [0.5]).fazer('rede', 2)
        _move(B._obj('rede-%d' % q, me, P(9.10, y + 0.75, 8.88), ['rede', 'alu'], 'pormenor'), 0.21, 0.0, 0.0, 0.9)


def _fachada_a(xe):
    """Fachada da apresentação A, de fora para dentro: acabamento, betão, malha, isolamento, malha, betão, forra com lã de rocha, placa."""
    n = 40
    amp, passo = 0.008, 0.075
    onda = []
    x = X0
    while x < xe:
        for d, a in ((0.0, 0), (0.020, 0), (0.0375, 1), (0.0575, 1)):
            if x + d < xe:
                onda.append((x + d, a * amp))
        x += passo
    c = [(a, 7.600 - b) for a, b in onda] + [(xe, 7.600)] + [(xe, 7.400)] + [(a, 7.400 + b) for a, b in onda[::-1]]
    solido('isolamento', c, [], 'y', 0.6, 7.0, mat('eps'), 0.0008)
    H = ((3.232, 7.0, 0.38), (0.6, 2.905, -0.12))
    for q, (y0, y1, dy) in enumerate(H):
        fora0 = 3.212 if q == 0 else y0
        seg = []
        for zm in (7.617,):
            seg += [((X0 + 0.004 + k * 0.065, fora0 + 0.006, zm), (X0 + 0.004 + k * 0.065, y1 - 0.006, zm)) for k in range(11)]
            k0, k1 = math.ceil((fora0 + 0.01) / 0.075), int((y1 - 0.01) / 0.075)
            seg += [((X0 - 0.010, k * 0.075, zm + 0.003), (9.59, k * 0.075, zm + 0.003)) for k in range(k0, k1 + 1)]
        _move(tubos('malha-fora-%d' % q, seg, 0.0017, mat('aco'), 6), 0.055, 0.0, 0.25, 1.0)
        seg = [((X0 - 0.010, k * 0.075, 7.380), (X0 + 0.05, k * 0.075, 7.380)) for k in range(math.ceil((y0 + 0.02) / 0.075), int((y1 - 0.02) / 0.075) + 1)]
        _move(tubos('malha-dentro-%d' % q, seg, 0.0017, mat('aco'), 6), -0.09, dy, 0.0, 0.9)
        _move(solido('betao-fora-%d' % q, _irregular(9.14, xe, fora0, y1, 0.006, 3 + q), [], 'z', 7.602, 7.640, mat('projetado'), 0.001), 0.12, dy, 0.0, 0.95)
        _move(solido('acabamento-%d' % q, _irregular(9.32, xe, fora0, y1, 0.0025, 9 + q), [], 'z', 7.6403, 7.645, mat('branco'), 0.0006), 0.21, dy, 0.0, 1.0)
        _move(solido('betao-dentro-%d' % q, ret(X0, xe, y0, y1), [], 'z', 7.360, 7.398, mat('projetado'), 0.001), -0.09, dy, 0.0, 0.9)
        # forro: calha e montantes de chapa, 30 mm
        m = B.Malha()
        yb = y0 + 0.012 if q == 0 else y1 - 0.0
        s = 1 if q == 0 else -1
        m.caixa(X0 + 0.01, xe, *sorted((yb, yb + s * 0.0012)), 7.3305, 7.3595)
        for z in (7.3305, 7.3583):
            m.caixa(X0 + 0.01, xe, *sorted((yb, yb + s * 0.028)), z, z + 0.0012)
        for xm in (X0 + 0.06, X0 + 0.66):
            m.caixa(xm, xm + 0.0012, y0 + 0.014, y1 - 0.004, 7.3315, 7.3585)
            for z in (7.3315, 7.3575):
                m.caixa(xm, xm + 0.036, y0 + 0.014, y1 - 0.004, z, z + 0.001)
        _move(B._obj('forro-%d' % q, m.fazer('forro'), (0, 0, 0), [mat('galvanizado')], 'pormenor'), -0.17, dy, 0.0, 0.95)
        # lã de rocha entre os montantes, em toda a altura da forra
        _move(B.caixa('la-%d' % q, (X0 + 0.002, xe), (y0 + 0.014, y1 - 0.004), (7.3322, 7.3570), mat('la'), 'pormenor', 0.0012), -0.17, dy, 0.0, 0.95)
        _move(B.caixa('placa-%d' % q, (X0, xe), (3.246, 7.0) if q == 0 else (y0, y1), (7.315, 7.330), mat('gesso'), 'pormenor', 0.0015), -0.26, dy, 0.0, 1.0)
        _move(B.caixa('pintura-placa-%d' % q, (X0 + 0.0, xe), (3.246, 7.0) if q == 0 else (y0, 2.70), (7.3142, 7.3150), mat('branco'), 'pormenor', 0), -0.26, dy, 0.0, 1.0)
    _move(B.caixa('rodape-fachada', (X0 + 0.12, 9.583), (PISO1 + 0.002, PISO1 + 0.10), (7.300, 7.314), mat('rodape'), 'pormenor', 0.003), -0.26, 0.38, 0.0, 1.0)


def _fachada_b(xe):
    """Fachada da Obra Pombal B: painel de betão pré-fabricado de 20 cm (face exterior no mesmo sítio), junta horizontal ao nível do
    pavimento da varanda, forra pelo interior com montantes de chapa de 48 mm, lã mineral de 11,5 cm até ao painel e placa de gesso de 1,5 cm."""
    ZP0, ZP1 = Z_FACHADA_INT, Z_FACHADA_INT + 0.20
    for q, (y0, y1, dy) in enumerate(((3.222, 7.0, 0.38), (0.6, 3.208, -0.12))):
        _move(solido('painel-%d' % q, ret(X0, xe, y0, y1), [], 'z', ZP0, ZP1, mat('laje'), 0.002), 0.12, dy, 0.0, 0.95)
    _move(B.caixa('junta-painel', (X0 + 0.012, xe), (3.208, 3.222), (ZP0 + 0.001, ZP1 - 0.001), 'junta', 'pormenor', 0), 0.12, 0.0, 0.0, 0.95)
    H = ((3.232, 7.0, 0.38), (0.6, 2.905, -0.12))
    for q, (y0, y1, dy) in enumerate(H):
        m = B.Malha()
        yb = y0 + 0.012 if q == 0 else y1 - 0.0
        s = 1 if q == 0 else -1
        m.caixa(X0 + 0.01, xe, *sorted((yb, yb + s * 0.0012)), 7.3305, 7.3775)
        for z in (7.3305, 7.3763):
            m.caixa(X0 + 0.01, xe, *sorted((yb, yb + s * 0.046)), z, z + 0.0012)
        for xm in (X0 + 0.06, X0 + 0.66):
            m.caixa(xm, xm + 0.0012, y0 + 0.014, y1 - 0.004, 7.3315, 7.3765)
            for z in (7.3315, 7.3755):
                m.caixa(xm, xm + 0.048, y0 + 0.014, y1 - 0.004, z, z + 0.001)
        _move(B._obj('forro-%d' % q, m.fazer('forro'), (0, 0, 0), [mat('galvanizado')], 'pormenor'), -0.17, dy, 0.0, 0.95)
        _move(B.caixa('la-%d' % q, (X0 + 0.002, xe), (y0 + 0.014, y1 - 0.004), (7.3322, ZP0 - 0.0015), mat('la'), 'pormenor', 0.0012), -0.17, dy, 0.0, 0.95)
        _move(B.caixa('placa-%d' % q, (X0, xe), (3.246, 7.0) if q == 0 else (y0, y1), (7.315, 7.330), mat('gesso'), 'pormenor', 0.0015), -0.26, dy, 0.0, 1.0)
        _move(B.caixa('pintura-placa-%d' % q, (X0 + 0.0, xe), (3.246, 7.0) if q == 0 else (y0, 2.70), (7.3142, 7.3150), mat('branco'), 'pormenor', 0), -0.26, dy, 0.0, 1.0)
    _move(B.caixa('rodape-fachada', (X0 + 0.12, 9.583), (PISO1 + 0.002, PISO1 + 0.10), (7.300, 7.314), mat('rodape'), 'pormenor', 0.003), -0.26, 0.38, 0.0, 1.0)


def estado_corte(t):
    for o, p, dz, dy, a, b in CORTE:
        s = suave((t - a) / (b - a))
        o.location = p + Vector((0, -dz * s, dy * s))


def _cor_calma(sat=0.45, val=1.1):
    """Relva, árvores e fundo menos saturados: ao lado do betão, o verde puxava o olhar para fora do corte."""
    vistos = set()
    for o in bpy.context.scene.objects:
        if o.get('grupo') != 'terreno' and not o.name.startswith(('relva', 'arvore', 'mato', 'serra')):
            continue
        for q in o.material_slots:
            if q.material and q.material.node_tree and q.material.name not in vistos:
                vistos.add(q.material.name)
                t = q.material.node_tree
                for b in [n for n in t.nodes if n.type.startswith('BSDF_')]:
                    e = b.inputs.get('Base Color') or b.inputs.get('Color')
                    if e is None:
                        continue
                    h = t.nodes.new('ShaderNodeHueSaturation')
                    h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = sat, val
                    if e.is_linked:
                        t.links.new(e.links[0].from_socket, h.inputs['Color'])
                    else:
                        h.inputs['Color'].default_value = e.default_value
                    t.links.new(h.outputs[0], e)


def montar_corte(vertical=False):
    cena_corte()
    B.luz('tarde', azimute=-50, elevacao=31, exposicao=0.30)
    B.terreno(relva=False)
    _cor_calma()
    B.camara(P(3.10, 4.32, 9.52), P(9.0, 3.10, 7.20), 55, vertical=True, foco=Vector(P(8.95, 3.2, 7.2)), abertura=5.6)
    bpy.context.scene.camera.data.shift_x = -0.05          # mostra mais do apoio, à esquerda, e menos do terreno


# ---------------------------------------------------------------- plantas

ALTURA = 1.25                # altura a que as paredes são cortadas
AFASTADO, SUBIDA = 11.15, 0.55
PISOS = {}
CORES = {'T1': '#a3c5ba', 'T2': '#dfb48c'}      # turquesa e laranja do design system, diluídos em papel


def _cor_casa(tipo):
    return hexa(CORES[tipo])


def m_chao_planta(nome, cor):
    m, n, s = B._novo(nome)
    co = n.no('ShaderNodeTexCoord').outputs['Object']
    f, h, _ = B._mapeado(n, 'betao-macro', co, 4.0)
    f = n.conta('MULTIPLY_ADD', n.conta('SUBTRACT', f, 1.0), 1.1, 1.0)
    B._principal(n, s, cor, Base_Color=n.vezes(cor, f), Roughness=0.8, Specular_IOR_Level=0.3)
    return m


def _mats_planta():
    if 'pl-betao' in _feitos:
        return
    _feitos['pl-betao'] = B._simples('pl-betao', (0.40, 0.396, 0.382), 0.85)
    _feitos['pl-corte'] = B._simples('pl-corte', hexa('#4c4b4b'), 0.9)
    _feitos['pl-branco'] = B._simples('pl-branco', (0.78, 0.775, 0.755), 0.9)
    _feitos['pl-corte-leve'] = B._simples('pl-corte-leve', hexa('#8e8a84'), 0.9)
    _feitos['pl-comum'] = m_chao_planta('pl-comum', (0.60, 0.592, 0.570))
    _feitos['pl-chao'] = m_chao_planta('pl-chao', (0.46, 0.455, 0.440))
    _feitos['pl-escuro'] = B._simples('pl-escuro', (0.12, 0.118, 0.115), 0.9)
    _feitos['pl-mesa'] = B._simples('pl-mesa', hexa('#e9e6e1'), 0.95)
    for t in ('T1', 'T2'):
        _feitos['pl-' + t] = m_chao_planta('pl-' + t, _cor_casa(t))
        _feitos['pl-varanda-' + t] = m_chao_planta('pl-varanda-' + t, _cor_casa(t))
    m, n, s = B._novo('pl-rede')
    a = n.no('ShaderNodeBsdfPrincipled', {'Base Color': (0.66, 0.67, 0.68), 'Metallic': 1.0, 'Roughness': 0.45})
    x = n.no('ShaderNodeMixShader', {0: 0.42, 1: n.no('ShaderNodeBsdfTransparent').outputs[0], 2: a.outputs[0]})
    n.t.links.new(x.outputs[0], s.inputs[0])
    _feitos['pl-rede'] = m


def _menos(seg, cortes):
    """Troços de um segmento depois de tirar os vãos."""
    r = [tuple(seg)]
    for a, b in cortes:
        r = [q for u, v in r for q in ((u, min(v, a)), (max(u, b), v)) if q[1] - q[0] > 0.004 and q[0] >= u and q[1] <= v]
    return r


def _sem_sobrepor(rets):
    """Os mesmos retângulos ((x0, x1), (z0, z1)) sem partes repetidas: duas faces no mesmo sítio saem pretas no traçado."""
    r = []
    for x, z in rets:
        novos = [(x[0], x[1], z[0], z[1])]
        for a, b, c, d in list(r):
            q = []
            for x0, x1, z0, z1 in novos:
                if x0 >= b or x1 <= a or z0 >= d or z1 <= c:
                    q.append((x0, x1, z0, z1))
                    continue
                m0, m1 = max(x0, a), min(x1, b)
                q += [v for v in ((x0, a, z0, z1), (b, x1, z0, z1), (m0, m1, z0, c), (m0, m1, d, z1)) if v[1] - v[0] > 0.002 and v[3] - v[2] > 0.002]
            novos = q
        r += novos
    return [((a, b), (c, d)) for a, b, c, d in r]


def piso_planta(n):
    """Um piso aberto por cima, com o pavimento em y = 0, preso a um objeto vazio que o desloca."""
    _mats_planta()
    g = B.geometria()
    D, N = g['dados'], g['niveis']
    pai = bpy.data.objects.new('piso-%d' % n, None)
    bpy.context.scene.collection.objects.link(pai)
    PISOS[n] = pai
    H, fundo = ALTURA, -N['laje']
    nu, zi, ze, zb = D['nucleo'], D['interior']['faceInt'], D['interior']['z'], D['pegada']['z']

    def peca(nome, malha, mats):
        o = B._obj(nome, malha.fazer(nome, len(mats)), (0, 0, 0), [mat(m) if isinstance(m, str) and m.startswith('pl-') else m for m in mats], 'planta', pai)
        return o

    def parede(m, x, z, y0=0.0, y1=H):
        m.caixa(x[0], x[1], y0, y1 - 0.004, z[0], z[1], 0)
        m.caixa(x[0], x[1], y1 - 0.004, y1, z[0], z[1], 0, 1)

    # lajes: interior e varandas à parte, com a caixa do elevador e o poço da escada abertos
    e, i = nu['elevador']['int'], nu['escada']['int']
    lx = nu['escada']['lancos'][0]
    x0l, x1l = lx[0][0], lx[1][0]
    furos = [ret(e[0][0], e[1][0], e[0][1], e[2][1])]
    if n:
        furos.append([(x0l, i[0][1]), (i[1][0], i[0][1]), (i[1][0], i[2][1]), (x1l, i[2][1]), (x1l, 0.0), (x0l, 0.0)])
    laje = solido('laje', ret(-9.6, 9.6, -7.60, 7.60), furos, 'y', fundo, 0.0, mat('pl-chao'), 0.002)
    laje.parent = pai
    m = B.Malha()
    for s in (-1, 1):
        m.caixa(-9.6, 9.6, fundo, -0.03, *sorted((s * 7.602, s * zb)), 0.004)
    peca('varandas', m, ['pl-chao'])
    m = B.Malha()
    m.caixa(e[0][0], e[1][0], *((-1.9, -1.88) if n else (-0.366, -0.36)), e[0][1], e[2][1])
    peca('poco', m, ['pl-escuro'])

    # estrutura: empenas em painéis, parede central, núcleo
    m = B.Malha()
    J = D['empenas']['juntas']
    for s in (-1, 1):
        for a, b in zip(J, J[1:]):
            parede(m, sorted((s * 9.6, s * 9.8)), (a + (0 if a == J[0] else 0.012), b - (0 if b == J[-1] else 0.012)), fundo - 0.04)
    cx = D['central']['x']
    for s in (-1, 1):
        parede(m, cx, sorted((s * 1.4, s * zb)), 0)
    E, I = nu['elevador']['ext'], nu['escada']['ext']
    for (a, b), (c, d), furo in (((E[0][0], e[0][0]), (-1.4, 1.4), []), ((e[1][0], E[1][0]), (-1.4, 1.4), [nu['elevador']['porta']]),
                                 ((I[0][0], i[0][0]), (-1.4, 1.4), [nu['escada']['porta']]), ((i[1][0], I[1][0]), (-1.4, 1.4), [])):
        for z in _menos((c, d), furo):
            parede(m, (a, b), z)
    for a, b in ((e[0][0], e[1][0]), (i[0][0], i[1][0])):
        parede(m, (a, b), (-1.4, -1.2))
        parede(m, (a, b), (1.2, 1.4))
    peca('estrutura', m, ['pl-betao', 'pl-corte'])
    # paredes por baixo do pavimento, à vista pelos poços
    if n:
        m = B.Malha()
        for x0, x1 in ((e[0][0], e[1][0]), (i[0][0], i[1][0])):
            for a, b, c, d in ((x0 - 0.05, x0, -1.25, 1.25), (x1, x1 + 0.05, -1.25, 1.25), (x0 - 0.05, x1 + 0.05, -1.25, -1.2), (x0 - 0.05, x1 + 0.05, 1.2, 1.25)):
                m.caixa(a, b, -2.4, fundo, c, d)
        m.caixa(i[0][0], i[1][0], -2.42, -2.4, -1.2, 1.2)
        peca('paredes-poco', m, ['pl-betao'])

    # escada: o lanço da frente sobe para +x; o de trás chega do piso de baixo
    m = B.Malha()
    k, esp = 8, N['pp'] / 18
    passo = (x1l - x0l) / k
    for q in range(k):
        y = (q + 1) * esp
        topo = min(y, H - 0.002)
        m.caixa(x0l + q * passo, x0l + (q + 1) * passo, 0.0, topo, 0.10, i[2][1], 0.004)
    if n:
        for q in range(k):
            y = -(q + 1) * esp
            m.caixa(x0l + q * passo, x0l + (q + 1) * passo, y - 0.22, y, i[0][1], -0.10, 0.004)
        m.caixa(x1l, i[1][0], -9 * esp - 0.2, -9 * esp, i[0][1], i[2][1], 0.004)
    peca('escada', m, ['pl-chao'])

    # patamar e divisórias
    m = B.Malha()
    portas = {s: [tuple(p['x']) for p in nu['portas'] if p['z'] * s > 0] for s in (-1, 1)}
    if n == 0:
        portas[1] = [portas[1][0] if portas[1][0][0] < -2 else portas[1][1], (cx[1], -0.1)]
    for s in (-1, 1):
        for x in _menos((-2.9, -0.1), portas[s]):
            parede(m, x, sorted((s * 1.19, s * 1.4)))
    divisorias = []
    for c in g['caixas']:
        if c['grupo'] != 'interior' or c['f'] != n:
            continue
        if min(c['x'][1] - c['x'][0], c['z'][1] - c['z'][0]) < 0.05:
            continue                                  # placa de 3 cm que fecharia o nicho do duche
        if c['id'] == 'parede-atrio':
            pe = D['piso0']['fracaoFrenteDireita']['portaEntrada']
            for z in _menos(c['z'], [(pe['c'][1] - pe['l'] / 2, pe['c'][1] + pe['l'] / 2)]):
                divisorias.append((c['x'], z))
        else:
            divisorias.append((c['x'], c['z']))
    for x, z in _sem_sobrepor(divisorias):
        parede(m, x, z)
    # fachadas da frente e de trás, com os vãos
    vidro, alu = B.Malha(), B.Malha()
    for s, lado in ((1, 'frente'), (-1, 'tras')):
        vaos = [c for c in g['caixas'] if c['papel'] == 'janela' and c['f'] == n and (c['z'][0] > 0) == (s > 0)]
        for x in _menos((-9.6, 9.6), [tuple(cx)] + [tuple(v['x']) for v in vaos]):
            parede(m, x, sorted((s * zi, s * ze)))
        for v in vaos:
            a, b = v['x']
            z = sorted((s * (ze - 0.068), s * (ze - 0.018)))
            for u0, u1 in ((a, a + 0.07), (b - 0.07, b)):
                alu.caixa(u0, u1, 0.0, H, *z, 0.002)
            alu.caixa(a, b, 0.0, 0.07, *z, 0.002)
            vidro.caixa(a + 0.07, b - 0.07, 0.07, H, s * (ze - 0.045) - 0.003, s * (ze - 0.045) + 0.003)
    peca('divisorias', m, ['pl-branco', 'pl-corte-leve'])
    peca('caixilhos', alu, [B.materiais()['alu']])
    peca('vidros', vidro, [B.materiais()['vidro']])

    # postes e rede
    m, r = B.Malha(), B.Malha()
    zp = D['pilaretes']['z']
    for s in (-1, 1):
        for x in D['pilaretes']['x']:
            if n == 0 and s > 0 and any(abs(x - q) < 0.01 for q in D['piso0']['postesInterrompidos']):
                continue
            m.caixa(x - 0.0325, x + 0.0325, -0.34, H, s * zp - 0.0325, s * zp + 0.0325, 0.003)
    for c in g['caixas']:
        if c['papel'] == 'rede' and c['f'] == n and c['y'][0] < (n + 1) * N['pp'] - 1:
            y = [v - n * N['pp'] for v in c['y']]
            r.caixa(*c['x'], max(y[0], fundo - 0.03), y[1] - 0.03, *c['z'])
            m.caixa(*c['x'], y[1] - 0.03, y[1], *c['z'], 0.002)
    peca('postes', m, [B.materiais()['alu']])
    peca('rede', r, ['pl-rede'])

    if n == 0:
        m = B.Malha()
        q = D['piso0']
        a = q['patamar']['p']
        m.caixa(a[0][0], a[1][0], -0.37, q['patamar']['y'], a[0][1], a[2][1], 0.004)
        a = q['degrau']['p']
        m.caixa(a[0][0], a[1][0], -0.37, q['degrau']['y'], a[0][1], a[2][1], 0.004)
        a, y = q['rampa']['p'], q['rampa']['y']
        v = [(a[0][0], -0.372), (a[1][0], -0.372), (a[1][0], y[1] + 0.004), (a[0][0], y[0])]
        m._junta([(x, h, z) for z in (a[0][1], a[2][1]) for x, h in v], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 0)
        peca('entrada', m, ['pl-chao'])

    # chão das casas: a cor entra no fim; as partes comuns ficam em betão claro
    casas = []
    for f in D['fracoes']:
        c, tipo, v = f['contorno'], f['tipo'], f['varanda']
        if n == 0 and f['id'] == 'T2-frente':
            q = D['piso0']['fracaoFrenteDireita']
            c, tipo, v = q['contorno'], 'T1', q['varanda']
        o = solido('casa-' + f['id'], c, [], 'y', 0.0005, 0.004, mat('pl-chao'), 0.0002)
        w = solido('casa-varanda-' + f['id'], v, [], 'y', -0.0295, -0.026, mat('pl-chao'), 0.0002)
        for q in (o, w):
            q.parent, q['tipo'] = pai, tipo
            casas.append(q)
    m = B.Malha()
    m.caixa(-2.9, -0.1, 0.0005, 0.004, -1.19, 1.19)
    m.caixa(i[0][0], x0l, 0.0005, 0.004, i[0][1], i[2][1])
    if n == 0:
        m.caixa(x0l, i[1][0], 0.0005, 0.004, i[0][1], i[2][1])
        m.caixa(-1.4, 1.415, 0.0005, 0.004, 1.4, zi)
        m.caixa(-1.4, -0.1, 0.0005, 0.004, 1.19, 1.4)
        m.caixa(-0.65, 0.55, 0.0005, 0.004, zi, ze)
        m.caixa(-1.4, 1.5375, -0.0295, -0.026, ze, zb)
    peca('comum', m, ['pl-comum'])
    pai['casas'] = [o.name for o in casas]
    return pai


def estado_plantas(t, cor=0, vertical=False):
    """t: 0 com o piso tipo em cima do piso 0, 1 com os dois lado a lado. cor: 0 sem cor, 1 com os T1, 2 com os T1 e os T2."""
    s = suave(t)
    a = AFASTADO * s
    y = 3.24 * (1 - suave((t - 0.35) / 0.65)) + SUBIDA * math.sin(math.pi * min(1, t * 1.15)) ** 2 * (t < 0.87)
    if vertical:
        PISOS[1].location, PISOS[0].location = P(0, 0, -9.75), P(0, 0, 9.35)
    else:
        PISOS[1].location, PISOS[0].location = P(-a, y, -0.4 * s), P(a, 0, -0.4 * s)
    mesa = bpy.data.objects['mesa']
    mesa.location.x, mesa.location.y = PISOS[1].location.x, PISOS[1].location.y
    for p in PISOS.values():
        for nome in p['casas']:
            o = bpy.data.objects[nome]
            acesa = cor >= (1 if o['tipo'] == 'T1' else 2)
            v = 'pl-varanda-' if 'varanda' in nome else 'pl-'
            o.material_slots[0].material = mat(v + o['tipo'] if acesa else 'pl-chao')


def montar_plantas(vertical=False):
    PISOS.clear()
    for n in (1, 0):
        piso_planta(n)
    # a mesa tem um rasgo por baixo dos poços do piso tipo, para se ver a escada que chega do piso de baixo; como é lisa, anda com ele
    rasgos = [ret(a, b, -1.27, 1.27) for a, b in ((-5.17, -3.03), (0.03, 5.17))]
    solido('mesa', ret(-300, 300, -300, 300), rasgos, 'y', -0.40, -0.372, mat('pl-mesa'), 0.0005)
    B.luz('tarde', azimute=-32, elevacao=52, exposicao=0.05)
    if vertical:
        B.camara(P(0, 118, 33), P(0, 0, 0.6), 100, vertical=False)
    else:
        B.camara(P(0, 112, 33), P(0, 0, 0.35), 91, vertical=False)


# ---------------------------------------------------------------- materiais do exterior

# Cada painel é uma imagem quadrada do edifício verdadeiro, vista de perto. luz: azimute, elevação e exposição.
PAINEIS = {
    'betao': dict(cam=((11.45, 1.70, 7.05), (9.80, 1.55, 6.30), 35), luz=(17, 34, 0.95)),
    'reboco': dict(cam=((5.30, 4.86, 8.62), (5.76, 4.78, 7.645), 34), luz=(54, 24, 0.55)),
    'aluminio': dict(cam=((6.02, 4.66, 9.62), (6.62, 4.10, 8.86), 42), foco=(6.60, 4.24, 8.88), abertura=5.6, luz=(30, 40, 0.35)),
    'caixilho': dict(cam=((4.62, 4.12, 8.60), (4.36, 3.56, 7.64), 42), foco=(4.55, 3.40, 7.64), abertura=8, luz=(34, 38, 0.35)),
    'epoxi': dict(cam=((5.72, 3.66, 8.60), (5.18, 3.24, 8.14), 44), foco=(5.30, 3.24, 8.22), abertura=5.6, luz=(24, 28, 0.45)),
}


def _foto_betao():
    """Fotografia de betão moldado sem o remendo e a mancha que se notariam repetidos: tapados com outra zona da mesma fotografia."""
    p = os.path.join(B.ATIVOS, 'gerados', 'betao-perto.png')
    if not _existe(p):
        from PIL import Image, ImageDraw, ImageFilter
        im = Image.open(B.textura('Concrete046', '2k')['cor']).convert('L')
        n = im.size[0]
        for (x0, y0, x1, y1), (dx, dy) in (((-0.05, 0.13, 0.33, 0.34), (0.45, 0.42)), ((0.46, -0.05, 0.74, 0.30), (-0.40, 0.55))):
            m = Image.new('L', im.size, 0)
            ImageDraw.Draw(m).rectangle([v * n for v in (x0, y0, x1, y1)], fill=255)
            im.paste(Image.fromarray(np.roll(np.asarray(im), (-int(dy * n), -int(dx * n)), (0, 1))), (0, 0), m.filter(ImageFilter.GaussianBlur(n * 0.018)))
        a = np.asarray(im, 'f')
        larga = np.asarray(im.filter(ImageFilter.GaussianBlur(n * 0.06)), 'f')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        Image.fromarray(np.clip(a / (0.65 * larga + 0.35 * larga.mean()) * larga.mean(), 0, 255).astype(np.uint8)).save(p)
    return p


def m_betao_perto(nome, cor=(0.250, 0.250, 0.245)):
    """Betão moldado em fábrica visto de perto: tom e poros de uma fotografia de betão, sem a cor dela."""
    m, n, s = B._novo(nome)
    co, r = B._coordenadas(n)
    fc, h = _foto(n, 'Concrete046', co, 1.45, 0.75, 0.0, cor=_foto_betao())
    fa, ha, ri = B._mapeado(n, 'betao-macro', co, 4.0)
    fb, hb, _ = B._mapeado(n, 'betao-micro', co, 1.3)
    f = n.conta('MULTIPLY', n.conta('MULTIPLY', fa, fb), n.faixa(r, 0, 1, 0.95, 1.05))
    c = n.vezes(_vezes2(n, fc, cor), f)
    alt = n.conta('ADD', n.conta('MULTIPLY', h, 0.0035), n.conta('MULTIPLY', n.conta('ADD', ha, hb), 0.8))
    B._principal(n, s, cor, Base_Color=c, Roughness=0.78, Normal=B._relevo(n, alt), Specular_IOR_Level=0.38)
    return m


def montar_materiais():
    _feitos['betao_perto'] = m_betao_perto('betao_perto')
    ed = B.carregar_edificio()
    B.luz('tarde')
    B.terreno(relva=False)
    for o in B.pecas(ed, parte='empena', lado=1):
        B.pintar(o, mat('betao_perto'))
    for o in B.pecas(ed, grupo='fachada', prefixo='fachada-'):
        B.pintar(o, B._tinta('branco_perto', (0.80, 0.795, 0.780), 2.4, metros=1.5))
    for o in B.pecas(ed, parte='chao-varanda'):
        B.pintar(o, mat('epoxi_perto'))
    return ed


def ver_painel(nome):
    q = PAINEIS[nome]
    B.luz('tarde', azimute=q['luz'][0], elevacao=q['luz'][1], exposicao=q['luz'][2])
    f = q.get('foco')
    return B.camara(P(*q['cam'][0]), P(*q['cam'][1]), q['cam'][2], vertical=False, foco=Vector(P(*f)) if f else None, abertura=q.get('abertura', 8))


MEIO = 8                     # intervalo entre painéis, em pontos, com 1920 de largura


def mosaico(pasta, destino, vertical=False):
    """Junta os cinco painéis: ao largo, o betão à esquerda a toda a altura e os outros em duas colunas; ao alto, o betão em cima."""
    from PIL import Image
    W, H = VERTICAL if vertical else (1920, 1080)
    paineis = {k: Image.open(os.path.join(pasta, k + '.png')).convert('RGB') for k in PAINEIS}
    e = 1.5 if not vertical and paineis['betao'].size[0] >= 1.5 * H else 1        # com painéis grandes, a imagem sai a 2880 x 1620
    im = Image.new('RGB', (round(W * e), round(H * e)), (255, 255, 255))
    for nome, q in celulas(W, H, vertical).items():
        x, y, w, h = (round(v * e) for v in q)
        q = paineis[nome]
        x0, y0, x1, y1 = recorte(w, h, q.size[0])
        im.paste(q.crop((round(x0), round(y0), round(x1), round(y1))).resize((w, h), Image.LANCZOS), (x, y))
    im.save(destino)


def celulas(W, H, vertical):
    g = MEIO
    if vertical:
        h0 = 398
        w, h = (W - g) // 2, (H - h0 - 2 * g) // 2
        return {'betao': (0, 0, W, h0), 'reboco': (0, h0 + g, w, h), 'aluminio': (w + g, h0 + g, w, h),
                'epoxi': (0, h0 + 2 * g + h, w, h), 'caixilho': (w + g, h0 + 2 * g + h, w, h)}
    w = (W - 2 * g) // 3
    h = (H - g) // 2
    return {'betao': (0, 0, w, H), 'reboco': (w + g, 0, w, h), 'aluminio': (2 * (w + g), 0, W - 2 * (w + g), h),
            'epoxi': (w + g, h + g, w, h), 'caixilho': (2 * (w + g), h + g, W - 2 * (w + g), h)}


def recorte(w, h, lado):
    """Maior retângulo w:h ao centro de um quadrado."""
    k = lado / max(w, h)
    return (lado - w * k) / 2, (lado - h * k) / 2, (lado + w * k) / 2, (lado + h * k) / 2


# ---------------------------------------------------------------- capítulos

def _seq_corte():
    k = ESTADOS['corte'] - 1
    abre = [(q, q, 0.0) for q in range(k + 1)]
    return [abre[0]] * 14 + abre + [abre[-1]] * 30 + abre[-2::-1] + [abre[0]] * 10


def _seq_plantas():
    k = ESTADOS['plantas'] - 3
    anda = [(q, q, 0.0) for q in range(k + 1)]
    entra = lambda a: [(a, a + 1, suave((q + 1) / 13)) for q in range(12)] + [(a + 1, a + 1, 0.0)]
    return [anda[0]] * 14 + anda + [anda[-1]] * 8 + entra(k) + [(k + 1, k + 1, 0.0)] * 9 + entra(k + 1) + [(k + 2, k + 2, 0.0)] * 9


ESTADOS = {'corte': 38, 'plantas': 42, 'materiais-exterior': len(PAINEIS)}
CAPITULOS = {
    'corte': {'seq': _seq_corte(), 'final': 0, 'paragens': (0, ESTADOS['corte'] - 1), 'antes': 'cobertura', 'foco': [0.47, 0.47]},
    'plantas': {'seq': _seq_plantas(), 'final': ESTADOS['plantas'] - 1, 'paragens': tuple(range(ESTADOS['plantas'] - 3, ESTADOS['plantas'])), 'antes': 'corte', 'foco': [0.5, 0.5]},
    'materiais-exterior': {'seq': [(0, 0, 0.0)], 'final': 0, 'antes': 'plantas', 'foco': [0.5, 0.5]},
}
IPS = 24


def montar(cap, vertical=False):
    """Monta a cena do capítulo na cena vazia."""
    _feitos.clear()
    if cap == 'corte':
        montar_corte()
    elif cap == 'plantas':
        montar_plantas(vertical)
    else:
        montar_materiais()


def por_estado(cap, k, vertical=False):
    if cap == 'corte':
        estado_corte(k / (ESTADOS[cap] - 1))
    elif cap == 'plantas':
        u = ESTADOS[cap] - 3
        estado_plantas(1.0 if vertical else min(1.0, k / u), max(0, k - u), vertical)
    bpy.context.view_layer.update()


# rótulo como no guião: ponto em metros. Os textos vêm de guiao.json; os que lá não estão trazem material e detalhe
PONTOS = {
    'corte': {'Chão': (9.40, 3.241, 6.72), 'Laje': (8.90, 3.033, 6.688), 'Apoio': (9.448, 2.825, 4.40), 'Teto falso': (8.918, 2.7075, 6.95),
              'Parede da fachada': (8.90, 3.80, 7.42), 'Separação': (8.90, 3.035, 7.50)},
    'plantas': {'T1': (-4.9 - AFASTADO, 0.01, 4.4), 'T2': (5.0 - AFASTADO, 0.01, 4.4), 'Centro': (-1.5 - AFASTADO, 0.01, 0.0),
                'Pisos 1 a 3': (-5.6 - AFASTADO, -0.37, 9.9), 'Piso 0': (-5.6 + AFASTADO, -0.37, 9.9)},
    'plantas-m': {'T1': (-4.9, 0.01, 4.4 - 9.75), 'T2': (5.0, 0.01, 4.4 - 9.75), 'Centro': (-1.5, 0.01, -9.75), 'Pisos 1 a 3': (-9.0, -0.37, -20.4), 'Piso 0': (-9.0, -0.37, 19.3)},
    'materiais-exterior': {'Paredes laterais': ('betao', (9.80, 1.62, 6.52)), 'Fachada': ('reboco', (5.55, 4.62, 7.645)), 'Postes e rede': ('aluminio', (6.60, 4.245, 8.895)),
                           'Portas de sacada': ('caixilho', (4.553, 3.75, 7.623)), 'Chão da varanda': ('epoxi', (5.02, 3.245, 8.24))},
}
PONTOS_NOVOS = {'Pisos 1 a 3': ('Dois T1 e dois T2', 'Os três pisos são iguais.'), 'Piso 0': ('Três T1 e um T2', 'Com o átrio de entrada.')}


def _projeta(p, tapado=True):
    """Posição de 0 a 1, do canto superior esquerdo, e o objeto que tapa o ponto, se houver."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    q = w2c(sc, sc.camera, Vector(P(*p)))
    ob = None
    if tapado:
        o = sc.camera.matrix_world.translation
        v = Vector(P(*p)) - o
        ok, _, _, _, x, _ = sc.ray_cast(bpy.context.view_layer.depsgraph, o, v.normalized(), distance=v.length - 0.02)
        ob = x.name if ok else None
    return q.x, 1 - q.y, ob


def escrever_ancoras():
    """ancoras.json: os capítulos deste ficheiro. Os da montagem estão em ancoras-montagem.json, escrito por montagem.py."""
    destino = os.path.join(AQUI, 'ancoras.json')
    guiao = {c['id']: c for c in json.load(open(os.path.join(AQUI, 'guiao.json'), encoding='utf-8'))['capitulos']}
    anc = {}

    def ponto(cap, r, x, y, ob=None):
        g = next((q for q in guiao[cap]['pontos'] if q['rotulo'] == r), None) or dict(zip(('material', 'detalhe'), PONTOS_NOVOS[r]))
        if ob or not (0.02 < x < 0.98 and 0.03 < y < 0.97):
            print('AVISO âncora tapada ou fora da imagem: %s, %s: %s %.3f %.3f' % (cap, r, ob or '', x, y))
        return {'rotulo': r, 'material': g['material'], 'detalhe': g['detalhe'], 'x': round(x, 4), 'y': round(y, 4)}

    for cap, vertical in (('corte', False), ('plantas', False), ('plantas', True)):
        s = B.preparar('prova')
        s.render.resolution_x, s.render.resolution_y = VERTICAL if vertical else (1920, 1080)
        montar(cap, vertical)
        por_estado(cap, CAPITULOS[cap]['final'], vertical)
        chave = cap + ('-m' if vertical else '')
        anc[chave] = [ponto(cap, r, *_projeta(p)) for r, p in PONTOS[chave].items()]
    s = B.preparar('prova')
    s.render.resolution_x = s.render.resolution_y = 1080
    montar('materiais-exterior')
    for vertical in (False, True):
        W, H = VERTICAL if vertical else (1920, 1080)
        lista = []
        for r, (painel, p) in PONTOS['materiais-exterior'].items():
            ver_painel(painel)
            u, v, ob = _projeta(p)
            x, y, w, h = celulas(W, H, vertical)[painel]
            x0, y0, x1, y1 = recorte(w, h, 1.0)
            a, b = (u - x0) / (x1 - x0), (v - y0) / (y1 - y0)
            if not (0.04 < a < 0.96 and 0.04 < b < 0.96):
                print('AVISO ponto fora do painel:', r, vertical, round(a, 3), round(b, 3))
            lista.append(ponto('materiais-exterior', r, (x + a * w) / W, (y + b * h) / H, ob))
        anc['materiais-exterior' + ('-m' if vertical else '')] = lista
    with open(destino, 'w', encoding='utf-8') as f:
        json.dump(anc, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('ancoras.json:', ', '.join('%s %d' % (k, len(v)) for k, v in anc.items()))


# ---------------------------------------------------------------- linha de comandos

def _gravar(p, rotulo):
    tmp = p[:-4] + '.parte.png'
    cpu = time.process_time()
    dt = B.gravar(tmp)
    os.replace(tmp, p)
    print('IMAGEM %s %.1f s (%.0f s de processador)' % (rotulo, dt, time.process_time() - cpu), flush=True)


def _preparar(perfil, res, amostras, fios):
    s = B.preparar('final' if amostras > 40 else 'clip', threads=fios)
    s.render.resolution_x, s.render.resolution_y = res
    c = s.cycles
    c.samples = amostras
    c.adaptive_threshold = 0.02 if amostras > 40 else 0.05
    c.adaptive_min_samples = 24 if amostras > 40 else 6
    c.denoising_prefilter, c.denoising_quality = 'ACCURATE', 'HIGH'
    c.seed, c.use_animated_seed = 5, False       # câmara parada: o grão fica igual de imagem para imagem e nada cintila
    s.render.use_persistent_data = True
    s.render.image_settings.color_mode = 'RGB'
    return s


def compor(cap, a):
    """Imagens do clip em <saida>/<id>/<id>-NNNN.png, a partir dos estados e das imagens finais."""
    from PIL import Image
    c, tam = CAPITULOS[cap], a.res or (1920, 1080)
    pasta = os.path.join(a.saida, cap)

    def abre(p):
        im = Image.open(p).convert('RGB')
        return im if im.size == tam else im.resize(tam, Image.LANCZOS)
    guarda = {}

    def estado(k):
        if k not in guarda:
            if len(guarda) > 6:
                guarda.clear()
            guarda[k] = abre(os.path.join(pasta, 'bruto', 'e%02d.png' % k))
        return guarda[k]
    fim, antes = os.path.join(a.saida, cap + '.png'), os.path.join(a.saida, c['antes'] + '.png')
    F = abre(fim) if _existe(fim) else None
    A = abre(antes) if _existe(antes) else None
    n, passa = len(c['seq']), 12
    for i, (u, v, f) in enumerate(c['seq']):
        im = estado(u) if f <= 0 or u == v else Image.blend(estado(u), estado(v), f)
        if F is not None:
            if i >= n - 9:
                im = Image.blend(im, F, suave((i - (n - 9)) / 8))
            elif u == c['final'] and i < 14:             # o corte começa como acaba
                im = Image.blend(F, im, suave((i - 6) / 7))
        if A is not None and i < passa:
            im = Image.blend(A, im, suave(i / passa))
        p = os.path.join(pasta, '%s-%04d.png' % (cap, i))
        im.save(p + '.parte', 'PNG', compress_level=3)
        os.replace(p + '.parte', p)
    print('%s: %d imagens compostas a %dx%d, %.1f s de clip a %d por segundo' % (cap, n, *tam, n / IPS, IPS), flush=True)


def materiais_exterior(a, res, am):
    cap = 'materiais-exterior'
    pasta = os.path.join(a.saida, cap, 'bruto')
    os.makedirs(pasta, exist_ok=True)
    caminho = lambda k: os.path.join(pasta, k + '.png')
    nomes = a.paineis.split(',') if a.paineis else list(PAINEIS)
    falta = [k for k in nomes if not _existe(caminho(k))]
    print('%s: %d painéis, %d por traçar' % (cap, len(nomes), len(falta)), flush=True)
    if falta:
        s = _preparar(a.perfil, res, am, a.fios)
        montar(cap)
        for k in falta:
            # o betão ocupa a altura toda; os outros cabem em 632 x 536 ao largo e 536 x 468 ao alto
            s.render.resolution_x = s.render.resolution_y = round((1080 if k == 'betao' else 760) * res[1] / 1080)
            ver_painel(k)
            _gravar(caminho(k), cap + ' ' + k)
    if all(_existe(caminho(k)) for k in PAINEIS):
        for vertical in (False, True):
            mosaico(pasta, os.path.join(a.saida, cap + ('-m' if vertical else '') + '.png'), vertical)


def tracar(cap, a):
    c = CAPITULOS[cap]
    fim = a.imagem_final or cap == 'materiais-exterior'
    res, am = PERFIS['imagem-final' if a.imagem_final else a.perfil]
    res, am = a.res or res, a.amostras or am
    t0 = time.time()
    if cap == 'materiais-exterior':
        materiais_exterior(a, res, a.amostras or round(am * 2 / 3))     # planos próximos, sem luz indireta difícil: chegam menos amostras
    elif fim or a.estado is not None:
        if a.vertical and cap != 'plantas':
            print(cap + ': não tem versão ao alto; recorta-se com o foco %s' % c['foco'])
            return
        if a.vertical:
            res = tuple(round(v * res[1] / 1080) for v in VERTICAL)
        k = c['final'] if a.estado is None else a.estado
        p = os.path.join(a.saida, cap + ('-m' if a.vertical else '') + ('' if a.estado is None else '-e%02d' % k) + '.png')
        if _existe(p):
            print(cap + ': já existe ' + p)
            return
        _preparar(a.perfil, res, am, a.fios)
        montar(cap, a.vertical)
        por_estado(cap, k, a.vertical)
        _gravar(p, cap + ' final')
    else:
        n = len(c['seq'])
        i0, i1 = map(int, a.imagens.split('-')) if a.imagens else (0, n - 1)
        pasta = os.path.join(a.saida, cap, 'bruto')
        os.makedirs(pasta, exist_ok=True)
        caminho = lambda k: os.path.join(pasta, 'e%02d.png' % k)
        falta = [k for k in sorted({k for q in c['seq'][i0:i1 + 1] for k in q[:2]}) if not _existe(caminho(k))]
        print('%s: %d imagens de clip, %d estados por traçar' % (cap, n, len(falta)), flush=True)
        if falta:
            _preparar(a.perfil, res, am, a.fios)
            montar(cap)
            for k in falta:
                por_estado(cap, k)
                # os estados em que o clip pára levam mais amostras
                bpy.context.scene.cycles.samples = am * 3 if k in c['paragens'] else am
                _gravar(caminho(k), '%s estado %02d' % (cap, k))
    print('FEITO %s em %.0f s' % (cap, time.time() - t0), flush=True)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--capitulo', help='um id, vários separados por vírgulas ou todos')
    a.add_argument('--perfil', choices=[k for k in PERFIS if k != 'imagem-final'], default='prova')
    a.add_argument('--imagens', help='a-b (inclusive), a partir de 0')
    a.add_argument('--saida', default='.')
    a.add_argument('--imagem-final', action='store_true')
    a.add_argument('--vertical', action='store_true', help='com --imagem-final: <id>-m.png, 1080x1350')
    a.add_argument('--compor', action='store_true')
    a.add_argument('--ancoras', action='store_true')
    a.add_argument('--estado', type=int, help='grava só este estado em <saida>/<id>-eNN.png (provas)')
    a.add_argument('--paineis', help='materiais-exterior: só estes painéis, separados por vírgulas (provas)')
    a.add_argument('--fios', type=int, default=0)
    a.add_argument('--amostras', type=int)
    a.add_argument('--res', type=lambda v: tuple(map(int, v.split('x'))), help='1280x720')
    a = a.parse_args()
    if a.ancoras:
        return escrever_ancoras()
    if not a.capitulo:
        sys.exit('falta --capitulo')
    caps = list(CAPITULOS) if a.capitulo == 'todos' else a.capitulo.split(',')
    if set(caps) - set(CAPITULOS):
        sys.exit('capítulos deste ficheiro: ' + ', '.join(CAPITULOS))
    a.saida = os.path.abspath(a.saida)
    os.makedirs(a.saida, exist_ok=True)
    for cap in caps:
        if not a.compor:
            tracar(cap, a)
        elif cap != 'materiais-exterior':
            compor(cap, a)


if __name__ == '__main__':
    main()
