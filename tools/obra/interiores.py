#!/usr/bin/env python3
"""Interiores da apresentação da obra: sala, cozinha, quarto, banho, materiais-interior e casa-inteira.

Corre com um Python que tenha o módulo bpy (Blender 5.3 ou superior):

  python tools/obra/interiores.py --capitulo sala --perfil final --saida <pasta>            todas as imagens do clip
  python tools/obra/interiores.py --capitulo sala --perfil final --imagens 0-39 --saida .   só uma parte
  python tools/obra/interiores.py --capitulo sala --imagem-final --saida <pasta>            última imagem, 1920x1080, mais amostras
  python tools/obra/interiores.py --capitulo materiais-interior --imagem-final --vertical --saida <pasta>   versão ao alto, 1080x1350
  python tools/obra/interiores.py --capitulo casa-inteira --imagem-final --saida <pasta>    a casa toda vista de cima, paredes cortadas
  python tools/obra/interiores.py --vista <ficheiro.exr>                                    só a vista exterior, a partir de base.py
  python tools/obra/interiores.py --ancoras                                                 volta a escrever guiao-interiores.json e ancoras-interiores.json

As imagens já gravadas são saltadas, por isso o mesmo comando retoma onde parou.

Clips: a câmara está parada. Cada imagem é traçada com poucas amostras para <saida>/bruto/*.exr, depois faz-se a média, ponto a
ponto, com as imagens vizinhas em que a superfície não mudou, e só no fim se tira o grão. Dá a qualidade de muitas amostras
pelo preço de poucas e não deixa manchas a mexer. Quando o PNG existe, o .exr dele já pode ser apagado (o script apaga-os no
fim do clip completo).

Movimento: cada peça entra a misturar-se com o que está atrás em MISTURA imagens. A mistura é feita por passagens: nas imagens com
movimento, as amostras dividem-se por PASSAGENS instantes dentro da mesma imagem e, em cada uma, a peça está inteira ou não está.
A média das passagens dá a mistura e o rasto do movimento, sem material transparente.

Vista pelas janelas: panorâmica da cena exterior (base.py, sem o edifício) à altura do piso 1, traçada uma vez, guardada em
<trabalho>/ativos/interiores-gerados e vista só pela câmara. Se a envolvente mudar em base.py, apaga-se o ficheiro e volta a ser
traçada. $POLI_BASE indica outra pasta com base.py.

Geometria: divisões, vãos, paredes e peças vêm de docs/geometria.js (geo.json, escrito por exportar-geometria.js).
Acabamentos: acabamentos de referência, 25 de dezembro de 2026. As fotografias do mapa não são usadas aqui.
Texturas e plantas: bibliotecas livres CC0, descarregadas para <trabalho>/ativos quando faltam. O grés, o cerâmico e o
compacto são gerados por este script.

<trabalho> é $POLI_OBRA ou tools/obra/.trabalho (fora do git).

Referencial do código: x e z como no projeto, y para cima, com 0 no pavimento acabado do piso escolhido (PISO).
No Blender o ponto (x, y, z) passa a (x, -z, y).
"""
import argparse, json, math, os, random, subprocess, sys, time
import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
TRAB = os.path.realpath(os.environ.get('POLI_OBRA') or os.path.join(AQUI, '.trabalho'))
ATIVOS = os.path.join(TRAB, 'ativos')
CACHE = os.path.join(ATIVOS, 'interiores-gerados')
PISO = 1                     # a fração T2 da frente repete-se igual nos pisos 1 a 3
PP = 3.24
Z_INT, Z_EXT = 7.315, 7.645  # faces da parede de fachada
TETO, SOBLAJE = 2.70, 2.91

# ---------------------------------------------------------------- capítulos

# n: imagens do clip. cam: posição (x, y, z), rumo em graus (0 olha para a fachada, +z; positivo roda para +x), lente em mm
# (sensor de 36 mm), deslocamento vertical da objetiva (mantém as verticais direitas). foco: centro do recorte ao alto.
# inclinacao: graus para baixo a partir da horizontal (0 nos capítulos ao nível dos olhos). enquadra: caixa ((x, x), (y, y), (z, z)) que tem
# de caber na imagem com a margem dada (fração de cada lado): a câmara afasta-se ou aproxima-se no seu eixo até caber e a posição em cam
# fica como registo do resultado. alto: o que muda na versão ao alto.
CAPITULOS = {
    'sala':     {'n': 78, 'ips': 15, 'cam': (1.08, 1.42, 1.42), 'rumo': 12.5, 'lente': 21.0, 'desl': -0.045, 'foco': [0.55, 0.5],
                 'movimento': 'câmara parada', 'exposicao': 0.50, 'revelacao': 'High Contrast', 'salpico': 1.6},
    'cozinha':  {'n': 60, 'n0': 38, 'ips': 15, 'cam': (0.25, 1.45, 3.22), 'rumo': -25.0, 'lente': 21.5, 'desl': -0.07, 'foco': [0.42, 0.5],
                 'movimento': 'câmara parada', 'exposicao': 0.10, 'revelacao': 'High Contrast', 'salpico': 1.6},
    'quarto':   {'n': 1, 'ips': 15, 'cam': (6.90, 1.36, 2.72), 'rumo': 25.5, 'lente': 23.0, 'desl': -0.06, 'foco': [0.66, 0.5],
                 'movimento': 'só imagem final', 'exposicao': 0.28, 'revelacao': 'High Contrast', 'salpico': 1.6},
    'banho':    {'n': 60, 'n0': 34, 'ips': 15, 'cam': (8.84, 1.35, 3.50), 'rumo': 183.9, 'lente': 22.0, 'desl': -0.125, 'foco': [0.60, 0.5],
                 'movimento': 'câmara parada', 'exposicao': -0.35, 'revelacao': 'High Contrast'},
    'materiais-interior': {'n': 1, 'ips': 15, 'cam': None, 'de': (0, 1.95, .72), 'para': (0, 0, .006), 'lente': 42.0, 'foco': [0.5, 0.5],
                 'movimento': 'só imagem final', 'exposicao': 0.65, 'alto': {'lente': 79.0, 'para': (0, 0, .004)}},
    # casa de bonecas: o T2 da frente visto de cima, com as paredes cortadas a CORTE; a fachada fica em baixo (ao alto: à direita)
    'casa-inteira': {'n': 1, 'ips': 15, 'cam': (4.1, 13.8, 13.2), 'rumo': 180.0, 'inclinacao': 58.0, 'lente': 32.0, 'desl': 0.0, 'foco': [0.5, 0.5],
                 'enquadra': ((-1.65, 9.85), (-.50, 1.42), (-.12, 8.92)), 'margem': .07,
                 'movimento': 'só imagem final', 'exposicao': -0.20, 'revelacao': 'Medium High Contrast', 'salpico': 1.6,
                 'alto': {'rumo': 90.0, 'inclinacao': 62.0, 'cam': (-3.8, 13.5, 4.4)}},
}
CORTE = 1.40                 # casa-inteira: cota do corte horizontal das paredes, acima do pavimento acabado
PERFIS = {
    'prova': {'res': (640, 360), 'amostras': 8},
    'media': {'res': (1280, 720), 'amostras': 8},
    'final': {'res': (1920, 1080), 'amostras': 10},
    'imagem-final': {'res': (2880, 1620), 'amostras': 64},
}
RES_ALTO = (1080, 1350)      # versão ao alto, para o telemóvel: <id>-m.png
JANELA = 6                   # imagens vizinhas, para cada lado, que entram na média


# ---------------------------------------------------------------- ativos

def descarrega(url, destino):
    if os.path.exists(destino) and os.path.getsize(destino) > 0:
        return destino
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    subprocess.run(['curl', '-sfL', '-A', 'Mozilla/5.0', '-m', '300', '-o', destino + '.parte', url], check=True)
    os.replace(destino + '.parte', destino)
    return destino


def ficheiros(ident):
    p = descarrega('https://api.polyhaven.com/files/' + ident, os.path.join(ATIVOS, ident, 'files.json'))
    return json.load(open(p))


def textura(ident, mapa, res='1k'):
    p = os.path.join(ATIVOS, ident, '%s_%s.jpg' % (mapa, res))
    if not os.path.exists(p):
        descarrega(ficheiros(ident)[mapa][res]['jpg']['url'], p)
    return p


def modelo(ident, res='1k'):
    d = ficheiros(ident)['gltf'][res]['gltf']
    p = descarrega(d['url'], os.path.join(ATIVOS, ident, '%s_%s.gltf' % (ident, res)))
    for k, v in d['include'].items():
        descarrega(v['url'], os.path.join(ATIVOS, ident, k))
    return p


def geometria():
    p = os.path.join(TRAB, 'geo.json')
    if not os.path.exists(p):
        subprocess.run(['node', os.path.join(AQUI, 'exportar-geometria.js'), p], check=True)
    return json.load(open(p))


def grava_png(a, nome):
    """a: altura x largura x 3, valores sRGB de 0 a 1."""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, nome)
    h, w = a.shape[:2]
    im = bpy.data.images.new(nome, w, h)
    b = np.ones((h, w, 4), np.float32)
    b[..., :3] = np.clip(a, 0, 1)[::-1]
    im.pixels.foreach_set(b.ravel())
    im.filepath_raw = p
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)
    return p


def ruido(n, oitavas, rng, base=4):
    """Ruído suave que repete nos bordos, de -1 a 1."""
    f = np.fft.fftfreq(n) * n
    r = np.hypot(*np.meshgrid(f, f))
    e = np.where((r >= base) & (r <= base * 2 ** oitavas), 1 / np.maximum(r, 1) ** 1.35, 0)
    z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * e).real
    return z / np.abs(z).max()


def tex_gres(n=2048, lado=1.2):
    """Grés granulado: fundo cinza claro quente com lascas angulosas de cinza e algumas brancas. Repete a cada 1,20 m."""
    p = os.path.join(CACHE, 'gres-v4.png')
    if os.path.exists(p):
        return p
    rng = np.random.default_rng(7)
    a = np.empty((n, n, 3), np.float32)
    a[:] = np.array([215, 211, 204]) / 255
    a += (ruido(n, 3, rng, 3) * .010)[..., None]
    a += (ruido(n, 4, rng, 60) * .030)[..., None]
    px = n / lado / 1000                                     # pixéis por milímetro
    yy, xx = np.mgrid[0:64, 0:64].astype(np.float32)
    tons = np.array([[150, 146, 138], [168, 164, 155], [134, 132, 127], [182, 178, 170], [160, 158, 154], [116, 114, 110], [172, 165, 150]]) / 255

    def lasca(tam, cor, alfa):
        k = rng.integers(4, 7)
        ang = np.sort(rng.random(k) * 2 * np.pi)
        el = rng.uniform(.45, 1)
        rot = rng.random() * np.pi
        r = tam * px / 2
        vx, vy = np.cos(ang) * r, np.sin(ang) * r * el
        vx, vy = vx * math.cos(rot) - vy * math.sin(rot), vx * math.sin(rot) + vy * math.cos(rot)
        w = int(r + 3)
        sub = slice(32 - w, 32 + w) if w < 32 else slice(0, 64)
        X, Y = xx[sub, sub] - 32, yy[sub, sub] - 32
        m = np.ones_like(X) * 9
        for i in range(k):
            j = (i + 1) % k
            ex, ey = vx[j] - vx[i], vy[j] - vy[i]
            c = math.hypot(ex, ey) or 1
            m = np.minimum(m, ((X - vx[i]) * -ey + (Y - vy[i]) * ex) / c + .5)
        m = np.clip(m, 0, 1)[..., None] * alfa
        cy, cx = rng.integers(0, n, 2)
        iy = (np.arange(X.shape[0]) + cy) % n
        ix = (np.arange(X.shape[1]) + cx) % n
        bloco = a[np.ix_(iy, ix)]
        a[np.ix_(iy, ix)] = bloco * (1 - m) + cor * m
    for _ in range(int(2600 * lado * lado / 1.44 * 4)):      # grão miúdo
        lasca(rng.uniform(1.5, 3.2), tons[rng.integers(len(tons))], rng.uniform(.10, .38))
    for _ in range(1500):                                    # manchas claras
        lasca(rng.uniform(3, 8), np.array([.90, .89, .87]), rng.uniform(.15, .55))
    for _ in range(2300):
        lasca(min(22, 4.2 + rng.gamma(2.0, 2.0)), tons[rng.integers(len(tons))], rng.uniform(.40, .95))
    return grava_png(a, 'gres-v4.png')


def tex_compacto(n=1024):
    """Compacto cor cimento: cinza quente com manchas e pequenos poros."""
    p = os.path.join(CACHE, 'compacto-v5.png')
    if os.path.exists(p):
        return p
    rng = np.random.default_rng(11)
    m = ruido(n, 4, rng, 2) * .55 + ruido(n, 5, rng, 9) * .45
    a = np.array([144, 142, 138]) / 255 + (m * .085)[..., None] * np.array([1, 1.0, 1.02])
    a += (ruido(n, 3, rng, 120) * .020)[..., None]
    f = ruido(n, 4, rng, 40)
    a -= (np.clip(f - .52, 0, 1) * .45)[..., None]
    return grava_png(a.astype(np.float32), 'compacto-v5.png')


# ---------------------------------------------------------------- materiais

def lin(c):
    """'#rrggbb' ou (r, g, b) em sRGB para linear."""
    if isinstance(c, str):
        c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


class Nos:
    """Atalhos para montar materiais por nós."""

    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED')

    def n(s, tipo, **k):
        x = s.t.nodes.new('ShaderNode' + tipo)
        for a, v in k.items():
            setattr(x, a, v)
        return x

    def l(s, a, b):
        s.t.links.new(a, b)

    def mat(s, op, a, b=None, c=None):
        x = s.n('Math', operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                s.l(v, x.inputs[i])
        return x.outputs[0]

    def valor(s, v, nome):
        x = s.n('Value')
        x.name = nome
        x.outputs[0].default_value = v
        return x.outputs[0]

    def mistura(s, f, a, b):
        x = s.n('Mix', data_type='RGBA')
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            elif isinstance(v, tuple):
                x.inputs[i].default_value = (*v[:3], 1)
            else:
                s.l(v, x.inputs[i])
        return x.outputs[2]

    def rampa(s, x, a, b, c=0.0, d=1.0):
        r = s.n('MapRange', interpolation_type='SMOOTHSTEP')
        s.l(x, r.inputs[0])
        for i, v in ((1, a), (2, b), (3, c), (4, d)):
            r.inputs[i].default_value = v
        return r.outputs[0]

    def ruido(s, vec, escala, det=3, rug=.5):
        x = s.n('TexNoise')
        x.inputs['Scale'].default_value = escala
        x.inputs['Detail'].default_value = det
        x.inputs['Roughness'].default_value = rug
        if vec is not None:
            s.l(vec, x.inputs['Vector'])
        return x.outputs[0]

    def relevo(s, h, forca, dist, normal=None):
        x = s.n('Bump')
        x.inputs['Strength'].default_value = forca
        x.inputs['Distance'].default_value = dist
        s.l(h, x.inputs['Height'])
        if normal is not None:
            s.l(normal, x.inputs['Normal'])
        return x.outputs[0]


def liso(nome, cor, rug=.5, metal=0.0, relevo=None, **k):
    """Material de cor lisa. relevo: (escala, força, distância) de um ruído fino."""
    s = Nos(nome)
    s.b.inputs['Base Color'].default_value = (*lin(cor), 1)
    s.b.inputs['Roughness'].default_value = rug
    s.b.inputs['Metallic'].default_value = metal
    for a, v in k.items():
        s.b.inputs[a.replace('_', ' ')].default_value = v
    if relevo:
        g = s.n('NewGeometry')
        s.l(s.relevo(s.ruido(g.outputs['Position'], relevo[0], 4, .6), relevo[1], relevo[2]), s.b.inputs['Normal'])
    return s.m


def imagem(p, cor=True):
    im = bpy.data.images.load(p, check_existing=True)
    if not cor:
        im.colorspace_settings.name = 'Non-Color'
    return im


_media = {}


def com_textura(nome, dif, tinta, metros, nor=None, rugm=None, rug=.6, contraste=1.0, aleat=True, fnor=1.0, saturacao=0.0, vinco=None, **k):
    """Textura de cor normalizada pela sua média e levada à cor pedida. As UV vêm em metros. vinco: (escala, força, distância) do amarrotado."""
    s = Nos(nome)
    uv = s.n('UVMap').outputs[0]
    mp = s.n('Mapping')
    mp.inputs['Scale'].default_value = (1 / metros,) * 3
    s.l(uv, mp.inputs[0])
    if aleat:
        oi = s.n('ObjectInfo')
        cb = s.n('CombineXYZ')
        s.l(s.mat('MULTIPLY', oi.outputs['Random'], 37.31), cb.inputs[0])
        s.l(s.mat('MULTIPLY', oi.outputs['Random'], 91.77), cb.inputs[1])
        s.l(cb.outputs[0], mp.inputs[1])
    im = imagem(dif)
    if dif not in _media:
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(-1, 4)[::7, :3]
        _media[dif] = np.array([lin(tuple(x)) for x in a[::max(1, len(a) // 4000)]]).mean(0)
    t = s.n('TexImage', image=im)
    s.l(mp.outputs[0], t.inputs[0])
    md = _media[dif]
    # cinza relativo à média (contraste) ou cor da própria textura (saturacao)
    bw = s.n('RGBToBW')
    s.l(t.outputs[0], bw.inputs[0])
    lum = float(md @ np.array([.2126, .7152, .0722]))
    rel = s.mat('ADD', s.mat('MULTIPLY', s.mat('SUBTRACT', s.mat('DIVIDE', bw.outputs[0], lum), 1.0), contraste), 1.0)
    vm = s.n('VectorMath', operation='SCALE')
    vm.inputs[0].default_value = lin(tinta)
    s.l(rel, vm.inputs['Scale'])
    cor = vm.outputs[0]
    s.m['media'] = lin(tinta)
    if saturacao > 0:
        e = s.n('VectorMath', operation='MULTIPLY')
        s.l(t.outputs[0], e.inputs[0])
        e.inputs[1].default_value = tuple(a / max(b, 1e-3) for a, b in zip(lin(tinta), md))
        cor = s.mistura(saturacao, cor, e.outputs[0])
    s.l(cor, s.b.inputs['Base Color'])
    s.b.inputs['Roughness'].default_value = rug
    if rugm:
        r = s.n('TexImage', image=imagem(rugm, False))
        s.l(mp.outputs[0], r.inputs[0])
        s.l(s.mat('MULTIPLY', r.outputs[0], rug / .5), s.b.inputs['Roughness'])
    if nor:
        q = s.n('TexImage', image=imagem(nor, False))
        s.l(mp.outputs[0], q.inputs[0])
        nm = s.n('NormalMap')
        nm.inputs[0].default_value = fnor
        s.l(q.outputs[0], nm.inputs[1])
        fim = nm.outputs[0]
        if vinco:
            po = s.n('VectorMath', operation='ADD')
            s.l(s.n('NewGeometry').outputs['Position'], po.inputs[0])
            po.inputs[1].default_value = (3.1, 7.7, .4)
            z = s.ruido(po.outputs[0], vinco[0], 3, .55)
            z = s.mat('POWER', s.mat('SUBTRACT', 1.0, s.mat('ABSOLUTE', s.mat('SUBTRACT', s.mat('MULTIPLY', z, 2.0), 1.0))), 3.0)
            fim = s.relevo(z, vinco[1], vinco[2], fim)
        s.l(fim, s.b.inputs['Normal'])
    for a, v in k.items():
        s.b.inputs[a.replace('_', ' ')].default_value = v
    return s.m


MT = {}
SALPICO = [1.0]     # contraste do salpicado do grés: sobe onde o chão se vê de longe e com muita luz ('salpico' no capítulo)


def materiais():
    B = lambda i, m, r='1k': textura(i, m, r)
    # --- mapa de acabamentos
    s = Nos('gres')                                                         # 7.1 grés porcelânico mate, cinza claro granitado
    uv = s.n('UVMap').outputs[0]
    oi = s.n('ObjectInfo')
    cb = s.n('CombineXYZ')
    s.l(s.mat('MULTIPLY', oi.outputs['Random'], 37.31), cb.inputs[0])
    s.l(s.mat('MULTIPLY', oi.outputs['Random'], 91.77), cb.inputs[1])
    mp = s.n('Mapping')
    mp.inputs['Scale'].default_value = (1 / 1.2,) * 3
    s.l(uv, mp.inputs[0])
    s.l(cb.outputs[0], mp.inputs[1])
    t = s.n('TexImage', image=imagem(tex_gres()))
    s.l(mp.outputs[0], t.inputs[0])
    hv = s.n('HueSaturation')
    s.l(t.outputs[0], hv.inputs['Color'])
    s.l(s.mat('ADD', s.mat('MULTIPLY', oi.outputs['Random'], .035), .97), hv.inputs['Value'])
    cor = hv.outputs[0]
    if SALPICO[0] != 1:                                                     # afasta as lascas do fundo, sem mudar o tom médio
        k = SALPICO[0]
        v = s.n('VectorMath', operation='MULTIPLY_ADD')
        s.l(cor, v.inputs[0])
        v.inputs[1].default_value = (k,) * 3
        v.inputs[2].default_value = tuple(x * (1 - k) for x in lin('#d5d1ca'))
        cor = v.outputs[0]
    s.l(cor, s.b.inputs['Base Color'])
    s.m['media'] = lin('#c6c3bd')
    nz = s.ruido(uv, 700, 2, .6)
    s.l(s.mat('ADD', s.mat('MULTIPLY', s.ruido(uv, 9, 3), .10), .43), s.b.inputs['Roughness'])
    s.l(s.relevo(nz, .10, .0004), s.b.inputs['Normal'])
    MT['gres'] = s.m
    MT['junta'] = liso('junta', '#a7a49e', .95)
    MT['junta-branca'] = liso('junta-branca', '#bdbab4', .9)
    MT['bordo-gres'] = liso('bordo-gres', '#c9c6c0', .8)

    def ceramico():                                                         # 5.3 cerâmico branco mate retificado
        s = Nos('ceramico')
        uv = s.n('UVMap').outputs[0]
        oi = s.n('ObjectInfo')
        s.l(s.mistura(s.mat('MULTIPLY', oi.outputs['Random'], 1.0), lin('#ecebe8'), lin('#f2f1ef')), s.b.inputs['Base Color'])
        s.l(s.mat('ADD', s.mat('MULTIPLY', oi.outputs['Random'], .06), .30), s.b.inputs['Roughness'])
        s.l(s.relevo(s.ruido(uv, 6, 2), .25, .0012), s.b.inputs['Normal'])
        s.m['media'] = lin('#efeeeb')
        return s.m
    MT['ceramico'] = ceramico()
    MT['tinta'] = liso('tinta', '#f1f0ed', .82, relevo=(260, .10, .0006))        # 5.1, 6.1 branco mate
    MT['lacado'] = liso('lacado', '#f1f1ee', .30, relevo=(90, .03, .0004))       # 9.1, 10.1 branco liso acetinado
    # frentes e corpos da cozinha, altos e baixos iguais: cinza claro tirado das lascas do grés (decisão do cliente de 26 dez 2026, 19h30); COZ_FRENTES muda a cor para provas
    MT['frente'] = liso('frente', os.environ.get('COZ_FRENTES', '#aaa69e'), .42, relevo=(90, .03, .0004))
    MT['rodape'] = liso('rodape', '#f3f3f1', .36)                                # 7.2 rodapé branco
    MT['compacto'] = com_textura('compacto', tex_compacto(), '#8f908f', .9, rug=.42)    # 10.2 compacto cor cimento
    MT['compacto-bordo'] = liso('compacto-bordo', '#26241f', .5)
    MT['inox'] = liso('inox', '#c9c9c6', .28, 1.0)
    MT['cromado'] = liso('cromado', '#e9eaeb', .05, 1.0)
    MT['aluminio'] = liso('aluminio', '#c6c8c9', .36, 1.0)
    MT['louca'] = liso('louca', '#f4f4f2', .07, Coat_Weight=.3)
    MT['base-duche'] = liso('base-duche', '#f4f4f2', .38, relevo=(260, .10, .0006))    # resina mineral mate, antiderrapante
    MT['resina'] = liso('resina', '#f2f2f0', .5)
    MT['inducao'] = liso('inducao', '#0b0b0c', .06)
    MT['inducao-traco'] = liso('inducao-traco', '#6d6f70', .3)
    MT['preto'] = liso('preto', '#151515', .4)
    MT['ecra'] = liso('ecra', '#070708', .10)
    MT['sombra'] = liso('sombra', '#3a3936', .8)
    MT['borracha'] = liso('borracha', '#1b1b1b', .6)
    MT['plastico'] = liso('plastico', '#efefec', .35)
    MT['espelho'] = liso('espelho', '#eef1f0', .0, 1.0)
    # --- obra
    MT['betonilha'] = com_textura('betonilha', B('brushed_concrete', 'Diffuse'), '#a19d96', 1.6, nor=B('brushed_concrete', 'nor_gl'),
                                  rug=.9, contraste=.55, aleat=False, fnor=.5)
    MT['betao'] = com_textura('betao', B('concrete_wall_008', 'Diffuse'), '#b3b0aa', 2.4, nor=B('concrete_wall_008', 'nor_gl'),
                              rug=.88, contraste=.7, aleat=False, fnor=.4)
    MT['aco'] = liso('aco', '#b9bcbd', .42, .9)
    MT['parede'] = parede_obra('parede', 'x', .30)
    MT['parede-fachada'] = parede_obra('parede-fachada', 'f', .30)
    MT['placa'] = parede_obra('placa', 'teto', .30)
    MT['branco-ext'] = liso('branco-ext', '#efeeea', .9, relevo=(140, .12, .001))
    MT['painel'] = com_textura('painel', B('concrete_wall_008', 'Diffuse'), '#9b9a97', 2.4, rug=.9, contraste=.5, aleat=False)
    MT['varanda'] = liso('varanda', '#a5a4a1', .75, relevo=(300, .2, .001))
    MT['vidro'] = vidro()
    # --- mobiliário indicativo
    for e, r in (('', 0), ('-escuro', 1)):
        MT['carvalho' + e] = com_textura('carvalho' + e, B('oak_veneer_02', 'Diffuse', '2k'), ('#c9a987', '#8d6f55')[r], .85,
                                         nor=B('oak_veneer_02', 'nor_gl', '2k'), rug=.48, contraste=1.8, fnor=.5, saturacao=.35)
    MT['tecido-sofa'] = com_textura('tecido-sofa', B('poly_wool_herringbone', 'Diffuse'), '#8f9290', .42, nor=B('poly_wool_herringbone', 'nor_gl'),
                                    rug=.92, contraste=1.5, fnor=1.6, vinco=(3.6, .30, .010), Sheen_Weight=.25)
    MT['tecido-claro'] = com_textura('tecido-claro', B('rough_linen', 'Diffuse'), '#d9d4c9', .30, nor=B('rough_linen', 'nor_gl'), rug=.95, contraste=1.2,
                                     Sheen_Weight=.2)
    MT['tecido-verde'] = com_textura('tecido-verde', B('rough_linen', 'Diffuse'), '#7c8a78', .55, nor=B('rough_linen', 'nor_gl'), rug=.95, contraste=2.2, fnor=1.6, vinco=(4.5, .45, .012),
                                     Sheen_Weight=.2)
    MT['tecido-barro'] = com_textura('tecido-barro', B('rough_linen', 'Diffuse'), '#b58a6e', .30, nor=B('rough_linen', 'nor_gl'), rug=.95, contraste=1.2,
                                     Sheen_Weight=.2)
    MT['lencol'] = com_textura('lencol', B('rough_linen', 'Diffuse'), '#efede8', .45, nor=B('rough_linen', 'nor_gl'), rug=.95, contraste=1.3, fnor=1.3, vinco=(3.0, .22, .010),
                               Sheen_Weight=.15)
    MT['tapete'] = com_textura('tapete', B('poly_wool_herringbone', 'Diffuse'), '#cbc5b8', .35, nor=B('poly_wool_herringbone', 'nor_gl'), rug=1.0, contraste=1.0,
                               fnor=1.0, Sheen_Weight=.3)
    MT['ceramica-cinza'] = liso('ceramica-cinza', '#b9b6af', .55, relevo=(60, .15, .001))
    MT['papel'] = liso('papel', '#efece4', .9)
    MT['toalha'] = com_textura('toalha', B('terry_cloth', 'Diffuse'), '#a3ad9c', .30, nor=B('terry_cloth', 'nor_gl'), rug=1.0, contraste=1.0, fnor=1.2, Sheen_Weight=.4)
    MT['cortina'] = liso('cortina', '#f3f1ec', .9, Transmission_Weight=.0, Subsurface_Weight=.0)
    MT['mesa'] = com_textura('mesa', B('brushed_concrete', 'Diffuse'), '#a6a39d', 1.1, nor=B('brushed_concrete', 'nor_gl'), rug=.85, contraste=.16, aleat=False, fnor=.10)
    MT['bordo-branco'] = liso('bordo-branco', '#e3e1dc', .8)
    MT['tinta-rolo'] = liso('tinta-rolo', '#f1f0ed', .82, relevo=(420, .35, .0009))
    MT['bandeira'] = liso('bandeira', '#6d6b68', .9)       # só para reflexos, nunca aparece
    MT['placa-hidro'] = placa_hidro()
    MT['hidro-tinta'] = placa_hidro(True)                                        # casa de banho, fora do duche
    MT['impermeavel'] = liso('impermeavel', '#8fa3ad', .55, relevo=(40, .35, .002))
    s = Nos('luz')
    s.b.inputs['Emission Color'].default_value = (1, .985, .955, 1)
    s.b.inputs['Emission Strength'].default_value = 9.0
    s.m['simples'] = True
    MT['luz'] = s.m


def parede_obra(nome, eixo, largura):
    """Placa de gesso com juntas tratadas que passa a tinta branca mate, por faixas de rolo, com o valor 'pintura' (0 a 1).
    eixo: 'x' paredes ao longo de z, 'f' parede de fachada, 'teto'."""
    s = Nos(nome)
    g = s.n('NewGeometry')
    sp = s.n('SeparateXYZ')
    s.l(g.outputs['Position'], sp.inputs[0])
    x, zn, y = sp.outputs[0], s.mat('MULTIPLY', sp.outputs[1], -1.0), sp.outputs[2]
    vec = g.outputs['Position']
    n1 = s.ruido(vec, 7, 3)
    n2 = s.ruido(vec, 2.2, 2)
    # placa: papel cinza claro, juntas de 1,20 m barradas a massa, pontos de parafuso tapados
    if eixo == 'teto':
        u, v, passo, desl = zn, x, 1.2, Z_INT
        juntas = s.mat('PINGPONG', s.mat('SUBTRACT', desl, u), passo / 2)
        dist = juntas
        pu, pv = s.mat('PINGPONG', s.mat('SUBTRACT', desl, u), .15), s.mat('PINGPONG', s.mat('ADD', v, 20.1), .30)
        seq = s.mat('DIVIDE', s.mat('SUBTRACT', Z_INT, zn), largura)
        frac = s.mat('DIVIDE', s.mat('SUBTRACT', x, .5), 3.0)
        total = 5.9 / largura
    else:
        u = zn if eixo == 'x' else x
        dist = s.mat('PINGPONG', s.mat('ADD', s.mat('SUBTRACT', Z_INT if eixo == 'x' else 3.5, u), 24.0), .6)
        pu = s.mat('PINGPONG', s.mat('ADD', s.mat('SUBTRACT', Z_INT if eixo == 'x' else 3.5, u), 24.0), .30)
        pv = s.mat('PINGPONG', s.mat('ADD', y, .15), .15)
        seq = s.mat('DIVIDE', s.mat('SUBTRACT', Z_INT if eixo == 'x' else 3.55, u), largura)
        frac = s.mat('DIVIDE', y, 2.75)
        # comprimento pintado com pintura = 1: a fachada desde x = 3,55 até à parede da cozinha em x = -1,4 (a sala e a cozinha são um só
        # espaço desde 27 dez 2026; com 3,0 m o rolo parava em x = 0 e a parede da cozinha ficava em placa por pintar), as paredes
        # ao longo de z do fundo até à fachada
        total = (7.5 if eixo == 'x' else 5.2) / largura
    larg = s.mat('ADD', .055, s.mat('MULTIPLY', s.mat('SUBTRACT', n1, .5), .07))
    massa = s.mat('SUBTRACT', 1.0, s.rampa(s.mat('SUBTRACT', dist, larg), 0, .018))
    par = s.mat('SQRT', s.mat('ADD', s.mat('MULTIPLY', pu, pu), s.mat('MULTIPLY', pv, pv)))
    massa = s.mat('MAXIMUM', massa, s.mat('MULTIPLY', s.mat('SUBTRACT', 1.0, s.rampa(par, .017, .026)), .75))
    papel = s.mistura(s.rampa(n2, .35, .65), lin('#b9b3a6'), lin('#c2bcb0'))
    bruto = s.mistura(massa, papel, lin('#e9e7e1'))
    # frente de pintura
    p = s.valor(1.0, 'pintura')
    faixa = s.mat('FLOOR', s.mat('MAXIMUM', seq, 0.0))
    ordem = s.mat('ADD', s.mat('ADD', faixa, frac), s.mat('MULTIPLY', s.mat('SUBTRACT', s.ruido(vec, 22, 3), .5), .16))
    frente = s.mat('SUBTRACT', s.mat('MULTIPLY', p, total + 1.6), ordem)
    pint = s.rampa(frente, -.02, .05)
    s.l(s.mistura(pint, bruto, lin('#f1f0ed')), s.b.inputs['Base Color'])
    s.b.inputs['Roughness'].default_value = .84
    s.l(s.relevo(s.ruido(vec, 260, 4, .6), .10, .0006), s.b.inputs['Normal'])
    return s.m


def placa_hidro(pintar=False):
    """Placa de gesso hidrófuga (verde) com juntas barradas a massa. Fica por baixo do cerâmico do duche; com pintar, passa a tinta branca
    mate por faixas de rolo, com o valor 'pintura' (0 a 1), a partir do canto do fundo."""
    s = Nos('hidro-tinta' if pintar else 'placa-hidro')
    g = s.n('NewGeometry')
    sp = s.n('SeparateXYZ')
    s.l(g.outputs['Position'], sp.inputs[0])
    n1 = s.ruido(g.outputs['Position'], 7, 3)
    u = s.mat('ADD', sp.outputs[0], sp.outputs[1])
    d = s.mat('PINGPONG', s.mat('ADD', u, 20.35), .6)
    larg = s.mat('ADD', .05, s.mat('MULTIPLY', s.mat('SUBTRACT', n1, .5), .07))
    f = s.mat('SUBTRACT', 1.0, s.rampa(s.mat('SUBTRACT', d, larg), 0, .018))
    bruto = s.mistura(f, s.mistura(s.rampa(n1, .3, .7), lin('#a3b5a2'), lin('#abbca9')), lin('#e4e4de'))
    s.b.inputs['Roughness'].default_value = .84 if pintar else .9
    s.m['media'] = lin('#adbcab')
    if not pintar:
        s.l(bruto, s.b.inputs['Base Color'])
        return s.m
    vec = g.outputs['Position']
    corre = s.mat('SUBTRACT', s.mat('SUBTRACT', sp.outputs[0], sp.outputs[1]), 7.90)      # x + z: do canto do fundo para a câmara
    faixa = s.mat('FLOOR', s.mat('MAXIMUM', s.mat('DIVIDE', corre, .30), 0.0))
    ordem = s.mat('ADD', s.mat('ADD', faixa, s.mat('DIVIDE', sp.outputs[2], 2.75)), s.mat('MULTIPLY', s.mat('SUBTRACT', s.ruido(vec, 22, 3), .5), .16))
    frente = s.mat('SUBTRACT', s.mat('MULTIPLY', s.valor(1.0, 'pintura'), 4.3 / .30 + 1.6), ordem)
    s.l(s.mistura(s.rampa(frente, -.02, .05), bruto, lin('#f1f0ed')), s.b.inputs['Base Color'])
    s.l(s.relevo(s.ruido(vec, 260, 4, .6), .10, .0006), s.b.inputs['Normal'])
    return s.m


def simplifica():
    """Para os raios indiretos cada material passa a difuso liso com a sua cor média: muito menos tempo e menos grão.
    A câmara e os espelhos continuam a ver o material completo."""
    for m in bpy.data.materials:
        if not m.node_tree or m.name in ('vidro',) or m.get('simples'):
            continue
        t = m.node_tree
        o = next((n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].is_linked), None)
        b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not o or not b:
            continue
        antes = o.inputs[0].links[0].from_socket
        d = t.nodes.new('ShaderNodeBsdfDiffuse')
        c = m.get('media')
        ent = b.inputs['Base Color']
        c = tuple(c) if c is not None else ((.06, .13, .03) if ent.is_linked else tuple(ent.default_value)[:3])
        if b.inputs['Metallic'].default_value > .5:
            c = tuple(.75 * x for x in c)
        d.inputs[0].default_value = (*c, 1)
        v = t.nodes.get('pintura')
        if v:
            mx = t.nodes.new('ShaderNodeMix')
            mx.data_type = 'RGBA'
            t.links.new(v.outputs[0], mx.inputs[0])
            mx.inputs[6].default_value = (*lin('#c6c1b6'), 1)
            mx.inputs[7].default_value = (*lin('#f1f0ed'), 1)
            t.links.new(mx.outputs[2], d.inputs[0])
        lp = t.nodes.new('ShaderNodeLightPath')
        k = t.nodes.new('ShaderNodeMath')
        k.operation = 'MAXIMUM'
        t.links.new(lp.outputs['Is Camera Ray'], k.inputs[0])
        t.links.new(lp.outputs['Is Singular Ray'], k.inputs[1])
        ms = t.nodes.new('ShaderNodeMixShader')
        t.links.new(k.outputs[0], ms.inputs[0])
        t.links.new(d.outputs[0], ms.inputs[1])
        t.links.new(antes, ms.inputs[2])
        t.links.new(ms.outputs[0], o.inputs[0])
        m['simples'] = True


def vidro():
    """Vidro duplo de arquitetura: deixa passar a luz sem cáusticas e reflete por Fresnel."""
    m = bpy.data.materials.new('vidro')
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    o = t.nodes.new('ShaderNodeOutputMaterial')
    tr = t.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs[0].default_value = (.93, .955, .945, 1)
    gl = t.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0
    fr = t.nodes.new('ShaderNodeFresnel')
    fr.inputs[0].default_value = 1.5
    lp = t.nodes.new('ShaderNodeLightPath')
    mu = t.nodes.new('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    t.links.new(fr.outputs[0], mu.inputs[0])
    t.links.new(lp.outputs['Is Camera Ray'], mu.inputs[1])
    mx = t.nodes.new('ShaderNodeMixShader')
    t.links.new(mu.outputs[0], mx.inputs[0])
    t.links.new(tr.outputs[0], mx.inputs[1])
    t.links.new(gl.outputs[0], mx.inputs[2])
    t.links.new(mx.outputs[0], o.inputs[0])
    return m


# ---------------------------------------------------------------- formas

def P(x, y, z):
    return Vector((x, -z, y))


def _obj(nome, me, mats, pos=(0, 0, 0)):
    o = bpy.data.objects.new(nome, me)
    if not me.materials:
        for m in mats if isinstance(mats, (list, tuple)) else [mats]:
            me.materials.append(MT[m] if isinstance(m, str) else m)
    bpy.context.scene.collection.objects.link(o)
    o.location = P(*pos)
    return o


def uv_plana(bm, veio='x'):
    """UV em metros por projeção na face dominante. veio: eixo do código ('x', 'y' ou 'z') que fica ao longo de U."""
    ly = bm.loops.layers.uv.verify()
    e = {'x': 0, 'z': 1, 'y': 2}[veio]
    for f in bm.faces:
        n = max(range(3), key=lambda i: abs(f.normal[i]))
        ax = [i for i in range(3) if i != n]
        if e in ax and ax[0] != e:
            ax.reverse()
        for l in f.loops:
            l[ly].uv = (l.vert.co[ax[0]], l.vert.co[ax[1]])


_malhas = {}


def caixa(nome, x, y, z, mat, ch=.0015, seg=1, veio='x', pivo=None, partilha=None):
    """Caixa entre x=(a, b), y=(a, b), z=(a, b), com chanfro. O objeto fica com a origem no centro (ou no pivô)."""
    c = [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2]
    d = (abs(x[1] - x[0]), abs(z[1] - z[0]), abs(y[1] - y[0]))
    k = None
    if partilha:
        k = (partilha, mat, tuple(round(v, 4) for v in d), ch, seg, veio)
        if k in _malhas:
            return _obj(nome, _malhas[k], mat, c)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=d, verts=bm.verts)
    if ch and min(d) > 2.2 * ch:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=ch, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    bm.normal_update()
    uv_plana(bm, veio)
    if pivo:
        q = P(*c) - P(*pivo)
        bmesh.ops.translate(bm, vec=q, verts=bm.verts)
        c = pivo
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    if seg > 1:
        for p in me.polygons:
            p.use_smooth = True
    if k:
        _malhas[k] = me
    return _obj(nome, me, mat, c)


def malha(nome, vs, fs, mat, pos=(0, 0, 0), suave=True, sub=0, uvs=None):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([P(*v) for v in vs], [], fs)
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if uvs is None:
        uv_plana(bm)
    else:
        ly = bm.loops.layers.uv.verify()
        bm.verts.index_update()
        for f in bm.faces:
            for l in f.loops:
                l[ly].uv = uvs[l.vert.index]
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = suave
    o = _obj(nome, me, mat, pos)
    if sub:
        m = o.modifiers.new('s', 'SUBSURF')
        m.levels = m.render_levels = sub
    return o


def loft(nome, aneis, mat, pos=(0, 0, 0), topo=True, fundo=True, sub=1):
    """Superfície entre anéis fechados com o mesmo número de pontos."""
    k = len(aneis[0])
    vs = [p for a in aneis for p in a]
    fs = [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(len(aneis) - 1) for j in range(k)]
    if fundo:
        fs.append(list(range(k))[::-1])
    if topo:
        fs.append([(len(aneis) - 1) * k + j for j in range(k)])
    return malha(nome, vs, fs, mat, pos, sub=sub)


def anel(a, b, y, n=2.0, k=40, cx=0, cz=0, corte=None):
    """Superelipse no plano horizontal: semi-eixos a (x) e b (z). corte: z máximo (costas planas)."""
    r = []
    for i in range(k):
        t = 2 * math.pi * i / k
        c, s = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** (2 / n), c)
        z = b * math.copysign(abs(s) ** (2 / n), s)
        if corte is not None:
            z = min(z, corte)
        r.append((cx + x, y, cz + z))
    return r


def torno(nome, perfil, mat, pos=(0, 0, 0), k=48, sub=0):
    return loft(nome, [anel(max(r, 1e-4), max(r, 1e-4), h, 2, k) for r, h in perfil], mat, pos, sub=sub)


def aro(nome, r0, r1, esp, mat, pos, k=72):
    """Coroa circular deitada, de r0 a r1."""
    a = [anel(r0, r0, 0, 2, k), anel(r0, r0, esp, 2, k), anel(r1, r1, esp, 2, k), anel(r1, r1, 0, 2, k)]
    return loft(nome, a, mat, pos, topo=False, fundo=False, sub=0)


def tubo(nome, pontos, raio, mat, suave=False, res=8):
    cu = bpy.data.curves.new(nome, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = raio
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    if suave:
        s = cu.splines.new('NURBS')
        s.points.add(len(pontos) - 1)
        for p, q in zip(s.points, pontos):
            p.co = (*P(*q), 1)
        s.use_endpoint_u = True
        s.order_u = min(4, len(pontos))
        s.resolution_u = 12
    else:
        s = cu.splines.new('POLY')
        s.points.add(len(pontos) - 1)
        for p, q in zip(s.points, pontos):
            p.co = (*P(*q), 1)
    o = bpy.data.objects.new(nome, cu)
    cu.materials.append(MT[mat])
    bpy.context.scene.collection.objects.link(o)
    return o


def almofada(nome, dx, dy, dz, mat, pos, rot=(0, 0, 0), semente=0, n=26, vinco=.012, expo=3.0, canto=.0):
    """Almofada cheia: duas faces abauladas (plano x-z, espessura em y) com vincos leves."""
    rng = random.Random(semente)
    f = [(rng.uniform(4, 11), rng.uniform(4, 11), rng.uniform(0, 6.3), rng.uniform(.3, 1)) for _ in range(5)]
    vs, uvs, fs = [], [], []
    for lado in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = 2 * i / n - 1, 2 * j / n - 1
                e = max(0, (1 - abs(u) ** expo) * (1 - abs(v) ** expo)) ** .55
                r = sum(a * math.sin(p * u + q * v + h) for p, q, h, a in f) / 3
                bor = max(abs(u), abs(v)) ** 6
                k = 1 - canto * (1 - abs(u * v) ** 1.5) * bor
                x, z = u * dx / 2 * k, v * dz / 2 * k
                y = lado * (dy / 2 * e + vinco * r * e * .7)
                vs.append((x, y, z))
                uvs.append((x, z))
    N = (n + 1) ** 2
    for s in (0, 1):
        for i in range(n):
            for j in range(n):
                a = s * N + i * (n + 1) + j
                q = [a, a + 1, a + n + 2, a + n + 1]
                fs.append(q if s else q[::-1])
    o = malha(nome, vs, fs, mat, pos, sub=1, uvs=uvs)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()
    o.rotation_euler = (rot[0], rot[2], rot[1])
    return o


def folha(nome, fn, nu, nv, esp, mat, pos=(0, 0, 0), veio=False):
    """Peça curva de espessura constante a partir de uma superfície fn(u, v) com u, v de 0 a 1."""
    vs, uvs, fs = [], [], []
    for i in range(nu + 1):
        for j in range(nv + 1):
            vs.append(fn(i / nu, j / nv))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            fs.append([a, a + 1, a + nv + 2, a + nv + 1])
    ax = [math.dist(fn(0, .5), fn(1, .5)), math.dist(fn(.5, 0), fn(.5, 1))]
    uvs = [((i / nu) * ax[0], (j / nv) * ax[1]) if not veio else ((j / nv) * ax[1], (i / nu) * ax[0]) for i in range(nu + 1) for j in range(nv + 1)]
    o = malha(nome, vs, fs, mat, pos, uvs=uvs)
    m = o.modifiers.new('e', 'SOLIDIFY')
    m.thickness = esp
    m.offset = 0
    b = o.modifiers.new('c', 'BEVEL')
    b.width = min(.004, esp / 3)
    b.segments = 2
    b.limit_method = 'ANGLE'
    return o


# ---------------------------------------------------------------- animação

ANIM = []       # (função, ) chamada com o número da imagem
ALVOS = {}      # pontos para as âncoras: id -> lista


MISTURA = 5     # imagens do clip em que uma peça passa de transparente a cheia; nada aparece de uma imagem para a outra
RITMO = [1.0]   # os movimentos estão escritos em n0 imagens; com n maior correm mais devagar, na mesma ordem
ALFA = {}       # objeto -> quanto dele já se vê, de 0 a 1


def suave(p):
    """Arranca e trava devagar: a 15 imagens por segundo um arranque brusco lê-se como tremor."""
    p = max(0.0, min(1.0, p))
    return p * p * p * (p * (6 * p - 15) + 10)


def opaco(o, a):
    """a: 0 invisível, 1 cheio. A mistura faz-se com várias passagens: em cada uma a peça ou está ou não está (ver estado e traca)."""
    ALFA[o] = a


def _com_filhos(objs):
    r = []
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        r += [o, *o.children_recursive]
    return r


def entra(objs, t0, dur, off=(0, .25, 0), tilt=0.0, escura=False):
    """As peças surgem em t0 deslocadas de off, em mistura, e assentam em dur imagens. Leva os filhos.
    escura: peça escura sobre fundo claro. A mistura faz-se em luz, onde o escuro só se nota no fim; a curva reparte-o por igual."""
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        b, r = o.location.copy(), o.rotation_euler.copy()
        q = P(*off)

        def f(t, o=o, b=b, r=r, q=q):
            k = (t - t0) / RITMO[0] + 1                       # imagens do clip desde que a peça começa a ver-se
            a = max(0.0, min(1.0, k / (MISTURA + 1)))
            if escura:
                a = 1 - (1 - a) ** 2.2
            for x in _com_filhos(o):
                opaco(x, a)
            if a > 0:
                e = suave(k / (dur / RITMO[0] + 1))
                o.location = b + q * (1 - e)
                o.rotation_euler = (r[0] + tilt * (1 - e), r[1], r[2])
        ANIM.append(f)


def cresce(o, t0, dur, eixo):
    """A peça estende-se a partir do pivô (rodapés). eixo do Blender: 0 x, 1 z do código."""
    def f(t):
        o.hide_render = t < t0
        s = [1, 1, 1]
        s[eixo] = max(.001, suave(((t - t0) / RITMO[0] + 1) / (dur / RITMO[0] + 1)))
        o.scale = s
    ANIM.append(f)


def pinta(mats, t0, dur):
    def f(t):
        p = max(0.0, min(1.0, (t - t0 + 1) / dur))
        for m in mats:
            MT[m].node_tree.nodes['pintura'].outputs[0].default_value = p
    ANIM.append(f)


def some(objs, t1):
    """As peças misturam-se com o fundo e já não se veem em t1."""
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        ANIM.append(lambda t, o=o: opaco(o, max(0.0, min(1.0, (t1 - t) / RITMO[0] / (MISTURA + 1)))))


def alvo(cap, rotulo, material, detalhe, ponto):
    ALVOS.setdefault(cap, []).append((rotulo, material, detalhe, P(*ponto)))


# ---------------------------------------------------------------- casa

def casca(geo, vaos, mats_obra=True, teto=True):
    """Paredes, lajes, fachada, varanda e exterior do T2 da frente, no piso PISO. vaos: índices dos vãos abertos (de 4 a 7)."""
    y0 = PP * PISO
    par, fac = ('parede', 'parede-fachada') if mats_obra else ('tinta', 'tinta')
    cx = [k for k in geo['caixas'] if k['f'] in (PISO, PISO + 1, 0, 4)]
    for k in cx:
        x, y, z = k['x'], [v - y0 for v in k['y']], k['z']
        if k['id'].startswith('T2-frente-p%d-parede' % PISO):
            caixa(k['id'], x, (-.012, 2.72), z, par, 0)
        elif k['id'].startswith('T2-tras-p%d-parede-13' % PISO) or (k['id'].startswith('nucleo-p%d' % PISO) and k['z'][1] > 1.1):
            caixa(k['id'], x, (-.012, 2.905), z, par, 0)
        elif k['id'] == 'central-frente-p%d' % PISO:
            caixa(k['id'], x, (-.012, 2.905), z, par, 0)
        elif k['id'].startswith('central-frente') and 'varanda' in k['id'] and k['f'] == PISO:
            caixa(k['id'], x, y, z, 'painel', .004)
        elif k['id'] in ('laje-p%d' % PISO, 'laje-p%d' % (PISO + 1)):
            topo = k['f'] != PISO
            # laje de betão; a varanda tem acabamento próprio e o teto exterior é branco
            caixa(k['id'], (-1.6, 9.8), (y[0], y[1] - .012), (0, Z_EXT - .02), 'betao', 0)
            caixa(k['id'] + '-varanda', (-1.6, 9.8), (y[0], y[1] - .03), (Z_EXT - .02, 8.80), 'branco-ext' if topo else 'varanda', .004)
    caixa('empena', (9.6, 9.8), (-1.0, 4.0), (0, 8.8), 'painel', 0)
    if mats_obra:                                                      # juntas das lajes alveolares, à vista antes do teto falso
        for zj in geo['dados']['juntasLaje'] if 'dados' in geo else (1.4, 2.6, 3.8, 5, 6.2, 7.4):
            if 1.4 <= zj < Z_INT:
                caixa('junta-laje', (-1.4, 9.6), (SOBLAJE - .003, SOBLAJE + .01), (zj - .008, zj + .008), 'sombra', 0)
    # fachada recuada: panos entre vãos e vergas
    todos = {4: (-.7, .2), 5: (.7, 1.6), 6: (3.7, 4.6), 7: (6.7, 7.6)}
    ab = [todos[i] for i in sorted(vaos)]
    cortes = [-1.4] + [v for a in ab for v in a] + [9.6]
    for i in range(0, len(cortes), 2):
        caixa('fachada', (cortes[i], cortes[i + 1]), (-.012, SOBLAJE), (Z_INT, Z_EXT - .012), fac, 0)
        caixa('fachada-ext', (cortes[i] - (0 if i == 0 else 0), cortes[i + 1]), (-.02, SOBLAJE), (Z_EXT - .012, Z_EXT), 'branco-ext', 0)
    for a in ab:
        caixa('verga', a, (2.60, SOBLAJE), (Z_INT, Z_EXT - .012), fac, 0)
        caixa('verga-ext', a, (2.60, SOBLAJE), (Z_EXT - .012, Z_EXT), 'branco-ext', 0)
        porta_sacada(a)
        portal(a)
    # postes e rede, do projeto
    for k in geo['caixas']:
        if k['parte'] == 'poste' and k['z'][0] > 0 and k['x'][1] > -1.8:
            caixa(k['id'], k['x'], (-1.2, 3.6), k['z'], 'aluminio', .002, partilha='poste')
    for b in (0, 1):
        rede((-1.4, 9.6), PP * b - .33, 1.5, 8.865, 8.895)


def casca_cortada(geo, corte=CORTE):
    """Casa de bonecas: as paredes do T2 da frente, interiores e exteriores, cortadas à cota corte, a laje do chão, a varanda com os postes
    e a rede, e os caixilhos das portas de sacada até ao corte. Sem teto nem laje de cima; o topo das paredes é branco, como numa planta
    cortada. As paredes do núcleo entram só pelo lado do T2, com o vão da porta de entrada; à volta do duche e do arrumo seguem-se as
    folhas, como em banho()."""
    ya = -.012

    def parede(nome, x, z, mat='tinta', y=(ya, corte)):
        x, z = sorted(x), sorted(z)
        if x[1] - x[0] < .004 or z[1] - z[0] < .004:
            return None
        o = caixa(nome, x, y, z, mat, 0)
        if mat == 'painel':                                             # tampa branca no painel cinzento, para o corte ser todo igual
            caixa(nome + '-corte', x, (corte - .012, corte), z, 'tinta', 0)
        return o
    try:
        entrada = next(p['x'] for p in geo['dados']['nucleo']['portas'] if p['fracao'] == 'T2-frente')
    except (KeyError, StopIteration):
        entrada = (-1.125, -.225)
    for k in geo['caixas']:
        i, x, z = k['id'], list(k['x']), list(k['z'])
        if i == 'laje-p%d' % PISO:
            y = [v - PP * PISO for v in k['y']]
            caixa(i, (-1.6, 9.8), (y[0], y[1] - .012), (-.105, Z_EXT - .02), 'betao', 0)
            caixa(i + '-varanda', (-1.6, 9.8), (y[0], y[1] - .03), (Z_EXT - .02, 8.80), 'varanda', .004)
        elif k['f'] != PISO:
            continue
        elif i.startswith('T2-frente-p%d-parede' % PISO):
            n = i.rsplit('-', 1)[1]
            if n in ('7', '10', '11'):                                  # corete e forra da geometria mestre: aqui é o nicho do duche
                continue
            if n == '3':                                                # sobrepõe-se à parede 1: faces coincidentes dão manchas pretas
                x[0] = max(x[0], 3.6)
            parede(i, x, z)
        elif i.startswith('T2-tras-p%d-parede-13' % PISO) or i == 'central-frente-p%d' % PISO:
            parede(i, x, z)
        elif i.startswith('central-frente') and 'varanda' in i:
            parede(i, x, z, 'painel')
        elif i.startswith('nucleo-p%d' % PISO) and k['z'][1] > 1.1:
            x = [max(x[0], -1.6), min(x[1], 5.3)]
            if x[1] - x[0] < .004:                                      # fora do lado do T2 (elevador, patamar)
                continue
            z = [max(z[0], -.105 if x[0] >= 5.0 else 1.19), z[1]]     # a parede da escada fecha o arrumo; as outras só o lado da casa
            if x[0] < entrada[1] and x[1] > entrada[0] and z[0] > 1.1:
                parede(i, (x[0], entrada[0]), z)
                parede(i, (entrada[1], x[1]), z)
            else:
                parede(i, x, z)
    # (as paredes vêm numeradas a partir de 1 pela ordem da geometria mestre; a 13 do T2 de trás é a parede entre as duas casas, depois de
    #  sair a divisória da cozinha, decisão do cliente de 27 dez 2026)
    # casa de banho e arrumo como nas folhas (ver banho): nicho do duche aberto para a casa de banho, ombreiras da porta
    for n, x, z in (('ombreira-n', (7.7, 7.815), (.105, .285)), ('nicho-n', (6.9, 7.7), (.105, .285)), ('nicho-o', (6.9, 7.015), (.285, 1.3)),
                    ('nicho-s', (7.015, 7.7), (1.285, 1.3)), ('ombreira-a', (7.7, 7.815), (1.285, 1.525))):
        parede(n, x, z)
    parede('empena', (9.6, 9.8), (-.105, 8.8), 'painel')
    parede('central-fachada', (-1.6, -1.4), (Z_INT, Z_EXT))             # a parede central entre a fachada e o painel da varanda
    caixa('empena-int', (9.588, 9.602), (ya, corte - .012), (.105, Z_INT), 'tinta', 0)
    # fachada recuada: panos entre os quatro vãos, caixilhos cortados, sem vergas
    todos = {4: (-.7, .2), 5: (.7, 1.6), 6: (3.7, 4.6), 7: (6.7, 7.6)}
    ab = [todos[i] for i in sorted(todos)]
    cortes = [-1.4] + [v for a in ab for v in a] + [9.6]
    for i in range(0, len(cortes), 2):
        caixa('fachada', (cortes[i], cortes[i + 1]), (ya, corte), (Z_INT, Z_EXT - .012), 'tinta', 0)
        caixa('fachada-ext', (cortes[i], cortes[i + 1]), (-.02, corte), (Z_EXT - .012, Z_EXT), 'branco-ext', 0)
    for a in ab:
        porta_sacada(a, corte)
    # postes e rede da varanda, só neste piso
    for k in geo['caixas']:
        if k['parte'] == 'poste' and k['z'][0] > 0 and k['x'][1] > -1.8:
            caixa(k['id'], k['x'], (-.33, corte), k['z'], 'aluminio', .002, partilha='poste')
    rede((-1.4, 9.6), -.33, 1.5, 8.865, 8.895)


def rede(x, y0, h, z0, z1):
    """Módulos de guarda de 1,00 m com aro, iguais aos da cena exterior (base.py): perfis verticais de 30 x 30 mm com vão livre de
    9,5 cm (decisão do cliente de 30 dez 2026, em vez da quadrícula de 5 cm); com POLI_GUARDA=malha, a rede anterior."""
    k = 'rede-modulo'
    if k not in _malhas:
        bm = bmesh.new()

        def barra(a, b, c, d, e, f):
            r = bmesh.ops.create_cube(bm, size=1)['verts']
            bmesh.ops.scale(bm, vec=(b - a, d - c, f - e), verts=r)
            bmesh.ops.translate(bm, vec=((a + b) / 2, (c + d) / 2, (e + f) / 2), verts=r)
        if os.environ.get('POLI_GUARDA', 'barras') == 'malha':
            e = .0025
            for i in range(1, 20):
                barra(i * .05 - e, i * .05 + e, -.0075, .0075, .01, h - .01)
            for i in range(1, int(round(h / .05))):
                barra(.01, .99, -.0075, .0075, i * .05 - e, i * .05 + e)
        else:
            for i in range(1, 8):
                barra(i * .125 - .015, i * .125 + .015, -.015, .015, .02, h - .02)
        for a in ((.0, .02, -.015, .015, 0, h), (.98, 1.0, -.015, .015, 0, h), (0, 1, -.015, .015, 0, .02), (0, 1, -.015, .015, h - .02, h)):
            barra(*a)
        me = bpy.data.meshes.new(k)
        bm.to_mesh(me)
        bm.free()
        _malhas[k] = me
    for i in range(int(round(x[1] - x[0]))):
        _obj('rede', _malhas[k], 'aluminio', (x[0] + i, y0, (z0 + z1) / 2))


def cortada(corte):
    """Devolve uma caixa() que não constrói acima da cota corte: o que começa acima não existe, o que a atravessa fica cortado.
    Com corte None é a própria caixa()."""
    if corte is None:
        return caixa

    def f(nome, x, y, z, mat, ch=.0015, seg=1, veio='x', pivo=None, partilha=None):
        if y[0] >= corte - 1e-6:
            return None
        return caixa(nome, x, (y[0], min(y[1], corte)), z, mat, ch, seg, veio, pivo, partilha)
    return f


def porta_sacada(a, corte=None):
    """Caixilho de alumínio natural de um batente, com vidro duplo, à face de fora da parede. corte: cota do corte da casa inteira."""
    x0, x1 = a
    za, zb = 7.575, 7.645
    e = .048
    cx = cortada(corte)
    for n, x, y in (('l', (x0, x0 + e), (0, 2.6)), ('r', (x1 - e, x1), (0, 2.6)), ('t', (x0 + e, x1 - e), (2.6 - e, 2.6)), ('b', (x0 + e, x1 - e), (0, .03))):
        cx('aro-' + n, x, y, (za, zb), 'aluminio', .0015)
    # folha
    f0, f1, zc, zd = x0 + e - .008, x1 - e + .008, za - .012, zb - .02
    s = .068
    for n, x, y in (('l', (f0, f0 + s), (.024, 2.56)), ('r', (f1 - s, f1), (.024, 2.56)), ('t', (f0 + s, f1 - s), (2.56 - s, 2.56)), ('b', (f0 + s, f1 - s), (.024, .024 + s + .02))):
        cx('folha-' + n, x, y, (zc, zd), 'aluminio', .0025)
    vx, vy = (f0 + s - .004, f1 - s + .004), (.024 + s + .016, 2.56 - s + .004)
    topo = corte is None or vy[1] <= corte
    if not topo:
        vy = (vy[0], corte)
    for z in (zc + .018, zd - .012):
        malha('vidro', [(vx[0], vy[0], z), (vx[1], vy[0], z), (vx[1], vy[1], z), (vx[0], vy[1], z)], [[0, 1, 2, 3]], 'vidro', suave=False)
    for n, x, y in (('l', (f0 + s - .001, f0 + s + .006), vy), ('r', (f1 - s - .006, f1 - s + .001), vy), ('t', vx, (vy[1] - .008, vy[1])), ('b', vx, (vy[0], vy[0] + .008))):
        if n == 't' and not topo:
            continue
        caixa('vedante-' + n, x, y, (zc + .004, zd - .004), 'borracha', 0)
    # puxador
    hx = f0 + s / 2
    caixa('puxador-base', (hx - .015, hx + .015), (.98, 1.12), (zc - .010, zc), 'aluminio', .003, 2)
    tubo('puxador', [(hx, 1.07, zc - .008), (hx, 1.07, zc - .045)], .009, 'aluminio')
    caixa('puxador-manipulo', (hx - .011, hx + .011), (.955, 1.082), (zc - .056, zc - .040), 'aluminio', .005, 3)
    # soleira
    caixa('soleira', (x0, x1), (-.012, 0), (Z_INT, za + .01), 'aluminio', .001)


def portal(a, y=(0, 2.6), z=7.56):
    l = bpy.data.lights.new('portal', 'AREA')
    l.shape = 'RECTANGLE'
    l.size, l.size_y = a[1] - a[0], y[1] - y[0]
    l.cycles.is_portal = True
    o = bpy.data.objects.new('portal', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = P((a[0] + a[1]) / 2, (y[0] + y[1]) / 2, z)
    o.rotation_euler = (math.radians(90), 0, math.radians(180))      # emite para -z do código (para dentro)
    o.rotation_euler = (P(0, 0, -1)).to_track_quat('-Z', 'Y').to_euler()


# setor da panorâmica exterior, em graus: rumo a partir da fachada (positivo para +x) e altura; pixéis por grau
VISTA = {'rumo': (-32, 32), 'altura': (-30, 26), 'ppg': 20, 'olhos': (2.6, PP + 1.42, 3.0), 'sol': (-36, 36), 'amostras': 48}

FUNDO = 3.8     # claridade do exterior visto de dentro, com a exposição do capítulo já descontada


def vista_exterior(fios=0):
    """A frente do edifício vista da altura dos olhos no piso 1: a mesma envolvente das imagens exteriores (base.py), sem o edifício.
    Traça-se uma vez, fica em ativos/interiores-gerados e só a câmara a vê; para refazer, apagar o ficheiro."""
    p = os.path.join(CACHE, 'vista-frente-v1.exr')
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run([sys.executable, os.path.abspath(__file__), '--vista', p, '--fios', str(fios)], check=True)
    return p


def traca_vista(destino, fios=0):
    """Corre num processo à parte, porque base.py monta a sua própria cena. $POLI_BASE: pasta de outra cópia de base.py."""
    os.environ.setdefault('POLI_OBRA', TRAB)
    sys.path.insert(0, os.environ.get('POLI_BASE') or AQUI)
    import base as B
    sc = B.preparar('final', threads=fios)
    B.carregar_edificio(interior=False, acabamentos=False)
    casa = list(bpy.data.objects)
    B.luz('tarde', azimute=VISTA['sol'][0], elevacao=VISTA['sol'][1])
    B.terreno()
    for o in casa:
        o.hide_render = True
    cd = bpy.data.cameras.new('vista')
    o = bpy.data.objects.new('vista', cd)
    sc.collection.objects.link(o)
    sc.camera = o
    o.location = P(*VISTA['olhos'])
    o.rotation_euler = P(0, 0, 1).to_track_quat('-Z', 'Y').to_euler()
    cd.type, cd.panorama_type, cd.clip_end = 'PANO', 'EQUIRECTANGULAR', 5000
    # a câmara olha para +z do projeto, com +x à esquerda
    (r0, r1), (a0, a1) = VISTA['rumo'], VISTA['altura']
    cd.longitude_min, cd.longitude_max, cd.latitude_min, cd.latitude_max = (math.radians(v) for v in (-r1, -r0, a0, a1))
    r = sc.render
    r.resolution_x, r.resolution_y = int((r1 - r0) * VISTA['ppg']), int((a1 - a0) * VISTA['ppg'])
    sc.cycles.samples = VISTA['amostras']
    im = r.image_settings
    if hasattr(im, 'media_type'):
        im.media_type = 'IMAGE'
    im.file_format, im.color_mode, im.color_depth = 'OPEN_EXR', 'RGB', '16'
    r.filepath = destino[:-4] + '.parte.exr'
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(r.filepath, destino)
    print('VISTA %dx%d %.1f s' % (r.resolution_x, r.resolution_y, time.time() - t), flush=True)


def fundo_visivel(ganho, desfoque=.11):
    """Troca, só para a câmara, a fotografia do céu pela panorâmica da frente do edifício. desfoque em graus."""
    im = bpy.data.images.load(vista_exterior(), check_existing=True)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[..., :3]
    # desfocado de quem foca o interior: três médias em caixa valem uma gaussiana
    r = max(1, round(desfoque * VISTA['ppg']))
    for _ in range(3):
        a = _media_caixa(np.minimum(a, 6), r)
    b = np.ones((h, w, 4), np.float32)
    b[..., :3] = a * np.array([1.046, .995, .923], np.float32) * ganho      # o mesmo equilíbrio de brancos das imagens exteriores
    g = bpy.data.images.new('vista', w, h, float_buffer=True, is_data=False)
    g.colorspace_settings.name = im.colorspace_settings.name
    g.pixels.foreach_set(b.ravel())
    g.pack()
    t = bpy.context.scene.world.node_tree
    s = Nos.__new__(Nos)
    s.t = t
    sai = next(n for n in t.nodes if n.type == 'OUTPUT_WORLD')
    antes = sai.inputs[0].links[0].from_socket
    d = s.n('SeparateXYZ')
    s.l(s.n('TexCoord').outputs['Generated'], d.inputs[0])
    (r0, r1), (a0, a1) = VISTA['rumo'], VISTA['altura']
    # direção do raio (Blender): rumo = atan2(x, -y), positivo para +x, que na panorâmica fica à esquerda
    rumo = s.mat('ARCTAN2', d.outputs[0], s.mat('MULTIPLY', d.outputs[1], -1.0))
    alt = s.mat('ARCSINE', d.outputs[2])
    c = s.n('CombineXYZ')
    s.l(s.mat('DIVIDE', s.mat('SUBTRACT', math.radians(r1), rumo), math.radians(r1 - r0)), c.inputs[0])
    s.l(s.mat('DIVIDE', s.mat('SUBTRACT', alt, math.radians(a0)), math.radians(a1 - a0)), c.inputs[1])
    x = s.n('TexImage', image=g, extension='EXTEND')
    s.l(c.outputs[0], x.inputs[0])
    bg = s.n('Background')
    s.l(x.outputs[0], bg.inputs[0])
    m = s.n('MixShader')
    s.l(s.n('LightPath').outputs['Is Camera Ray'], m.inputs[0])
    s.l(antes, m.inputs[1])
    s.l(bg.outputs[0], m.inputs[2])
    s.l(m.outputs[0], sai.inputs[0])


def fundo_liso(cor, ganho=1.0):
    """Troca, só para a câmara, a fotografia do céu por uma cor lisa (casa inteira: fundo neutro à volta do modelo cortado)."""
    t = bpy.context.scene.world.node_tree
    s = Nos.__new__(Nos)
    s.t = t
    sai = next(n for n in t.nodes if n.type == 'OUTPUT_WORLD')
    antes = sai.inputs[0].links[0].from_socket
    bg = s.n('Background')
    bg.inputs[0].default_value = (*(v * ganho for v in lin(cor)), 1)
    m = s.n('MixShader')
    s.l(s.n('LightPath').outputs['Is Camera Ray'], m.inputs[0])
    s.l(antes, m.inputs[1])
    s.l(bg.outputs[0], m.inputs[2])
    s.l(m.outputs[0], sai.inputs[0])


def mundo(forca=1.0, rot=0.0, sol=(38, 36), forca_sol=4.0, ident='je_gray_park', satura=1.0):
    """Céu e paisagem de uma fotografia panorâmica CC0, sem o sol dela, e um sol à parte.
    sol: (rumo a partir da normal da fachada, positivo para -x; altura) em graus."""
    sc = bpy.context.scene
    d = ficheiros(ident)['hdri']['4k']['hdr']['url']
    p = descarrega(d, os.path.join(ATIVOS, ident, ident + '_4k.hdr'))
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    t = w.node_tree
    bg = next(n for n in t.nodes if n.type == 'BACKGROUND')
    e = t.nodes.new('ShaderNodeTexEnvironment')
    e.image = bpy.data.images.load(p, check_existing=True)
    mp = t.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
    tc = t.nodes.new('ShaderNodeTexCoord')
    t.links.new(tc.outputs['Generated'], mp.inputs[0])
    t.links.new(mp.outputs[0], e.inputs[0])
    v = t.nodes.new('ShaderNodeVectorMath')
    v.operation = 'MINIMUM'
    v.inputs[1].default_value = (1.2, 1.25, 1.35)
    t.links.new(e.outputs[0], v.inputs[0])
    h = t.nodes.new('ShaderNodeHueSaturation')
    h.inputs['Saturation'].default_value = satura
    t.links.new(v.outputs[0], h.inputs['Color'])
    t.links.new(h.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = forca
    w.cycles.sampling_method = 'MANUAL'
    w.cycles.sample_map_resolution = 1024
    if forca_sol:
        l = bpy.data.lights.new('sol', 'SUN')
        l.energy = forca_sol
        l.angle = math.radians(.9)
        l.color = (1, .945, .86)
        o = bpy.data.objects.new('sol', l)
        sc.collection.objects.link(o)
        az, el = map(math.radians, sol)
        dire = P(-math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el))
        o.rotation_euler = dire.to_track_quat('Z', 'Y').to_euler()


def luz_area(nome, pos, para, tam, watts, cor=(1, 1, 1), visivel=False, espalha=180):
    l = bpy.data.lights.new(nome, 'AREA')
    l.shape = 'RECTANGLE'
    l.size, l.size_y = tam
    l.energy = watts
    l.color = cor
    l.spread = math.radians(espalha)
    o = bpy.data.objects.new(nome, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = P(*pos)
    o.rotation_euler = (P(*para) - P(*pos)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = visivel
    o.visible_glossy = visivel
    return o


# ---------------------------------------------------------------- revestimentos

def ladrilho_malha(nome, a, b, esp, junta, mat, mj, ch=.0008):
    """Peça a x b (já com junta) deitada: topo em y = 0, centro na origem, com a junta à volta 0,8 mm abaixo."""
    k = (nome, round(a, 4), round(b, 4))
    if k in _malhas:
        return _malhas[k]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(a - junta, b - junta, esp), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, -esp / 2), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(v.co.z > -1e-5 for v in e.verts)], offset=ch, segments=1, affect='EDGES')
    r = bmesh.ops.create_cube(bm, size=1)['verts']
    base = {f for v in r for f in v.link_faces}
    bmesh.ops.scale(bm, vec=(a, b, esp - .001), verts=r)
    bmesh.ops.translate(bm, vec=(0, 0, -(esp + .001) / 2), verts=r)
    bm.normal_update()
    uv_plana(bm)
    for f in base:
        f.material_index = 1
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MT[mat])
    me.materials.append(MT[mj])
    _malhas[k] = me
    return me


def pavimento(x, z, ox, oz, mod=.6, nome='gres', junta=.0024, fora=()):
    """Grés 60 x 60 com as juntas alinhadas em (ox, oz). Corta as peças pelos limites. Devolve [(objeto, coluna, fiada)]."""
    r = []
    i0, i1 = math.floor((x[0] - ox) / mod + 1e-6), math.ceil((x[1] - ox) / mod - 1e-6)
    j0, j1 = math.floor((oz - z[1]) / mod + 1e-6), math.ceil((oz - z[0]) / mod - 1e-6)
    for j in range(j0, j1):
        for i in range(i0, i1):
            xa, xb = max(x[0], ox + i * mod), min(x[1], ox + (i + 1) * mod)
            zb, za = min(z[1], oz - j * mod), max(z[0], oz - (j + 1) * mod)
            if xb - xa < .012 or zb - za < .012 or any(f[0] < (xa + xb) / 2 < f[1] and f[2] < (za + zb) / 2 < f[3] for f in fora):
                continue
            me = ladrilho_malha(nome, xb - xa, zb - za, .010, junta, 'gres', 'junta')
            r.append((_obj('gres', me, 'gres', ((xa + xb) / 2, 0, (za + zb) / 2)), i, j))
    return r


def azulejo(face, u, y, ou, oy, larg=.6, alt=.3, prof=0.0, mat='ceramico', mj='junta-branca', junta=.0022, esp=.009, fora=()):
    """Cerâmico de parede. face: ('x', x, sinal) ou ('z', z, sinal), sinal = para onde olha. u: limites ao longo da parede.
    Devolve [(objeto, coluna, fiada)]."""
    r = []
    eixo, c, s = face
    for j in range(math.floor((y[0] - oy) / alt + 1e-6), math.ceil((y[1] - oy) / alt - 1e-6)):
        for i in range(math.floor((u[0] - ou) / larg + 1e-6), math.ceil((u[1] - ou) / larg - 1e-6)):
            ua, ub = max(u[0], ou + i * larg), min(u[1], ou + (i + 1) * larg)
            ya, yb = max(y[0], oy + j * alt), min(y[1], oy + (j + 1) * alt)
            if ub - ua < .012 or yb - ya < .012:
                continue
            me = ladrilho_malha('cer-' + mat, ub - ua, yb - ya, esp, junta, mat, mj, .0006)
            um, ym = (ua + ub) / 2, (ya + yb) / 2
            q = c + s * (esp + prof)
            o = _obj('ceramico', me, mat, (q, ym, um) if eixo == 'x' else (um, ym, q))
            # normal local +Z do Blender passa a olhar para o compartimento, com o lado comprido na horizontal
            if eixo == 'z':
                o.rotation_euler = (math.radians(-90 if s < 0 else 90), 0, 0) if s > 0 else (math.radians(90), 0, math.radians(180))
                n = P(0, 0, s)
            else:
                n = P(s, 0, 0)
            up = Vector((0, 0, 1))
            lado = up.cross(n)
            o.rotation_euler = Matrix((lado, up, n)).transposed().to_euler()
            r.append((o, i, j))
    return r


def rodape(nome, a, b, normal, mat='rodape', alt=.10, esp=.014, base=0.0):
    """Rodapé entre dois pontos de planta (x, z), encostado à parede, a sair para o lado da normal (nx, nz)."""
    (xa, za), (xb, zb) = a, b
    nx, nz = normal
    x = sorted((xa, xb)) if nx == 0 else sorted((xa, xa + nx * esp))
    z = sorted((za, zb)) if nz == 0 else sorted((za, za + nz * esp))
    return caixa(nome, x, (base, base + alt), z, mat, .003 if mat == 'rodape' else .001, 2 if mat == 'rodape' else 1, veio='x' if nx == 0 else 'z',
                 pivo=(xa if nx == 0 else x[0], base, za if nz == 0 else z[0]))


def tomada(x, y, z, normal, n=1, inter=False):
    """Aparelhagem branca lisa: tomada (com o fundo redondo) ou interruptor."""
    r = []
    for i in range(n):
        d = (i - (n - 1) / 2) * .071
        if normal in ('-z', '+z'):
            s = -1 if normal == '-z' else 1
            r.append(caixa('aparelho', (x + d - .040, x + d + .040), (y - .040, y + .040), sorted((z, z + s * .009)), 'plastico', .002, 2))
            r.append(caixa('tecla', (x + d - .027, x + d + .027), (y - .027, y + .027), sorted((z + s * .008, z + s * .0115)), 'plastico', .0015, 1))
        else:
            s = -1 if normal == '-x' else 1
            r.append(caixa('aparelho', sorted((x, x + s * .009)), (y - .040, y + .040), (z + d - .040, z + d + .040), 'plastico', .002, 2))
            r.append(caixa('tecla', sorted((x + s * .008, x + s * .0115)), (y - .027, y + .027), (z + d - .027, z + d + .027), 'plastico', .0015, 1))
    return r


# ---------------------------------------------------------------- mobiliário indicativo

def cadeira(x, z, frente, mat='carvalho', semente=0):
    """Cadeira simples de madeira. (x, z) é o centro do assento, frente é a direção para onde se senta: '+z', '-z', '+x', '-x'."""
    e = bpy.data.objects.new('cadeira', None)
    bpy.context.scene.collection.objects.link(e)
    ps = []
    # no referencial da cadeira: frente = +z
    for sx in (-1, 1):
        ps.append(loft('perna', [[(sx * (.180 + .012 * (1 - t)) + a * .5 * (.026 + .010 * t), .445 * t, .175 + .012 * (1 - t) + b * .5 * (.026 + .010 * t))
                                  for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in (0, .5, 1)], mat, sub=0))
        ps.append(loft('perna', [[(sx * .180 + a * .5 * .030, y, q + b * .5 * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                                 for y, q, w in ((0, -.205, .028), (.44, -.180, .036), (.62, -.196, .032), (.84, -.236, .024))], mat, sub=0))
    for o in ps:
        bv = o.modifiers.new('c', 'BEVEL')
        bv.width, bv.segments, bv.limit_method = .004, 2, 'ANGLE'
        for p in o.data.polygons:
            p.use_smooth = True
    ps.append(folha('assento', lambda u, v: ((u - .5) * .43, .455 - .012 * math.cos(math.pi * (u - .5)) * (1 if v > .12 else .6), -.195 + v * .42), 12, 8, .020, mat))
    for y0, y1 in ((.60, .68), (.745, .825)):
        ps.append(folha('costas', lambda u, v, y0=y0, y1=y1: ((u - .5) * .375, y0 + (y1 - y0) * v, -.196 - (y0 + (y1 - y0) * v - .62) * .185 - .028 * math.cos(math.pi * (u - .5))), 14, 3, .014, mat))
    for z0 in (-.165, .160):
        ps.append(caixa('travessa', (-.17, .17), (.385, .435), (z0 - .009, z0 + .009), mat, .002))
    for sx in (-1, 1):
        ps.append(caixa('travessa', (sx * .18 - .009, sx * .18 + .009), (.385, .435), (-.17, .165), mat, .002, veio='z'))
    for o in ps:
        o.parent = e
    e.location = P(x, 0, z)
    e.rotation_euler = (0, 0, {'+z': 0, '-x': -math.pi / 2, '-z': math.pi, '+x': math.pi / 2}[frente] + random.Random(semente).uniform(-.05, .05))
    return e, ps


def mesa(x, z, alt=.75, tampo=.028, perna=.05, mat='carvalho', veio='x'):
    ps = [caixa('mesa-tampo', x, (alt - tampo, alt), z, mat, .003, 2, veio=veio)]
    m = .045
    for a in (0, 1):
        for b in (0, 1):
            px = x[0] + m if a == 0 else x[1] - m
            pz = z[0] + m if b == 0 else z[1] - m
            sx, sz = (1, -1)[a], (1, -1)[b]
            ps.append(loft('mesa-perna', [[(px + sx * (t[0] * w), y, pz + sz * (t[1] * w)) for t in ((0, 0), (1, 0), (1, 1), (0, 1))] for y, w in ((0, perna * .62), (alt - tampo, perna))], mat, sub=0))
    ps.append(caixa('mesa-aro', (x[0] + m + .01, x[1] - m - .01), (alt - tampo - .07, alt - tampo), (z[0] + m + .008, z[0] + m + .028), mat, .001))
    ps.append(caixa('mesa-aro', (x[0] + m + .01, x[1] - m - .01), (alt - tampo - .07, alt - tampo), (z[1] - m - .028, z[1] - m - .008), mat, .001))
    ps.append(caixa('mesa-aro', (x[0] + m + .008, x[0] + m + .028), (alt - tampo - .07, alt - tampo), (z[0] + m + .01, z[1] - m - .01), mat, .001, veio='z'))
    ps.append(caixa('mesa-aro', (x[1] - m - .028, x[1] - m - .008), (alt - tampo - .07, alt - tampo), (z[0] + m + .01, z[1] - m - .01), mat, .001, veio='z'))
    return ps


def sofa(x, z, frente=1, mat='tecido-sofa'):
    """Sofá de linhas direitas entre x=(a, b) e z=(costas, frente), virado para +z."""
    a, b = x
    c, d = z
    ps = []
    br = .15
    ps.append(caixa('sofa-base', (a + .02, b - .02), (.12, .30), (c + .03, d - .03), mat, .02, 3))
    ps.append(caixa('sofa-costas', (a + br - .01, b - br + .01), (.14, .78), (c, c + .17), mat, .045, 4))
    for u in ((a, a + br), (b - br, b)):
        ps.append(caixa('sofa-braco', u, (.12, .60), (c + .01, d - .01), mat, .04, 4, veio='z'))
    w = (b - a - 2 * br) / 2
    for i in range(2):
        m = a + br + w * (i + .5)
        ps.append(almofada('sofa-assento', w * .995, .17, d - c - .17, mat, (m, .375, (c + d) / 2 + .085), semente=i, vinco=.006, expo=9))
        ps.append(almofada('sofa-encosto', w * .985, .19, .46, mat, (m, .635, c + .245), rot=(math.radians(-80), 0, 0), semente=i + 5, vinco=.010, expo=6))
    for u in (a + .08, b - .08):
        for v in (c + .08, d - .08):
            ps.append(caixa('sofa-pe', (u - .018, u + .018), (0, .125), (v - .018, v + .018), 'carvalho-escuro', .003, veio='y'))
    return ps


def planta(x, z, altura, rot=0.0):
    b4 = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=modelo('potted_plant_02', '1k'))
    n = [o for o in bpy.data.objects if o not in b4]
    e = bpy.data.objects.new('planta', None)
    bpy.context.scene.collection.objects.link(e)
    for o in n:
        if o.parent is None:
            o.parent = e
    k = altura / .84
    e.scale = (k,) * 3
    e.location = P(x, 0, z)
    e.rotation_euler = (0, 0, rot)
    for o in n:
        if o.type == 'MESH' and 'pot' in o.name.split('_')[-1]:
            o.data.materials.clear()
            o.data.materials.append(MT['ceramica-cinza'])
    return e, [o for o in n if o.type == 'MESH']


def split(x, y, z):
    """Unidade interior de ar condicionado, encostada à parede de fachada (z), virada para dentro."""
    x0, x1 = x
    perfil = [(.0, .0), (.10, .0), (.165, .035), (.195, .10), (.198, .24), (.188, .285), (.17, .293), (.0, .293)]
    vs = [(xx, y + h, z - d) for xx in (x0, x1) for d, h in perfil]
    k = len(perfil)
    fs = [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)] + [list(range(k)), list(range(k, 2 * k))[::-1]]
    o = malha('split', vs, fs, 'plastico', suave=False)
    b = o.modifiers.new('c', 'BEVEL')
    b.width, b.segments = .008, 3
    q = [o, caixa('split-fenda', (x0 + .04, x1 - .04), (y + .012, y + .030), (z - .163, z - .12), 'sombra', .001)]
    ln = caixa('split-lamela', (x0 + .045, x1 - .045), (y + .006, y + .012), (z - .165, z - .118), 'plastico', .001)
    ln.rotation_euler = (math.radians(24), 0, 0)
    ln.location = P((x0 + x1) / 2, y + .016, z - .143)
    q.append(ln)
    q.append(caixa('split-junta', (x0 + .002, x1 - .002), (y + .098, y + .101), (z - .1985, z - .15), 'sombra', 0))
    return q


def quadro(x, y, z, l, h, normal, cor, semente=0):
    """Gravura simples com passe-partout, moldura de carvalho. normal '-x' (parede x) ou '-z'."""
    rng = random.Random(semente)
    r = []
    if normal == '-x':
        f = lambda a, b, c, d, p0, p1, m, ch=.0: caixa('quadro', (x - p1, x - p0), (y + c, y + d), (z + a, z + b), m, ch, veio='z')
    else:
        f = lambda a, b, c, d, p0, p1, m, ch=.0: caixa('quadro', (x + a, x + b), (y + c, y + d), (z - p1, z - p0), m, ch)
    e = .016
    r += [f(-l / 2 + e, l / 2 - e, -h / 2, -h / 2 + e, 0, .022, 'carvalho', .0005), f(-l / 2 + e, l / 2 - e, h / 2 - e, h / 2, 0, .022, 'carvalho', .0005),
          f(-l / 2, -l / 2 + e, -h / 2, h / 2, 0, .022, 'carvalho', .001), f(l / 2 - e, l / 2, -h / 2, h / 2, 0, .022, 'carvalho', .001),
          f(-l / 2 + e, l / 2 - e, -h / 2 + e, h / 2 - e, .002, .010, 'papel')]
    m = .22
    a, b = l * (.5 - m), h * (.5 - m)
    r.append(f(-a, a, -b, b * .15, .010, .0106, liso('g1', cor[0], .9)))
    r.append(f(-a, a * .35, b * .15, b, .010, .0106, liso('g2', cor[1], .9)))
    r.append(f(a * .35, a, b * .15, b, .010, .0106, liso('g3', cor[2], .9)))
    return r


# ---------------------------------------------------------------- mobiliário e equipamento por divisão
# Partilhados pelos capítulos de cada divisão e pela casa inteira. corte: cota do corte horizontal da casa inteira; o que fica acima
# não se constrói e o que a atravessa fica cortado. Com corte None constroem tudo, pela mesma ordem de sempre.

def mobiliario_sala(corte=None):
    """Sala: móvel de televisão, televisão, tapete, mesa baixa, sofá e almofadas, planta, mesa de jantar, cadeiras, loiça e quadro.
    Devolve os grupos com que o clip da sala os faz entrar."""
    g = {}
    mv = [caixa('movel-tv', (1.76, 2.94), (.13, .45), (6.925, 7.29), 'carvalho', .003, 2)]
    for x0 in (1.775, 2.352):
        mv.append(caixa('movel-tv-frente', (x0, x0 + .573), (.145, .435), (6.915, 6.93), 'lacado', .002, 2))
    for u in (1.86, 2.84):
        for v in (7.0, 7.24):
            mv.append(caixa('movel-tv-pe', (u - .015, u + .015), (0, .13), (v - .015, v + .015), 'carvalho', .002, veio='y'))
    g['movel'] = mv
    g['tv'] = [caixa('tv', (1.80, 2.90), (.50, 1.115), (7.215, 7.245), 'ecra', .004, 2), caixa('tv-pe', (2.15, 2.55), (.45, .458), (7.13, 7.27), 'preto', .003, 2),
               caixa('tv-haste', (2.32, 2.38), (.455, .52), (7.22, 7.25), 'preto', .002)]
    g['tapete'] = folha('tapete', lambda u, v: (1.62 + u * 1.50, .007 + .0012 * math.sin(u * 23) * math.sin(v * 17), 5.40 + v * 1.38), 60, 60, .011, 'tapete')
    mb = mesa((1.85, 2.85), (5.80, 6.30), .39, .024, .036)
    for o in mb:
        o.location.z += .012
    g['mesa-baixa'] = mb
    so = sofa((1.45, 3.25), (4.565, 5.415))
    alm = [almofada('almofada', .44, .13, .44, 'tecido-barro', (1.80, .64, 4.95), rot=(math.radians(-68), .12, 0), semente=3, canto=.05),
           almofada('almofada', .42, .12, .42, 'tecido-claro', (2.93, .63, 4.95), rot=(math.radians(-66), -.18, 0), semente=4, canto=.05)]
    g['sofa'] = so + alm
    pl, pls = planta(3.20, 7.00, .98, 1.1)
    g['planta'] = pl
    g['mesa'] = mesa((1.75, 2.95), (2.865, 3.665), .75, .026, .052)
    g['cadeiras'] = []
    for k, (cx, cz, fr) in enumerate(((2.63, 3.72, '-z'), (2.07, 3.72, '-z'), (2.63, 2.81, '+z'), (2.07, 2.81, '+z'))):
        e, ps = cadeira(cx, cz, fr, semente=k)
        g['cadeiras'].append(e)
    jarro = torno('jarro', [(.0, 0), (.045, 0), (.060, .02), (.066, .07), (.055, .13), (.032, .175), (.028, .20), (.034, .225), (.030, .222), (.024, .20), (.026, .17), (.02, .16), (0, .16)], 'louca', (2.20, .75, 3.24), sub=1)
    taca = torno('taca', [(.0, .004), (.05, .0), (.055, .004), (.105, .045), (.128, .078), (.124, .080), (.098, .048), (.05, .012), (0, .011)], 'ceramica-cinza', (2.52, .75, 3.30), sub=1)
    g['louca'] = [jarro, taca]
    g['quadro'] = [] if corte is not None and corte < 1.92 else quadro(3.5, 1.52, 4.15, .60, .80, '-x', ('#8b978c', '#d8cdb9', '#b98f73'))
    return g


# ---------------------------------------------------------------- capítulos

def sala(geo):
    """A sala de um T2, vista do corredor para a fachada: obra, teto falso, pintura, grés, rodapé, equipamento, mobiliário."""
    casca(geo, (4, 5))
    mundo(forca=9.0, rot=0, sol=(38, 34), forca_sol=36)
    fundo_visivel(FUNDO / 2 ** CAPITULOS['sala']['exposicao'])
    # o que está atrás e ao lado da câmara devolve luz: portas fechadas, resto da casa
    for x in ((3.725, 4.575), (6.725, 7.575)):
        caixa('porta', x, (0, 2.075), (2.52, 2.56), 'lacado', .002)
        caixa('porta-topo', x, (2.075, 2.72), (2.5, 2.6), 'parede', 0)
    caixa('fim-corredor', (5.42, 5.44), (0, 2.9), (1.3, 2.6), 'tinta', 0)
    caixa('patamar', (-1.2, .1), (0, 2.9), (1.18, 1.2), 'tinta', 0)
    caixa('betonilha', (-1.4, 9.6), (-.05, -.0115), (1.3, Z_INT), 'betonilha', 0)
    # estrutura do teto falso e montantes acima das placas
    for i in range(6):
        xx = .5 + .28 + i * .60
        if xx < 3.5:
            caixa('perfil', (xx - .024, xx + .024), (2.7135, 2.7305), (1.4, Z_INT), 'aco', .001)
    for i in range(6):
        zz = Z_INT - .35 - i * 1.1
        caixa('mestra', (.5, 3.5), (2.732, 2.752), (zz - .019, zz + .019), 'aco', .001)
        for xx in (-.9, .0, .9, 2.0, 3.1):
            tubo('varao', [(xx, 2.75, zz), (xx, SOBLAJE, zz)], .003, 'aco', res=2)
    for k in range(9):
        zz = 2.55 + k * .60
        for xx in (-1.35, 3.55):
            caixa('montante', (xx - .024, xx + .024), (2.72, SOBLAJE), (zz - .02, zz + .02), 'aco', .001)
    for xx in (-1.35, 3.55):
        caixa('calha', (xx - .025, xx + .025), (2.88, SOBLAJE), (1.4 if xx < 1 else 2.5, Z_INT), 'aco', .001)
    conduta = tubo('conduta', [(2.62, 2.815, 1.4), (2.62, 2.815, 5.6), (2.62, 2.815, 5.9), (2.9, 2.815, 6.4)], .05, 'plastico')
    for i, xx in enumerate((1.25, 1.29, 1.33)):
        tubo('tubo-eletrico', [(xx, 2.885, 1.4), (xx, 2.885, 4.2 + i * .5), (xx + .5 - i * .3, 2.80, 4.6 + i * .5)], .010, 'sombra', suave=True, res=3)
    # 1. teto falso: placas de 3,00 x 1,20 m, da fachada para o corredor; a sala e a cozinha são um só espaço (a divisória saiu por
    #    decisão do cliente de 27 dez 2026), por isso cada fiada leva uma segunda placa, de 1,90 m, sobre a cozinha e o hall
    placas = []
    for i in range(5):
        zb = Z_INT - i * 1.2
        za = max(1.4, zb - 1.2)
        for j, xs in enumerate(((.501, 3.499), (-1.399, .499))):
            placas.append(caixa('placa-teto', xs, (TETO, TETO + .0125), (za + .0008, zb - .0008), 'placa', 0))
            entra(placas[-1], 3 + i * 2.6 + j * 1.1, 7, (0, -.55, -.10), tilt=math.radians(5))
    caixa('teto-resto', (3.5, 9.6), (TETO, TETO + .0125), (1.4, 2.5), 'tinta', 0)
    # 2. pintura: teto e paredes
    pinta(['placa'], 20, 12)
    pinta(['parede', 'parede-fachada'], 23, 15)
    # 3. grés, fiada a fiada, a partir da fachada; a junta parte da parede x = 0,50 (cinco peças certas) e da fachada
    chao = pavimento((-.8, 3.50), (1.40, Z_INT), .5, Z_INT)                                  # sala e cozinha, num só pano
    chao += pavimento((3.50, 5.42), (1.40, 2.50), .5, Z_INT)
    nf = max(j for _, _, j in chao)
    for o, i, j in chao:
        entra(o, 37 + j * 1.75 + (max(0, min(i, 4))) * .42, 5, (0, .16, -.05), tilt=math.radians(-3))
    # material à espera: pilha de grés que baixa à medida que as fiadas avançam, e o balde da tinta
    rng = random.Random(5)
    for i in range(14):
        me = ladrilho_malha('gres-pilha', .598, .598, .0085, .0, 'gres', 'bordo-gres')
        o = _obj('gres-pilha', me, 'gres', (3.08 + rng.uniform(-.004, .004), -.0115 + (i + 1) * .0092, 4.58 + rng.uniform(-.004, .004)))
        some(o, 45.5 - (i + 1) * .6)
    bd = [loft('balde', [anel(.105, .105, 0, 2, 48), anel(.112, .112, .01, 2, 48), anel(.132, .132, .24, 2, 48), anel(.138, .138, .245, 2, 48), anel(.138, .138, .255, 2, 48), anel(.128, .128, .255, 2, 48),
                         anel(.120, .120, .16, 2, 48)], 'plastico', (.80, -.0115, 4.35), topo=False, sub=0),
          torno('balde-tinta', [(.121, 0), (.121, .001), (.0001, .001)], 'tinta', (.80, .150, 4.35), 48)]
    some(bd, 39)
    # 4. rodapé branco, 10 cm x 14 mm
    for k, (a, b, n) in enumerate((((3.5, Z_INT), (3.5, 2.5), (-1, 0)), ((3.486, Z_INT), (1.6, Z_INT), (0, -1)), ((.7, Z_INT), (.2, Z_INT), (0, -1)))):      # o pilar entre as duas portas, inteiro: a divisória da cozinha saiu
        r = rodape('rodape', a, b, n)
        if n == (0, 1):
            r = r
        cresce(r, 53, 6, 0 if n[0] == 0 else 1)
    # 5. aparelhos e ar condicionado
    eq = tomada(2.05, .30, Z_INT, '-z', 2) + tomada(3.0, .30, Z_INT, '-z', 1) + tomada(3.5, 1.10, 2.75, '-x', 1, True) + tomada(3.5, .30, 5.9, '-x', 1)      # a tomada da antiga divisória passou para a parede da sala (30 dez 2026)
    entra(eq, 54.5, 3, (0, 0, -.04))
    ac = split((2.02, 2.86), 2.22, Z_INT)
    entra(ac, 55.5, 5, (0, 0, -.22))
    # 6. cozinha, aberta para a sala: entra montada, de uma vez, antes do mobiliário da sala
    gk = mobiliario_cozinha()
    pecas = [o[0] if isinstance(o, tuple) else o for v in gk.values() for o in (v if isinstance(v, (list, tuple)) else [v])]
    entra([o for o in pecas if hasattr(o, 'location')], 56, 6, (.25, 0, 0))
    # 7. mobiliário indicativo, nas posições do projeto do mobiliário
    g = mobiliario_sala()
    entra(g['movel'], 57, 6, (0, .22, 0))
    entra(g['tv'], 60, 5, (0, .18, 0), escura=True)
    entra(g['tapete'], 58.5, 5, (0, .12, 0))
    entra(g['mesa-baixa'], 62, 5, (0, .20, 0))
    entra(g['sofa'], 60.5, 7, (0, .22, 0), escura=True)
    entra(g['planta'], 64, 5, (0, .18, 0))
    entra(g['mesa'], 64.5, 7, (0, .22, 0))
    for k, e in enumerate(g['cadeiras']):
        entra(e, 67 + k * .9, 5, (0, .20, 0))
    entra(g['louca'], 71.5, 4, (0, .12, 0))
    entra(g['quadro'], 68, 5, (-.10, 0, 0))
    luz_area('enchimento', (1.6, 2.2, 1.55), (2.2, 1.1, 6.0), (1.6, .9), 45, (1, .985, .96))
    alvo('sala', 'Teto', 'Placa de gesso laminado, branco mate', '2,70 m de altura livre.', (2.10, 2.70, 6.3))
    alvo('sala', 'Paredes', 'Tinta branca mate lavável', 'A mesma cor em todas as divisões.', (3.5, 1.75, 5.7))
    alvo('sala', 'Pavimento', 'Grés porcelânico 60 x 60, cinza claro', 'Contínuo em toda a casa.', (1.12, 0, 5.05))
    alvo('sala', 'Rodapé', 'PVC branco, 10 cm', 'Resiste à humidade.', (.45, .05, Z_INT - .03))      # no pilar entre as portas de sacada
    alvo('sala', 'Porta de sacada', 'Alumínio e vidro duplo', 'Dá para a varanda.', (1.15, 1.75, 7.6))


def resto_da_casa():
    """O que fecha o corredor atrás da câmara, para a luz não fugir."""
    for x in ((3.725, 4.575), (6.725, 7.575)):
        caixa('porta', x, (0, 2.075), (2.52, 2.56), 'lacado', .002)
        caixa('porta-topo', x, (2.075, 2.72), (2.5, 2.6), 'parede', 0)
    caixa('fim-corredor', (5.42, 5.44), (0, 2.9), (1.3, 2.6), 'tinta', 0)
    caixa('patamar', (-1.2, .1), (0, 2.9), (1.18, 1.2), 'tinta', 0)
    caixa('laje-chao', (-1.4, 9.6), (-.05, -.0115), (1.3, Z_INT), 'betonilha', 0)


def tampo(nome, x, y, z, mat='compacto'):
    """Placa de compacto de 12 mm com o miolo escuro à vista nos bordos. O desenho segue a posição, por isso as peças casam."""
    o = caixa(nome, x, y, z, mat, 0, veio='z')
    uv = o.data.uv_layers[0].data
    c = o.location
    for d in uv:
        d.uv = (d.uv[0] - c[1], d.uv[1] + c[0])
    o.data.materials.append(MT['compacto-bordo'])
    fino = min(range(3), key=lambda i: o.dimensions[i])
    for f in o.data.polygons:
        if abs(f.normal[fino]) < .5:
            f.material_index = 1
    return o


def ret(x, y, z, n=8, k=48):
    """Anel retangular de cantos redondos: x=(a, b), z=(a, b) à cota y."""
    return anel((x[1] - x[0]) / 2, (z[1] - z[0]) / 2, y, n, k, (x[0] + x[1]) / 2, (z[0] + z[1]) / 2)


def mobiliario_cozinha(corte=None):
    """Cozinha linear: módulos baixos, bancada de compacto com copete, fiada de grés na parede, móveis altos, lava-loiça, torneira, placa
    de indução, loiça de uso e tomada. Devolve os grupos com que o clip da cozinha os faz entrar. O preço não inclui eletrodomésticos além
    da placa: o vão de 60 cm junto à fachada, que o projeto reserva, fica livre."""
    X0, XF, H = -1.4, -.80, .888                    # parede, frente dos móveis, face de cima dos módulos
    cx = cortada(corte)
    g = {}
    fr = lambda n, y, z, m='frente': caixa(n, (XF - .018, XF), y, (z[0] + .0015, z[1] - .0015), m, .0012, 2, veio='z')
    mods = []

    def modulo(z, frentes):
        r = [caixa('modulo', (X0 + .02, XF - .020), (.10, .860), (z[0] + .0005, z[1] - .0005), 'frente', .001),
             caixa('modulo-topo', (X0 + .02, XF - .045), (.860, H), (z[0], z[1]), 'lacado', 0),
             caixa('modulo-soco', (X0 + .02, XF - .060), (.002, .10), (z[0], z[1]), 'frente', 0)]
        for y, zz in frentes:
            r.append(fr('frente', y, zz))
        return r
    yb = (.105, .858)
    mods.append(modulo((5.515, 6.715), [(yb, (6.115, 6.715)), (yb, (5.515, 6.115))]))
    mods.append(modulo((4.915, 5.515), [((.105, .354), (4.915, 5.515)), ((.357, .606), (4.915, 5.515)), ((.609, .858), (4.915, 5.515))]))
    mods.append(modulo((4.315, 4.915), [((.105, .480), (4.315, 4.915)), ((.483, .858), (4.315, 4.915))]))
    mods.append(modulo((3.715, 4.315), [(yb, (3.715, 4.315))]))
    g['modulos'] = mods
    # bancada em compacto de 12 mm, com copete e furos feitos em fábrica
    zb0, zb1 = 3.715, Z_INT
    bx, bz = (-1.285, -.915), (6.10, 6.58)
    g['bancada'] = [tampo('bancada', (X0, bx[0]), (H, .90), (zb0, zb1)), tampo('bancada', (bx[1], -.785), (H, .90), (zb0, zb1)),
                    tampo('bancada', bx, (H, .90), (zb0, bz[0])), tampo('bancada', bx, (H, .90), (bz[1], zb1))]
    g['copete'] = [tampo('copete', (X0, X0 + .012), (.90, .95), (zb0, zb1)), tampo('copete', (X0 + .012, -.785), (.90, .95), (zb1 - .012, zb1))]
    # entre a bancada e os móveis altos sobe o grés do chão, numa fiada de 60 x 60 (decisão do cliente de 26 dez 2026: a parede da bancada é igual ao pavimento)
    g['parede'] = azulejo(('x', X0, 1), (zb0, zb1), (.95, 1.55 if corte is None else min(1.55, corte)), zb1, .95, larg=.6, alt=.6, prof=0, mat='gres', mj='junta')
    # móveis altos: de 1,51 a 2,40 m (folha 14), 40 cm de fundo, como o tracejado da folha 3
    al = []
    for i in range(6):
        z = (zb1 - (i + 1) * .6, zb1 - i * .6)
        m = [cx('alto', (X0, -1.021), (1.522, 2.40), (z[0] + .0005, z[1] - .0005), 'frente', .001),
             cx('alto-frente', (-1.019, -1.001), (1.51, 2.40), (z[0] + .0015, z[1] - .0015), 'frente', .0012, 2, veio='z')]
        m = [o for o in m if o]
        if m:
            al.append(m)
    g['altos'] = al
    # lava-loiça de encastrar em aço inox, com escorredor
    rx, rz = (-1.33, -.87), (5.615, 6.615)
    ll = [loft('cuba', [ret(rx, .9002, rz, 14), ret(rx, .9026, rz, 14), ret((rx[0] + .004, rx[1] - .004), .9030, (rz[0] + .004, rz[1] - .004), 14),
                        ret((bx[0] - .004, bx[1] + .004), .9012, (bz[0] - .004, bz[1] + .004), 7), ret((bx[0] + .006, bx[1] - .006), .893, (bz[0] + .006, bz[1] - .006), 7),
                        ret((bx[0] + .014, bx[1] - .014), .76, (bz[0] + .014, bz[1] - .014), 7), ret((bx[0] + .030, bx[1] - .030), .738, (bz[0] + .030, bz[1] - .030), 6),
                        ret((-1.14, -1.06), .733, (6.30, 6.38), 2)], 'inox', topo=True, fundo=False, sub=0),
          torno('valvula', [(.040, .0), (.040, .003), (.028, .004), (.026, .001), (.0001, .001)], 'cromado', (-1.10, .734, 6.34), 40)]
    for i in range(7):
        ll.append(caixa('escorredor', (-1.27 + i * .055, -1.262 + i * .055), (.9026, .9046), (5.67, 6.04), 'inox', .0012, 2))
    g['lava-loica'] = ll
    tz = 6.34
    g['torneira'] = [torno('torneira-base', [(.026, 0), (.026, .006), (.021, .010), (.021, .115), (.017, .122), (.0001, .122)], 'cromado', (-1.300, .902, tz), 40),
                     tubo('torneira-bica', [(-1.300, 1.02, tz), (-1.300, 1.15, tz), (-1.295, 1.235, tz), (-1.23, 1.262, tz), (-1.15, 1.25, tz), (-1.105, 1.205, tz), (-1.100, 1.15, tz)], .0105, 'cromado', True),
                     torno('torneira-bico', [(.013, 0), (.013, .02), (.0001, .02)], 'cromado', (-1.100, 1.137, tz), 32),
                     tubo('torneira-manipulo', [(-1.300, .985, tz - .018), (-1.300, .99, tz - .050), (-1.296, 1.01, tz - .098)], .006, 'cromado')]
    pz = [caixa('placa', (-1.36, -.84), (.9002, .9050), (4.355, 4.875), 'inducao', .002, 2)]
    for px, pzz, r in ((-1.22, 4.49, .075), (-1.22, 4.74, .090), (-.985, 4.49, .090), (-.985, 4.74, .070)):
        pz.append(aro('placa-zona', r - .0014, r, .0002, 'inducao-traco', (px, .90505, pzz)))
        for a, b in ((.012, .0008), (.0008, .012)):
            pz.append(caixa('placa-cruz', (px - a, px + a), (.90505, .90525), (pzz - b, pzz + b), 'inducao-traco', 0))
    for i in range(5):
        pz.append(caixa('placa-comando', (-.868, -.862), (.90505, .90525), (4.535 + i * .04, 4.541 + i * .04), 'inducao-traco', 0))
    g['placa'] = pz
    # uso: pouca coisa
    tb = caixa('tabua', (-1.372, -1.350), (.901, 1.215), (5.02, 5.26), 'carvalho', .006, 3, veio='y')
    tb.rotation_euler = (0, math.radians(-9), 0)
    tb.location = P(-1.337, 1.058, 5.14)
    g['uso'] = [tb, torno('frasco', [(0, 0), (.038, 0), (.040, .004), (.040, .115), (.036, .128), (.036, .134), (.0001, .134)], 'louca', (-1.30, .9, 5.345), 48),
                torno('frasco-tampa', [(.037, 0), (.037, .016), (.034, .019), (.0001, .019)], 'carvalho', (-1.30, 1.034, 5.345), 48),
                torno('taca', [(.0, .004), (.045, .0), (.05, .004), (.092, .040), (.112, .070), (.108, .072), (.086, .043), (.045, .012), (0, .011)], 'ceramica-cinza', (-1.08, .9, 4.02), sub=1)]
    tm = tomada(0, 0, 0, '+x', 2)
    for o in tm:
        o.location += P(X0 + .009, 1.10, 5.70)
    g['tomada'] = tm
    return g


def cozinha(geo):
    """Cozinha linear do T2, vista do lado da entrada para a porta de sacada: módulos, bancada, grés na parede, móveis altos, placa e lava-loiça."""
    casca(geo, (4, 5), mats_obra=False)
    mundo(forca=9.0, rot=0, sol=(-20, 36), forca_sol=24)      # sol um terço mais fraco: o salpicado do grés lê-se também ao sol
    fundo_visivel(FUNDO / 2 ** CAPITULOS['cozinha']['exposicao'])
    resto_da_casa()
    caixa('teto', (-1.4, 9.6), (TETO, TETO + .0125), (1.4, Z_INT), 'tinta', 0)
    pavimento((-1.4, 3.50), (1.40, Z_INT), .5, Z_INT)                   # sala e cozinha num só espaço (decisão do cliente de 27 dez 2026)
    # rodapé branco de PVC em toda a casa, cozinha incluída (pedido do cliente de 30 dez 2026)
    rodape('rodape', (.2, Z_INT), (.7, Z_INT), (0, -1))
    rodape('rodape', (1.6, Z_INT), (3.5, Z_INT), (0, -1))
    rodape('rodape', (3.5, 2.5), (3.5, Z_INT), (-1, 0))
    X0, XF, H = -1.4, -.80, .888                    # parede, frente dos móveis, face de cima dos módulos
    # por trás dos móveis e do cerâmico a placa fica por pintar: tapa-se toda e, enquanto se monta, os móveis brancos separam-se da parede.
    # O vão livre junto à fachada é pintado.
    MT['parede'].node_tree.nodes['pintura'].outputs[0].default_value = 0
    caixa('parede-por-pintar', (X0, X0 + .002), (.90, 2.395), (3.715, Z_INT), 'parede', 0)
    caixa('parede-por-pintar', (X0, X0 + .002), (0, .90), (3.715, 6.712), 'parede', 0)
    g = mobiliario_cozinha()
    for i, m in enumerate(g['modulos']):
        entra(m, 8 + i * 1.5, 6, (.42, 0, 0))
    entra(g['bancada'], 20, 5, (0, .28, 0), escura=True)
    entra(g['copete'], 22.5, 4, (.06, .16, 0), escura=True)
    for o, i, j in g['parede']:
        entra(o, 1 + j * 3.4 + (-1 - i) * .55, 4, (.14, 0, 0))
    for i, m in enumerate(g['altos']):
        entra(m, 11 + i * 1.3, 5, (.30, .04, 0))
    entra(g['lava-loica'], 25.5, 4, (0, .16, 0))
    entra(g['torneira'], 28.5, 4, (0, .14, 0))
    entra(g['placa'], 27, 4, (0, .14, 0), escura=True)
    entra(g['uso'], 31, 4, (0, .10, 0))
    entra(g['tomada'], 9, 3, (.05, 0, 0))
    luz_area('enchimento', (.2, 2.45, 2.5), (-1.0, .8, 5.6), (.9, .7), 24, (1, .985, .96))
    alvo('cozinha', 'Móveis', 'Frentes lisas brancas', 'Composição a fechar em cada tipologia.', (XF, .60, 5.22))
    alvo('cozinha', 'Bancada', 'Compacto cor cimento, 12 mm', 'Resiste à água, ao calor e a riscos.', (-.86, .90, 5.22))
    alvo('cozinha', 'Parede', 'Cerâmico branco mate 30 x 60', 'Entre a bancada e os móveis altos.', (X0 + .01, 1.38, 4.80))
    alvo('cozinha', 'Placa', 'Indução', 'Edifício todo elétrico.', (-1.08, .905, 4.62))
    alvo('cozinha', 'Aparelhagem', 'Branco mate, série plana', 'Tomadas e interruptores iguais em toda a casa.', (X0 + .012, 1.10, 5.70))


def tecido_simulado(nome, fn_colisao, nx, nz, x, z, y, quadros=70, massa=.35, rigidez=12, semente=1, pinos=None):
    """Assenta um pano sobre peças simples, uma só vez; o resultado fica em cache."""
    p = os.path.join(CACHE, nome + '.npy')
    if os.path.exists(p):
        return np.load(p)
    os.makedirs(CACHE, exist_ok=True)
    sc = bpy.data.scenes.new('sim')
    antes = bpy.context.window.scene if bpy.context.window else None
    rng = random.Random(semente)
    f = [(rng.uniform(2, 9), rng.uniform(2, 9), rng.uniform(0, 6)) for _ in range(6)]
    vs = []
    for i in range(nx + 1):
        for j in range(nz + 1):
            a, b = x[0] + (x[1] - x[0]) * i / nx, z[0] + (z[1] - z[0]) * j / nz
            vs.append(P(a, y + .010 * sum(math.sin(q * a + r * b + h) for q, r, h in f) / 3, b))
    fs = [(i * (nz + 1) + j, i * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j) for i in range(nx) for j in range(nz)]
    me = bpy.data.meshes.new(nome)
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(nome, me)
    sc.collection.objects.link(o)
    cols = fn_colisao()
    for c in cols:
        for k in list(c.users_collection):
            k.objects.unlink(c)
        sc.collection.objects.link(c)
        m = c.modifiers.new('col', 'COLLISION')
        c.collision.thickness_outer = .008
        c.collision.cloth_friction = 12
    m = o.modifiers.new('pano', 'CLOTH')
    st = m.settings
    st.quality = 7
    st.mass = massa
    st.tension_stiffness = st.compression_stiffness = 18
    st.shear_stiffness = 8
    st.bending_stiffness = rigidez
    st.air_damping = 2
    m.collision_settings.distance_min = .008
    m.collision_settings.use_self_collision = False
    m.point_cache.frame_start, m.point_cache.frame_end = 1, quadros
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        for q in range(1, quadros + 1):
            sc.frame_set(q)
        dg = sc.view_layers[0].depsgraph
        dg.update()
        r = np.array([tuple(v.co) for v in o.evaluated_get(dg).data.vertices], np.float32)
    bpy.data.scenes.remove(sc)
    for c in cols:
        bpy.data.objects.remove(c)
    r = r.reshape(nx + 1, nz + 1, 3)
    np.save(p, r)
    return r


def pano(nome, g, mat, esp, sub=1, desl=0.0):
    """Malha a partir da grelha simulada (coordenadas do Blender), com espessura."""
    nx, nz = g.shape[0] - 1, g.shape[1] - 1
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(map(float, v)) for v in g.reshape(-1, 3)], [], [(i * (nz + 1) + j, (i + 1) * (nz + 1) + j, (i + 1) * (nz + 1) + j + 1, i * (nz + 1) + j + 1)
                                                     for i in range(nx) for j in range(nz)])
    uv = me.uv_layers.new()
    d = np.linalg.norm(np.diff(g, axis=0), axis=-1).mean(), np.linalg.norm(np.diff(g, axis=1), axis=-1).mean()
    for l in me.loops:
        i, j = divmod(l.vertex_index, nz + 1)
        uv.data[l.index].uv = (i * d[0], j * d[1])
    for f in me.polygons:
        f.use_smooth = True
    o = _obj(nome, me, mat)
    if sub:
        m = o.modifiers.new('s', 'SUBSURF')
        m.levels = m.render_levels = sub
    m = o.modifiers.new('e', 'SOLIDIFY')
    m.thickness, m.offset = esp, 1 if desl >= 0 else -1
    return o


def amarrota(g, n=90, semente=1, alt=.024):
    """Pregas macias num pano já assente: linhas curtas, um pouco curvas, umas a subir e outras a descer. Desloca pela normal."""
    r = np.random.default_rng(semente)
    du = np.gradient(g, axis=0)
    dv = np.gradient(g, axis=1)
    nor = np.cross(du, dv)
    nor /= np.maximum(np.linalg.norm(nor, axis=-1, keepdims=True), 1e-9)
    # comprimentos ao longo do pano, em metros
    u = np.linalg.norm(du, axis=-1).mean() * np.arange(g.shape[0])[:, None]
    v = np.linalg.norm(dv, axis=-1).mean() * np.arange(g.shape[1])[None, :]
    d = np.zeros(g.shape[:2])
    for _ in range(n):
        a, b = r.uniform(0, u.max()), r.uniform(0, v.max())
        q = r.normal(math.pi / 2, .55)                     # a maior parte atravessa a cama
        x, y = u - a, v - b
        ao, pe = x * math.cos(q) + y * math.sin(q), -x * math.sin(q) + y * math.cos(q)
        pe = pe + r.uniform(-.5, .5) * ao ** 2
        larg, comp = r.uniform(.015, .034), r.uniform(.12, .40)
        d += r.choice((-1, 1), p=(.4, .6)) * r.uniform(.4, 1) * np.exp(-(pe / larg) ** 2 - (ao / comp) ** 2)
    nor *= np.sign(nor[g.shape[0] // 2, g.shape[1] // 2, 2])
    d = np.where(nor[..., 2] < .8, np.clip(d, 0, 1.3) * .8, np.clip(d, -.5, 1.3))     # nos lados só para fora: por baixo está a cama
    return (g + nor * (alt * d)[..., None]).astype(np.float32)


def cortinado(x, y, z, ondas, prof, mat, eixo='x', semente=0):
    """Cortina franzida ao longo de x (ou de z), entre y=(baixo, cima)."""
    rng = random.Random(semente)
    fa = [rng.uniform(.75, 1.25) for _ in range(ondas + 2)]

    def f(u, v):
        t = u * ondas
        i = int(t)
        a = fa[i] * (1 - (t - i)) + fa[i + 1] * (t - i)
        d = prof * a * math.sin(2 * math.pi * t) * (1 - .25 * v) + .010 * math.sin(3 * v + 9 * u)
        p = x[0] + (x[1] - x[0]) * u + .012 * math.sin(2 * math.pi * t * 2 + 1) * (1 - v)
        yy = y[0] + (y[1] - y[0]) * v
        return (p, yy, z + d) if eixo == 'x' else (z + d, yy, p)
    return folha('cortina', f, ondas * 14, 24, .0015, mat)


def roupeiro(x, z, frente, n, alt=2.2, corte=None):
    """Roupeiro liso lacado a branco, com soco recuado e n portas na face frente ('+z' ou '+x')."""
    y1 = alt if corte is None else min(alt, corte)
    r = []
    if frente == '+z':
        r.append(caixa('roupeiro', x, (.06, y1), (z[0], z[1] - .022), 'lacado', .002))
        r.append(caixa('roupeiro-soco', (x[0] + .01, x[1]), (.0, .06), (z[0], z[1] - .05), 'lacado', 0))
        w = (x[1] - x[0]) / n
        for i in range(n):
            r.append(caixa('roupeiro-porta', (x[0] + i * w + .0015, x[0] + (i + 1) * w - .0015), (.063, y1 - .003), (z[1] - .02, z[1] - .001), 'lacado', .0015, 2))
    else:
        r.append(caixa('roupeiro', (x[0], x[1] - .022), (.06, y1), z, 'lacado', .002))
        r.append(caixa('roupeiro-soco', (x[0], x[1] - .05), (.0, .06), (z[0] + .01, z[1]), 'lacado', 0))
        w = (z[1] - z[0]) / n
        for i in range(n):
            r.append(caixa('roupeiro-porta', (x[1] - .02, x[1] - .001), (.063, y1 - .003), (z[0] + i * w + .0015, z[0] + (i + 1) * w - .0015), 'lacado', .0015, 2, veio='z'))
    return r


def mobiliario_quarto(corte=None):
    """Quarto junto à empena: roupeiro, cama de casal feita, mesas de cabeceira com candeeiros, livro, tapete, cortinado, tomada e quadro."""
    roupeiro((7.7, 9.6), (2.6, 3.2), '+z', 4, 2.2, corte)
    # cama
    caixa('cabeceira', (9.53, 9.598), (.12, 1.08), (4.58, 6.22), 'tecido-claro', .028, 5)
    caixa('estrado', (7.52, 9.53), (.16, .30), (4.60, 6.20), 'carvalho', .006, 2)
    for u in (7.60, 9.40):
        for v in (4.68, 6.12):
            caixa('cama-pe', (u - .022, u + .022), (0, .16), (v - .022, v + .022), 'carvalho', .003, veio='y')
    caixa('colchao', (7.545, 9.525), (.30, .52), (4.625, 6.175), 'lencol', .045, 5)

    def col():
        return [caixa('c1', (7.535, 9.60), (.15, .535), (4.615, 6.185), 'preto', .05, 4), caixa('c2', (6.9, 9.6), (-.02, .012), (4.0, 6.9), 'preto', 0)]
    g = tecido_simulado('edredao-v2', col, 92, 104, (7.32, 9.02), (4.32, 6.48), .60)
    ed = pano('edredao', amarrota(g), 'lencol', .030)
    # manta dobrada aos pés, por cima do edredão
    n0, n1 = 14, 40
    mt = g[n0:n1, 3:-3].copy()
    mt[..., 2] += .036
    lado = np.zeros_like(mt)
    q = (mt[..., 1] - mt[..., 1].mean())
    caida = np.clip((.55 - mt[..., 2]) / .12, 0, 1)
    lado[..., 1] = np.sign(q) * caida * .036
    pano('manta', mt + lado, 'tecido-verde', .010)
    for i, (zz, r) in enumerate(((5.78, .05), (5.02, -.07))):
        almofada('almofada-cama', .46, .17, .70, 'lencol', (9.33, .70, zz), rot=(0, r, math.radians(-52)), semente=11 + i, vinco=.016, expo=4, canto=.04)
        almofada('almofada-cama', .44, .15, .66, 'lencol', (9.16, .645, zz + .01), rot=(0, -r, math.radians(-30)), semente=21 + i, vinco=.016, expo=4, canto=.04)
    # mesas de cabeceira e candeeiros
    for i, (a, b) in enumerate(((6.24, 6.66), (4.14, 4.56))):
        caixa('cabeceira-mesa', (9.21, 9.585), (.18, .48), (a, b), 'carvalho', .003, 2, veio='z')
        caixa('cabeceira-gaveta', (9.196, 9.212), (.19, .325), (a + .012, b - .012), 'lacado', .002, 2)
        caixa('cabeceira-gaveta', (9.196, 9.212), (.33, .47), (a + .012, b - .012), 'lacado', .002, 2)
        for u in (9.24, 9.555):
            for v in (a + .03, b - .03):
                caixa('cabeceira-pe', (u - .013, u + .013), (0, .18), (v - .013, v + .013), 'carvalho', .002, veio='y')
        m = (a + b) / 2
        torno('candeeiro-pe', [(0, 0), (.050, 0), (.062, .02), (.070, .07), (.055, .13), (.020, .165), (.012, .18), (.012, .25), (0, .25)], 'ceramica-cinza', (9.42, .48, m), sub=1)
        torno('candeeiro-aba', [(.095, 0), (.075, .17), (.0735, .17), (.0935, 0)], 'papel', (9.42, .70, m), 56)
    caixa('livro', (9.25, 9.38), (.48, .502), (6.30, 6.48), 'tecido-verde', .002)
    caixa('livro', (9.255, 9.375), (.502, .520), (6.305, 6.47), 'papel', .002)
    folha('tapete', lambda u, v: (7.02 + u * .95, .007 + .0012 * math.sin(u * 19) * math.sin(v * 21), 4.45 + v * 1.95), 40, 70, .011, 'tapete')
    if corte is None or corte > 2.60:
        tubo('varao', [(6.66, 2.60, Z_INT - .10), (8.12, 2.60, Z_INT - .10)], .009, 'inox')
        for u in (6.70, 8.08):
            tubo('varao-apoio', [(u, 2.60, Z_INT - .10), (u, 2.60, Z_INT)], .006, 'inox')
    cortinado((7.60, 8.02), (.015, 2.60 if corte is None else min(2.60, corte)), Z_INT - .10, 7, .042, 'cortina', semente=3)
    tomada(9.05, .30, Z_INT, '-z', 1)
    if corte is None or corte > 1.92:
        quadro(9.6, 1.62, 5.40, .90, .60, '-x', ('#a9b3a6', '#e0d6c4', '#c7a184'), 2)


def quarto(geo):
    """Quarto junto à empena do T2: vista da porta para a varanda."""
    casca(geo, (7,), mats_obra=False)
    mundo(forca=9.0, rot=0, sol=(36, 33), forca_sol=36)
    fundo_visivel(FUNDO / 2 ** CAPITULOS['quarto']['exposicao'])
    caixa('porta', (6.725, 7.575), (0, 2.075), (2.52, 2.56), 'lacado', .002)
    caixa('porta-topo', (6.725, 7.575), (2.075, 2.72), (2.5, 2.6), 'tinta', 0)
    caixa('teto', (6.6, 9.6), (TETO, TETO + .0125), (2.6, Z_INT), 'tinta', 0)
    caixa('laje-chao', (6.5, 9.6), (-.05, -.0115), (2.5, Z_INT), 'betonilha', 0)
    caixa('empena-int', (9.598, 9.62), (-.05, 2.72), (2.5, Z_INT), 'tinta', 0)
    pavimento((6.6, 9.6), (2.6, Z_INT), 6.6, Z_INT)
    for a, b, n in (((9.6, 2.6), (9.6, Z_INT), (-1, 0)), ((6.6, 2.6), (6.6, Z_INT), (1, 0)), ((7.6, Z_INT), (9.586, Z_INT), (0, -1)), ((6.614, Z_INT), (6.7, Z_INT), (0, -1))):
        rodape('rodape', a, b, n)
    mobiliario_quarto()
    luz_area('enchimento', (6.95, 2.55, 3.45), (8.6, .6, 6.0), (.7, .5), 24, (1, .985, .96))
    alvo('quarto', 'Pavimento', 'Grés porcelânico 60 x 60, cinza claro', 'O mesmo da sala.', (6.95, 0, 6.35))
    alvo('quarto', 'Paredes', 'Tinta branca mate lavável', 'A mesma cor em todas as divisões.', (8.75, 2.15, Z_INT))
    alvo('quarto', 'Porta de sacada', 'Alumínio e vidro duplo', 'Dá para a varanda.', (7.15, 1.75, 7.6))


# casa de banho acessível: limites, nicho do duche (folhas 3 e 13) e posições das loiças (x, z)
BANHO = {'XE': 9.6, 'XO': 7.815, 'ZN': .105, 'ZS': 2.5, 'nx': (7.015, 7.815), 'nz': (.285, 1.285), 'sanita': (9.135, .106), 'lavatorio': (9.599, 1.95)}


def mobiliario_banho(corte=None, porta=True):
    """Casa de banho: base de duche em resina ao nível do chão, sanita compacta, lavatório suspenso com monocomando, espelho, misturadora e
    rampa do duche, resguardo de vidro temperado com porta de correr (pedido do cliente de 27 dez 2026), porta interior e acessórios
    (toalheiro entre a sanita e o duche, pedido do cliente de 26 dez 2026).
    Devolve os grupos com que o clip os faz entrar."""
    XE, ZN, nx, nz = BANHO['XE'], BANHO['ZN'], BANHO['nx'], BANHO['nz']
    cx = cortada(corte)
    acima = lambda y: corte is not None and y >= corte       # peça inteira acima do corte: não se constrói
    g = {}
    bx, bz, dx, dz = (nx[0] + .010, nx[1] - .003), (nz[0] + .010, nz[1] - .010), nx[0] + .20, (nz[0] + nz[1]) / 2   # dx, dz: centro da válvula
    nu, nv = 48, 60
    def fundo(x, z):                              # orla plana de 35 mm e queda suave até à válvula, sem degrau
        orla = min(x - bx[0], bx[1] - x, z - bz[0], bz[1] - z)
        t = max(0.0, min(1.0, (orla - .035) / .045))
        t = t * t * (3 - 2 * t)
        return -.0010 - t * (.003 + .0055 * (1 - min(1.0, math.hypot(x - dx, z - dz) / .62)))
    vs = [(x, fundo(x, z), z) for i in range(nu + 1) for j in range(nv + 1) for x, z in [(bx[0] + (bx[1] - bx[0]) * i / nu, bz[0] + (bz[1] - bz[0]) * j / nv)]]
    fs = [[i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j] for i in range(nu) for j in range(nv)]
    yd = fundo(dx, dz)
    g['base'] = [malha('base-duche', vs, fs, 'base-duche'),
                 caixa('base-caixa', (nx[0], nx[1]), (-.050, -.024), nz, 'junta-branca', 0)] + [
                 caixa('base-junta', jx, (-.024, -.0030), jz, 'junta-branca', 0) for jx, jz in (((nx[0], bx[0] + .001), nz), ((bx[1] - .001, nx[1]), nz), (nx, (nz[0], bz[0] + .001)), (nx, (bz[1] - .001, nz[1])))] + [
                 torno('base-valvula', [(.0001, .0045), (.050, .0045), (.056, .0030), (.057, -.004)], 'cromado', (dx, yd, dz), 56)]
    # sanita compacta com tanque
    sx, sz = BANHO['sanita']
    k = 44
    pe = [anel(a, b, y, n, k, 0, c, cr) for a, b, y, n, c, cr in (
        (.138, .250, .0, 3.0, .33, None), (.140, .253, .02, 3.0, .33, None), (.146, .262, .12, 2.9, .335, None), (.160, .286, .26, 2.6, .345, None),
        (.176, .305, .37, 2.4, .345, None), (.180, .309, .392, 2.4, .345, None), (.176, .305, .400, 2.4, .345, None))]
    wc = [loft('sanita', [[(x, y, max(z, .0)) for x, y, z in a] for a in pe], 'louca', (sx, 0, sz), sub=1)]
    for h0, h1, a, b, m in ((.402, .420, .180, .235, 'plastico'), (.422, .444, .183, .239, 'plastico')):
        wc.append(loft('sanita-tampo', [anel(a - .004, b - .004, h0, 2.5, k, 0, .420), anel(a, b, h0 + .004, 2.5, k, 0, .420), anel(a, b, h1 - .005, 2.5, k, 0, .420),
                                        anel(a - .006, b - .006, h1, 2.5, k, 0, .420)], m, (sx, 0, sz), sub=1))
    wc.append(caixa('sanita-tanque', (sx - .185, sx + .185), (.40, .775), (sz, sz + .165), 'louca', .022, 5))
    wc.append(caixa('sanita-tanque-tampa', (sx - .190, sx + .190), (.778, .808), (sz, sz + .172), 'louca', .010, 4))
    wc.append(torno('sanita-botao', [(.024, 0), (.024, .004), (.021, .006), (.0001, .006)], 'cromado', (sx, .808, sz + .085), 40))
    g['sanita'] = wc
    # lavatório suspenso de 55 cm, com o bordo a 0,80 m do chão e 0,65 m livres por baixo
    lx, lz = BANHO['lavatorio']
    def d(a, b, y, n, cz=0, m=.0):               # forma em D: a ao longo da parede, b para fora
        r = []
        for (x, yy, z), (xq, _, zq) in zip(anel(a, b, y, n, 56), anel(a, b, y, 9.0, 56)):
            if z < 0 and cz <= 0:                # costas direitas, encostadas à parede em toda a largura
                x, z = xq, zq
            r.append((-max((z if z > 0 else z * .92) + cz + .22, m), .80 - (.852 - yy) * .78, x))
        return r
    g['lavatorio'] = [loft('lavatorio', [d(.09, .07, .665, 2.4, .00, 0), d(.17, .14, .675, 2.5, -.01, 0), d(.235, .195, .735, 2.7, 0, 0), d(.268, .222, .80, 2.9, 0, 0), d(.275, .229, .838, 3.0, 0, 0),
                                         d(.272, .226, .848, 3.0, 0, 0), d(.262, .216, .852, 3.0, 0, 0), d(.222, .150, .851, 2.5, .036, .06), d(.212, .141, .842, 2.4, .036, .07), d(.185, .118, .775, 2.3, .036, .09),
                                         d(.120, .078, .735, 2.1, .036, .12), d(.030, .030, .728, 2, .030, .15)], 'louca', (lx, 0, lz), sub=1),
                      torno('lavatorio-valvula', [(.031, 0), (.031, .003), (.022, .006), (.0001, .006)], 'cromado', (lx - .25, .705, lz), 40),
                      tubo('sifao', [(lx - .25, .665, lz), (lx - .25, .50, lz), (lx - .20, .47, lz), (lx, .47, lz)], .016, 'cromado'),
                      tubo('sifao-rosacea', [(lx, .47, lz), (lx - .006, .47, lz)], .030, 'cromado'),
                      torno('sifao-copo', [(.0001, 0), (.030, 0), (.032, .01), (.032, .085), (.020, .095), (.0001, .095)], 'cromado', (lx - .25, .455, lz), 40)]
    g['torneira'] = monocomando(lx - .062, .799, lz)
    g['espelho'] = [cx('espelho', (XE - .026, XE - .021), (.90, 1.90), (1.675, 2.225), 'espelho', .0008), cx('espelho-costas', (XE - .021, XE - .001), (.91, 1.89), (1.685, 2.215), 'aluminio', 0)]     # base a 0,90 m: serve quem está sentado e protege a tinta por trás do lavatório
    # duche: misturadora termostática e rampa, na parede da corete
    dx, dz = 7.415, nz[0] + .009
    du = [tubo('misturadora', [(dx - .135, 1.06, dz + .062), (dx + .135, 1.06, dz + .062)], .021, 'cromado')]
    for s in (-1, 1):
        o = torno('misturadora-manipulo', [(.0225, 0), (.0225, .034), (.020, .038), (.0001, .038)], 'cromado', (dx + s * .135, 1.06, dz + .062), 40)
        o.rotation_euler = (0, math.radians(90 * s), 0)
        du.append(o)
        o = torno('misturadora-ligacao', [(.032, 0), (.032, .006), (.013, .010), (.013, .055), (.0001, .055)], 'cromado', (dx + s * .075, 1.06, dz), 40)
        o.rotation_euler = P(0, 0, 1).to_track_quat('Z', 'Y').to_euler()
        du.append(o)
    rx = dx + .20
    du.append(tubo('rampa', [(rx, 1.22, dz + .052), (rx, 1.92 if corte is None else min(1.92, corte), dz + .052)], .010, 'cromado'))
    for y in (1.24, 1.90):
        if not acima(y):
            du.append(tubo('rampa-apoio', [(rx, y, dz), (rx, y, dz + .054)], .012, 'cromado'))
    if not acima(1.62):                           # chuveiro na rampa, cabo e bicha até à misturadora
        o = torno('chuveiro', [(.0001, 0), (.046, 0), (.050, .004), (.050, .012), (.036, .022), (.014, .030), (.0001, .031)], 'cromado', (rx, 1.80, dz + .135), 48)
        o.rotation_euler = P(0, .62, -.6).to_track_quat('Z', 'Y').to_euler()
        du.append(o)
        du.append(tubo('chuveiro-cabo', [(rx, 1.815, dz + .118), (rx, 1.75, dz + .078), (rx, 1.66, dz + .068)], .0115, 'cromado', True))
        du.append(tubo('bicha', [(rx, 1.665, dz + .068), (rx - .01, 1.45, dz + .085), (rx + .035, .95, dz + .10), (rx - .06, .72, dz + .10), (dx + .06, .80, dz + .085), (dx + .015, 1.00, dz + .066), (dx + .01, 1.045, dz + .062)], .0068, 'cromado', True))
    g['duche'] = du
    # resguardo do duche dentro do nicho, de acesso frontal: vidro temperado de 6 mm e perfis de alumínio, painel fixo do lado da misturadora
    # e porta de correr do lado da entrada, com puxador em barra (pedido do cliente de 27 dez 2026). O cerâmico fica 10 mm à frente das paredes
    X0, T = nx[1] - .055, .010
    z0, z1 = nz[0] + T, nz[1] - T
    rs = [cx('resguardo-calha', (X0, X0 + .046), (1.905, 1.945), (z0, z1), 'aluminio', .001),
          cx('resguardo-perfil', (X0 + .004, X0 + .026), (0, 1.905), (z0, z0 + .020), 'aluminio', .001),
          cx('resguardo-vidro-fixo', (X0 + .012, X0 + .018), (.010, 1.905), (z0 + .018, z0 + .510), 'vidro', .0008),
          cx('resguardo-guia', (X0 + .008, X0 + .022), (0, .010), (z0 + .018, z0 + .510), 'aluminio', .001),
          cx('resguardo-porta', (X0 + .034, X0 + .040), (.014, 1.895), (z0 + .450, z1 - .017), 'vidro', .0008),
          cx('resguardo-batente', (X0 + .028, X0 + .046), (0, 1.905), (z1 - .020, z1), 'aluminio', .001),
          cx('resguardo-guia-porta', (X0 + .030, X0 + .044), (0, .018), (z0 + .480, z0 + .520), 'aluminio', .001)]
    rs += [cx('resguardo-rolete', (X0 + .029, X0 + .045), (1.86, 1.905), (z - .025, z + .025), 'aluminio', .001) for z in (z0 + .50, z1 - .065)]
    if corte is None or corte >= 1.32:            # puxador em barra, do lado de fora da porta, junto ao batente
        zp = z1 - .085
        rs.append(tubo('resguardo-puxador', [(X0 + .040, 1.00, zp), (X0 + .078, 1.00, zp), (X0 + .078, 1.30, zp), (X0 + .040, 1.30, zp)], .007, 'aluminio', res=12))
    g['resguardo'] = [o for o in rs if o]
    # porta interior lisa, lacada a branco, com ferragens em aço inox
    g['porta'] = porta_interior((7.7, 7.815), (1.525, 2.375), corte=corte) if porta else []
    tx = 8.36                                         # toalheiro na parede do fundo, entre a sanita e o duche (pedido do cliente de 26 dez 2026)
    ac = [tubo('toalheiro', [(tx - .21, 1.25, ZN + .001), (tx - .21, 1.25, ZN + .06), (tx + .21, 1.25, ZN + .06), (tx + .21, 1.25, ZN + .001)], .007, 'cromado'),
          tubo('papel-suporte', [(sx - .33, .74, ZN + .001), (sx - .33, .74, ZN + .06), (sx - .20 - .03, .74, ZN + .06)], .005, 'cromado')]
    def toalha(u, v):
        s = (u - .5) * 2
        q = max(-1, min(1, s * 1.0))
        frente = -.011 if s < 0 else .011
        t = abs(s)
        return (tx + .14 - v * .28 + .004 * math.sin(t * 5), 1.258 - max(0, t - .02) * (.40 if s < 0 else .50), ZN + .06 + (frente * min(1, t * 6)) + (.004 * math.sin(v * 9 + t * 3) * t))
    ac.append(folha('toalha', toalha, 60, 24, .006, 'toalha'))
    o = tubo('papel-rolo', [(sx - .325, .745, ZN + .06), (sx - .235, .745, ZN + .06)], .048, 'papel')
    ac.append(o)
    ac.append(torno('sabonete', [(0, 0), (.032, 0), (.034, .004), (.034, .105), (.028, .115), (.010, .118), (.010, .135), (0, .135)], 'ceramica-cinza', (XE - .075, .800, 1.76), sub=0))
    g['acessorios'] = ac
    return g


def banho(geo):
    """Casa de banho acessível do T2, com a parede z = 2,50 retirada só para a câmara.

    O nicho do duche lê-se nas folhas 3 e 13: 0,80 m (x 7,015 a 7,815) por 1,00 m (z 0,285 a 1,285), aberto para a casa de banho.
    A geometria mestre tinha-o como corete, com uma forra de 3 cm a tapá-lo; aqui segue-se a folha.
    Cerâmico só nas três paredes do duche; as outras são pintadas (decisão do cliente de 26 dez 2026)."""
    XE, XO, ZN, ZS = 9.6, 7.815, .105, 2.5
    nx, nz = (7.015, 7.815), (.285, 1.285)
    def par(n, x, z, y=(-.012, 2.72), m='placa-hidro'):
        return caixa(n, x, y, z, m, 0)
    T = 'hidro-tinta'
    par('norte', (7.7, 9.6), (-.1, ZN), m=T)
    par('leste', (9.6, 9.7), (-.1, 2.6), m=T)
    par('ombreira-n', (7.7, 7.815), (ZN, nz[0]), m=T)
    par('nicho-n', (nx[0], 7.7), (.185, nz[0]))
    par('nicho-o', (6.9, nx[0]), (.185, 1.385))
    par('nicho-s', (nx[0], 7.7), (nz[1], 1.385))
    par('ombreira-a', (7.7, 7.815), (nz[1], 1.525), m=T)
    caixa('corredor-parede', (6.4, 7.699), (0, 2.70), (1.3855, 1.39), 'tinta', 0)
    pavimento((6.4, 7.7), (1.39, 2.5), XO, ZN + 2.4)
    par('ombreira-b', (7.7, 7.815), (2.375, 2.6), m='tinta')     # já pintada: vista de tão perto, seria uma nesga verde à frente da porta
    par('verga', (7.7, 7.815), (1.525, 2.375), (2.125, 2.72), T)
    sul = [par('sul', (7.7, 9.7), (ZS, 2.6)), caixa('sul-branco', (7.7, 9.7), (0, 2.70), (ZS - .004, ZS), 'bandeira', 0)]
    caixa('teto', (6.9, 9.7), (TETO, TETO + .0125), (-.1, 2.6), 'tinta', 0)
    caixa('corredor', (6.4, 6.42), (0, 2.7), (1.3, 2.6), 'tinta', 0)
    caixa('laje-chao', (6.4, 9.7), (-.06, -.0115), (-.1, 2.6), 'betonilha', 0)
    imp = [caixa('impermeabilizacao', (nx[0], 8.05), (-.0112, -.0105), nz, 'impermeavel', 0)]
    # no duche, pintura acima do cerâmico
    for n, x, z in (('nn', nx, (nz[0], nz[0] + .001)), ('no', (nx[0], nx[0] + .001), nz), ('ns', nx, (nz[1] - .001, nz[1]))):
        caixa('pintura-' + n, x, (2.10, 2.70), z, T, 0)
    pinta([T], 3, 13)
    # impermeabilização das zonas de duche, sob o revestimento
    for x, z in ((nx, (nz[0], nz[0] + .0008)), ((nx[0], nx[0] + .0008), nz), (nx, (nz[1] - .0008, nz[1]))):
        imp.append(caixa('impermeabilizacao', x, (-.011, 2.10), z, 'impermeavel', 0))
    # no duche, cerâmico 30 x 60 até 2,10 m, do chão para cima, com perfil de remate nas duas arestas
    for face, u, ou in ((('z', nz[0], 1), nx, nx[1] - .6 * 2), (('x', nx[0], 1), nz, ZN), (('z', nz[1], -1), nx, nx[1] - .6 * 2)):
        for o, i, j in azulejo(face, u, (.10, 2.10), ou, 0) + azulejo(face, u, (0, .10), ou, 0, alt=.10):
            entra(o, 1 + j * 1.3 + (i % 4) * .35, 4, (0, 0, .12 * face[2]) if face[0] == 'z' else (.12 * face[2], 0, 0))
    pf = [caixa('perfil-remate', (nx[1] - .0025, nx[1] + .0012), (0, 2.103), z, 'aluminio', .0004) for z in ((nz[0] - .001, nz[0] + .0105), (nz[1] - .0105, nz[1] + .001))]
    entra(pf, 10, 4, (0, 0, 0))
    # nas outras paredes, rodapé branco de PVC de 10 cm, como em toda a casa (pedido do cliente de 30 dez 2026)
    for face, u, ou in ((('z', ZN, 1), (XO, XE), XO), (('x', XE, -1), (ZN, ZS), ZN), (('x', XO, 1), (ZN, nz[0]), ZN), (('x', XO, 1), (nz[1], 1.525), ZN), (('x', XO, 1), (2.375, ZS), ZN)):
        if face[0] == 'z':
            a, b, n = (u[0], face[1]), (u[1], face[1]), (0, face[2])
        else:
            a, b, n = (face[1], u[0]), (face[1], u[1]), (face[2], 0)
        o = rodape('rodape', a, b, n)
        if u != (2.375, ZS):
            entra(o, 17.5, 4, (0, .08, 0))
    # pavimento; no nicho, base de duche em resina branca, com o topo ao nível do grés
    ch = pavimento((XO, XE), (ZN, ZS), XO, ZN + 2.4)
    pavimento((7.7, XO), (1.525, 2.375), XO, ZN + 2.4)
    for o, i, j in ch:
        entra(o, 14 + (3 - j) * .9 + abs(i) * .4, 4, (0, .14, 0))   # do fundo para a porta
    g = mobiliario_banho()
    entra(g['base'], 16, 4, (0, .10, 0))
    entra(g['sanita'], 20, 5, (0, .20, .05))
    entra(g['lavatorio'], 23, 4, (-.20, 0, 0))
    entra(g['torneira'], 25, 4, (0, .14, 0))
    entra(g['espelho'], 26, 4, (-.14, 0, 0))
    entra(g['duche'], 24, 4, (0, 0, .16))
    entra(g['resguardo'], 28, 4, (0, .10, 0))
    entra(g['acessorios'], 28.4, 4, (0, .10, 0))
    sx, sz = BANHO['sanita']
    lx, lz = BANHO['lavatorio']
    # luz: a casa de banho é interior; plafond liso no teto e luz de reforço do lado da câmara
    for x, z, r, w in ((8.62, 1.25, .12, 30), (7.415, .80, .06, 13)):
        loft('luz-aro', [anel(q, q, h, 2, 56) for q, h in ((r + .012, 0), (r + .012, -.012), (r, -.016), (r, -.004))], 'plastico', (x, TETO, z), topo=False, fundo=False, sub=0)
        l = bpy.data.lights.new('plafond', 'AREA')
        l.shape, l.size, l.energy, l.color = 'DISK', r * 2, w, (1, .985, .955)
        o = bpy.data.objects.new('plafond', l)
        bpy.context.scene.collection.objects.link(o)
        o.location = P(x, TETO - .014, z)
        o.rotation_euler = (0, 0, 0)
        torno('luz-difusor', [(r, -.0135), (.0001, -.0135)], 'luz', (x, TETO, z), 56)
    luz_area('corredor-luz', (7.1, 2.6, 2.0), (6.6, .6, 1.8), (.3, .3), 9, (1, .985, .955))
    luz_area('enchimento', (8.75, 2.35, 3.3), (8.5, .9, .6), (1.6, .8), 3, (1, .99, .97))
    bpy.context.view_layer.update()
    for o in sul:
        o.visible_camera = False
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.035, .035, .035, 1)
    alvo('banho', 'Paredes', 'Tinta branca mate lavável', 'Em todas as paredes fora do duche.', (8.45, 1.62, ZN))
    alvo('banho', 'Duche', 'Cerâmico branco mate 30 x 60', 'Só nas paredes do duche.', (7.71, 1.50, nz[0] + .009))
    alvo('banho', 'Louças', 'Cerâmica branca', 'Lavatório suspenso e sanita compacta.', (sx - .10, .62, sz + .165))
    alvo('banho', 'Torneiras', 'Cromado', 'Com limitador de caudal.', (lx - .12, .90, lz))
    alvo('banho', 'Base de duche', 'Resina branca', 'Ao nível do chão, sem degrau.', (7.56, 0, .37))
    alvo('banho', 'Resguardo', 'Vidro temperado 6 mm e alumínio', 'Porta de correr, acesso frontal.', (7.80, 1.30, 1.00))


def monocomando(x, y, z):
    """Torneira monocomando de lavatório, com a bica virada para -x."""
    def f(L):
        return [[(-x0, y0 + h * a, w * b) for a, b in ((.5 * math.sin(q), math.cos(q)) for q in [2 * math.pi * i / 24 for i in range(24)])] for x0, y0, h, w in L]
    return [torno('monocomando', [(.0265, 0), (.0265, .004), (.0225, .008), (.0225, .095), (.024, .105), (.024, .126), (.020, .135), (.0001, .137)], 'cromado', (x, y, z), 64),
            loft('monocomando-bica', f(((.004, .070, .046, .018), (.05, .082, .034, .016), (.105, .081, .025, .0148), (.134, .074, .021, .0138), (.141, .069, .015, .012))), 'cromado', (x, y, z), sub=2),
            loft('monocomando-manipulo', f(((-.020, .139, .014, .015), (.03, .147, .013, .015), (.085, .159, .009, .012), (.105, .163, .006, .010))), 'cromado', (x, y, z), sub=2)]


def porta_interior(x, z, rev=0.0, corte=None, aberta=0.0, duas_faces=False):
    """Porta de batente lisa em parede ao longo de z, vista do lado +x: aro, guarnições, folha, puxador e dobradiças em inox.
    rev: espessura do revestimento da parede, em que as guarnições encostam. corte: cota do corte da casa inteira. aberta: ângulo, em
    radianos, de abertura da folha para o lado +x, à volta das dobradiças. duas_faces: guarnições também do lado -x."""
    x1 = x[1]
    cx = cortada(corte)
    folha = [cx('porta-folha', (x1 - .048, x1 - .008), (.006, 2.075), (z[0] + .022, z[1] - .022), 'lacado', .0015, 2)]
    r = []
    for a, b in ((z[0], z[0] + .020), (z[1] - .020, z[1])):
        r.append(cx('porta-aro', (x[0], x1 + rev), (0, 2.097), (a, b), 'lacado', .001))
    r.append(cx('porta-aro', (x[0], x1 + rev), (2.078, 2.098), z, 'lacado', .001))
    for xa, xb in (((x1 + rev, x1 + rev + .011),) if not duas_faces else ((x1 + rev, x1 + rev + .011), (x[0] - .011, x[0]))):
        for a, b in ((z[0] - .055, z[0] + .012), (z[1] - .012, z[1] + .055)):
            r.append(cx('guarnicao', (xa, xb), (0, 2.16), (a, b), 'lacado', .002, 2, veio='y'))
        r.append(cx('guarnicao', (xa, xb), (2.09, 2.16), (z[0] - .055, z[1] + .055), 'lacado', .002, 2))
    hz = z[0] + .085
    folha.append(torno('puxador-roseta', [(.025, 0), (.025, .006), (.022, .008), (.0001, .008)], 'inox', (x1 - .008, 1.05, hz), 40))
    folha[-1].rotation_euler = (0, math.radians(90), 0)
    folha.append(torno('puxador-roseta', [(.025, 0), (.025, .006), (.022, .008), (.0001, .008)], 'inox', (x1 - .008, .94, hz), 40))
    folha[-1].rotation_euler = (0, math.radians(90), 0)
    folha.append(tubo('puxador', [(x1 - .008, 1.05, hz), (x1 + .040, 1.05, hz), (x1 + .048, 1.05, hz + .012), (x1 + .048, 1.05, hz + .125)], .0095, 'inox'))
    for y in (.25, 1.03, 1.85):
        if corte is None or y < corte:
            r.append(tubo('dobradica', [(x1 - .002, y, z[1] - .021), (x1 - .002, y + .085, z[1] - .021)], .0065, 'inox'))
    r = [o for o in r if o]
    if aberta:
        e = bpy.data.objects.new('dobradica-eixo', None)
        bpy.context.scene.collection.objects.link(e)
        eixo = P(x1 - .002, 0, z[1] - .021)
        e.location = eixo
        for o in folha:
            o.parent = e
            o.matrix_parent_inverse = Matrix.Translation(-eixo)
        e.rotation_euler = (0, 0, -aberta)
        folha.append(e)
    return folha + r


def porta_em(origem, lado, largura, espessura, corte=None, aberta=0.0):
    """porta_interior colocada em planta, com guarnições dos dois lados. origem: (x, z) do canto do vão onde fica o puxador com a porta
    fechada; lado: para onde a porta abre ('+x', '-x', '+z' ou '-z'), com a folha à face desse lado e a dobradiça no outro canto do vão."""
    ps = porta_interior((0, espessura), (0, largura), 0.0, corte, aberta, True)
    e = bpy.data.objects.new('porta', None)
    bpy.context.scene.collection.objects.link(e)
    for o in ps:
        if o.parent is None:
            o.parent = e
    e.location = P(origem[0], 0, origem[1])
    e.rotation_euler = (0, 0, math.radians({'+x': 0, '+z': -90, '-z': 90, '-x': 180}[lado]))
    return e


AO_ALTO = [False]


def materiais_interior(geo):
    """Mesa de amostras: os seis materiais principais, com a mesma luz de janela, rasante, da esquerda.
    Ao largo a grelha é de 3 x 2; ao alto (telemóvel) é de 2 x 3, para nenhuma amostra ficar fora."""
    caixa('mesa', (-2, 2), (-.05, 0), (-2, 2), 'mesa', 0)
    L, H, G = .285, .215, .030
    # centros (x, z) por esta ordem: grés, cerâmico, compacto, branco liso, tinta, cromado
    if AO_ALTO[0]:
        pos = [(x, z) for z in (-(H + G), 0, H + G) for x in (-(L + G) / 2, (L + G) / 2)]
    else:
        pos = [(x, z) for z in (-(H + G) / 2, (H + G) / 2) for x in (-(L + G), 0, L + G)]
    cx, cz = zip(*pos)

    def peca(me, x, z, y):
        return _obj('amostra', me, 'gres', (x, y, z))
    # 1. grés: canto de peça, 8,5 mm
    o = peca(ladrilho_malha('gres-am', L, H, .0085, .0, 'gres', 'bordo-gres', .0006), cx[0], cz[0], .0085)
    # 2. cerâmico: três peças cortadas com junta fina
    for i, (x0, x1, z0, z1) in enumerate(((-L / 2, L / 2, -H / 2, .018), (-L / 2, -.030, .0205, H / 2), (-.0275, L / 2, .0205, H / 2))):
        peca(ladrilho_malha('cer-am', x1 - x0, z1 - z0, .007, .0, 'ceramico', 'bordo-branco', .0006), cx[1] + (x0 + x1) / 2, cz[1] + (z0 + z1) / 2, .009)
    caixa('cer-base', (cx[1] - L / 2 + .003, cx[1] + L / 2 - .003), (0, .0082), (cz[1] - H / 2 + .003, cz[1] + H / 2 - .003), 'junta-branca', 0)
    # 3. compacto de 12 mm, com o miolo escuro à vista, e um segundo bordo levantado
    tampo('amostra-compacto', (cx[2] - L / 2, cx[2] + L / 2), (0, .012), (cz[2] - H / 2, cz[2] + H / 2))
    o = tampo('amostra-compacto', (cx[2] + .010, cx[2] + L / 2 - .012), (.012, .024), (cz[2] + .012, cz[2] + H / 2 - .012))
    # 4. branco liso: frente lacada com puxador de porta em inox e troço de rodapé
    caixa('amostra-lacado', (cx[3] - L / 2, cx[3] + L / 2), (0, .019), (cz[3] - H / 2, cz[3] + H / 2), 'lacado', .0016, 3)
    caixa('amostra-rodape', (cx[3] - L / 2 + .018, cx[3] + L / 2 - .070), (.019, .033), (cz[3] - .002, cz[3] + .098 - .002), 'rodape', .004, 4)
    px, pz = cx[3] + L / 2 - .045, cz[3] - .062
    torno('puxador-roseta', [(.025, 0), (.025, .006), (.0225, .008), (.0001, .008)], 'inox', (px, .019, pz), 56)
    tubo('puxador', [(px, .020, pz), (px, .062, pz), (px - .003, .069, pz), (px - .010, .072, pz), (px - .128, .072, pz)], .0095, 'inox')
    # 5. tinta branca mate sobre placa de gesso laminado, pintada até ao fundo e nos bordos
    caixa('amostra-tinta', (cx[4] - L / 2, cx[4] + L / 2), (0, .0129), (cz[4] - H / 2, cz[4] + H / 2), 'tinta-rolo', .0008, 2)
    # 6. cromado: monocomando de lavatório, deitado de lado
    tp = monocomando(0, 0, 0)
    e = bpy.data.objects.new('monocomando', None)
    bpy.context.scene.collection.objects.link(e)
    for o in tp:
        o.parent = e
    # deitado: base para baixo na imagem, bica para a direita
    e.matrix_world = Matrix.Translation(P(cx[5] - .050, .0270, cz[5] + .070)) @ Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    luz_area('janela', (-1.55, .95, -.75), (.05, 0, .02), (.75, 1.0), 38, (1, .985, .955))
    bpy.data.objects['janela'].visible_glossy = True
    luz_area('ceu', (.9, 1.9, .9), (0, 0, 0), (1.8, 1.8), 7.5, (.985, .99, 1))
    mundo(forca=.55, rot=150, forca_sol=0, satura=.12)
    m = 'materiais-interior'
    alvo(m, 'Pavimento', 'Grés porcelânico mate 60 x 60, cinza claro', 'Toda a casa.', (cx[0] - .06, .0085, cz[0] - .02))
    alvo(m, 'Duche e cozinha', 'Cerâmico branco mate 30 x 60', 'Junta fina.', (cx[1] - .06, .009, cz[1] - .03))
    alvo(m, 'Bancada', 'Compacto cor cimento, 12 mm', 'Cozinha.', (cx[2] - .07, .012, cz[2] - .02))
    alvo(m, 'Portas, móveis e rodapé', 'Branco liso', 'Rodapé branco de PVC em toda a casa, cozinha e casa de banho incluídas.', (cx[3] - .06, .033, cz[3] + .045))
    alvo(m, 'Paredes e tetos', 'Tinta branca mate lavável', 'Todas as divisões.', (cx[4], .013, cz[4]))
    alvo(m, 'Torneiras', 'Cromado', 'Lavatório e duche.', (cx[5] - .055, .05, cz[5] + .03))


def mobiliario_quarto_b(corte=None):
    """Quarto central, nas posições do projeto do mobiliário: cama de solteiro feita, mesa de cabeceira com candeeiro, secretária com
    cadeira e cortinado. Só entra na casa inteira."""
    # cama de solteiro encostada à parede do quarto junto à empena, cabeceira na parede do corredor
    caixa('cabeceira', (5.60, 6.50), (.12, .95), (2.602, 2.67), 'tecido-claro', .028, 5)
    caixa('estrado', (5.60, 6.50), (.16, .30), (2.67, 4.66), 'carvalho', .006, 2)
    for u in (5.68, 6.42):
        for v in (2.75, 4.58):
            caixa('cama-pe', (u - .022, u + .022), (0, .16), (v - .022, v + .022), 'carvalho', .003, veio='y')
    caixa('colchao', (5.625, 6.475), (.30, .52), (2.695, 4.635), 'lencol', .045, 5)

    def col():
        return [caixa('c1', (5.615, 6.485), (.15, .535), (2.60, 4.645), 'preto', .05, 4), caixa('c2', (4.9, 7.2), (-.02, .012), (2.0, 5.4), 'preto', 0)]
    g = tecido_simulado('edredao-solteiro-v1', col, 72, 84, (5.34, 6.76), (3.22, 4.88), .60, semente=2)
    pano('edredao', amarrota(g, semente=2), 'lencol', .030)
    # manta dobrada aos pés (o pé da cama fica do lado de z maior)
    mt = g[3:-3, 60:80].copy()
    mt[..., 2] += .036
    lado = np.zeros_like(mt)
    q = (mt[..., 0] - mt[..., 0].mean())
    caida = np.clip((.55 - mt[..., 2]) / .12, 0, 1)
    lado[..., 0] = np.sign(q) * caida * .036
    pano('manta', mt + lado, 'tecido-verde', .010)
    almofada('almofada-cama', .62, .17, .46, 'lencol', (6.05, .70, 2.87), rot=(math.radians(52), .04, 0), semente=31, vinco=.016, expo=4, canto=.04)
    almofada('almofada-cama', .58, .15, .44, 'lencol', (6.06, .645, 3.04), rot=(math.radians(30), -.05, 0), semente=32, vinco=.016, expo=4, canto=.04)
    # mesa de cabeceira, com a gaveta para o quarto, e candeeiro
    a, b = 5.15, 5.55
    caixa('cabeceira-mesa', (a, b), (.18, .48), (2.605, 2.98), 'carvalho', .003, 2)
    caixa('cabeceira-gaveta', (a + .012, b - .012), (.19, .325), (2.978, 2.994), 'lacado', .002, 2)
    caixa('cabeceira-gaveta', (a + .012, b - .012), (.33, .47), (2.978, 2.994), 'lacado', .002, 2)
    for u in (a + .03, b - .03):
        for v in (2.635, 2.95):
            caixa('cabeceira-pe', (u - .013, u + .013), (0, .18), (v - .013, v + .013), 'carvalho', .002, veio='y')
    torno('candeeiro-pe', [(0, 0), (.050, 0), (.062, .02), (.070, .07), (.055, .13), (.020, .165), (.012, .18), (.012, .25), (0, .25)], 'ceramica-cinza', (5.35, .48, 2.78), sub=1)
    torno('candeeiro-aba', [(.095, 0), (.075, .17), (.0735, .17), (.0935, 0)], 'papel', (5.35, .70, 2.78), 56)
    # secretária junto à fachada e cadeira
    mesa((5.10, 6.30), (6.715, Z_INT), .75, .026, .05)
    cadeira(5.70, 6.645, '+z', semente=7)
    caixa('livro', (5.42, 5.64), (.75, .772), (6.98, 7.14), 'tecido-barro', .002)
    caixa('livro', (5.425, 5.635), (.772, .79), (6.985, 7.135), 'papel', .002)
    if corte is None or corte > 2.60:
        tubo('varao', [(3.66, 2.60, Z_INT - .10), (5.12, 2.60, Z_INT - .10)], .009, 'inox')
    cortinado((4.60, 5.02), (.015, 2.60 if corte is None else min(2.60, corte)), Z_INT - .10, 7, .042, 'cortina', semente=4)


def mobiliario_varanda():
    """Varanda, nas posições do projeto do mobiliário: mesa e duas cadeiras, no pavimento 3 cm abaixo do interior."""
    ps = mesa((8.35, 8.95), (7.895, 8.495), .72, .028, .045)
    for o in ps:
        o.location.z -= .03
    for x, frente, s in ((8.07, '+x', 8), (9.23, '-x', 9)):
        e, _ = cadeira(x, 8.195, frente, semente=s)
        e.location.z -= .03


def casa_inteira(geo):
    """Casa de bonecas: o T2 da frente visto de cima em oblíquo, com todas as divisões ao mesmo tempo (sala com cozinha linear, hall,
    corredor, dois quartos, casa de banho acessível, arrumo e varanda). As paredes estão cortadas a CORTE, sem teto; as portas interiores
    estão abertas. Luz de dia pelo céu aberto e sol suave do lado da fachada; fundo liso à volta do modelo."""
    c = CORTE
    casca_cortada(geo, c)
    mundo(forca=1.9, rot=0, sol=(32, 50), forca_sol=12)
    fundo_liso('#ffffff', 2.4)
    # pavimentos: grés 60 x 60 em toda a casa, com as juntas a partir da parede de cada divisão
    pavimento((-1.4, 3.50), (1.40, Z_INT), .5, Z_INT)                                      # cozinha, hall e sala, num só espaço
    pavimento((3.50, 7.70), (1.40, 2.50), .5, Z_INT)                                       # corredor
    pavimento((3.6, 6.5), (2.6, Z_INT), 3.6, Z_INT)                                        # quarto central
    pavimento((6.6, 9.6), (2.6, Z_INT), 6.6, Z_INT)                                        # quarto junto à empena
    pavimento((5.3, 6.9), (.105, 1.3), 5.3, 1.3)                                           # arrumo
    # âncoras do capítulo dos equipamentos (imagem_de casa-inteira): onde cada coisa fica nesta casa, à cota do corte das paredes
    alvo('casa-inteira', 'Climatização', 'Ar condicionado na sala', 'Pré-instalação nos quartos. Edifício todo elétrico, sem gás.', (2.44, CORTE, Z_INT - .06))
    alvo('casa-inteira', 'Água quente', 'Termoacumulador elétrico', 'No arrumo. Água quente elétrica, sem caldeira nem gás.', (6.1, CORTE, .16))
    alvo('casa-inteira', 'Cozinha e roupa', 'Placa de indução, forno, máquina de lavar louça e máquina de lavar roupa', 'Com os móveis e a bancada da apresentação.', (-1.08, .905, 4.62))
    alvo('casa-inteira', 'Energia', 'Painéis fotovoltaicos na cobertura', 'Quadro elétrico à entrada. A energia reparte-se pelas casas através da plataforma.', (1.7, CORTE, 1.33))
    alvo('casa-inteira', 'Plataforma', 'Instalada, com a infraestrutura e a gestão', 'Sensores por cabo, rede e servidor local.', (4.4, CORTE, 1.33))
    alvo('casa-inteira', 'Acessos', 'Elevador', 'Porta de entrada ao nível do patamar. O elevador serve os quatro pisos.', (.225, CORTE, 1.26))
    XE, XO, ZN, ZS, nx, nz = (BANHO[k] for k in ('XE', 'XO', 'ZN', 'ZS', 'nx', 'nz'))
    pavimento((XO, XE), (ZN, ZS), XO, ZN + 2.4)                                            # casa de banho
    pavimento((7.7, XO), (1.525, 2.375), XO, ZN + 2.4)
    # casa de banho: cerâmico só nas três paredes do duche, até ao corte, com perfil de remate; rodapé de grés nas outras
    for face, u, ou in ((('z', nz[0], 1), nx, nx[1] - 1.2), (('x', nx[0], 1), nz, ZN), (('z', nz[1], -1), nx, nx[1] - 1.2)):
        azulejo(face, u, (.10, c), ou, 0)
        azulejo(face, u, (0, .10), ou, 0, alt=.10)
    for z in ((nz[0] - .001, nz[0] + .0105), (nz[1] - .0105, nz[1] + .001)):
        caixa('perfil-remate', (nx[1] - .0025, nx[1] + .0012), (0, c), z, 'aluminio', .0004)
    for face, u, ou in ((('z', ZN, 1), (XO, XE), XO), (('x', XE, -1), (ZN, ZS), ZN), (('z', ZS, -1), (XO, XE), XO), (('x', XO, 1), (ZN, nz[0]), ZN),
                        (('x', XO, 1), (nz[1], 1.525), ZN), (('x', XO, 1), (2.375, ZS), ZN)):
        if face[0] == 'z':
            rodape('rodape', (u[0], face[1]), (u[1], face[1]), (0, face[2]))
        else:
            rodape('rodape', (face[1], u[0]), (face[1], u[1]), (face[2], 0))
    # rodapés: branco de PVC em toda a casa, cozinha e casa de banho incluídas (pedido do cliente de 30 dez 2026)
    for a, b, n in (((3.5, Z_INT), (3.5, 2.5), (-1, 0)), ((3.486, Z_INT), (1.6, Z_INT), (0, -1)),
                    ((-1.195, 3.03), (-.5, 3.03), (0, -1)), ((-.225, 1.4), (5.425, 1.4), (0, 1)), ((6.275, 1.4), (7.7, 1.4), (0, 1)),
                    ((7.7, 1.4), (7.7, 1.525), (-1, 0)), ((7.7, 2.375), (7.7, 2.5), (-1, 0)), ((7.7, 2.5), (7.575, 2.5), (0, -1)),
                    ((6.725, 2.5), (4.575, 2.5), (0, -1)), ((3.725, 2.5), (3.5, 2.5), (0, -1)),
                    ((9.6, 3.2), (9.6, Z_INT), (-1, 0)), ((6.6, 2.6), (6.6, Z_INT), (1, 0)), ((7.6, Z_INT), (9.586, Z_INT), (0, -1)), ((6.614, Z_INT), (6.7, Z_INT), (0, -1)),
                    ((3.6, 2.6), (3.6, Z_INT), (1, 0)), ((6.5, 2.6), (6.5, Z_INT), (-1, 0)), ((4.6, Z_INT), (6.486, Z_INT), (0, -1)), ((3.614, Z_INT), (3.7, Z_INT), (0, -1)),
                    ((4.575, 2.6), (6.5, 2.6), (0, 1))):
        rodape('rodape', a, b, n)
    for a, b, n in (((.2, Z_INT), (.7, Z_INT), (0, -1)), ((-1.4, Z_INT), (-.7, Z_INT), (0, -1)),
                    ((-1.4, 6.715), (-1.4, Z_INT), (1, 0)), ((-1.4, 3.13), (-1.4, 3.715), (1, 0)), ((-1.4, 3.13), (-.5, 3.13), (0, 1))):
        rodape('rodape', a, b, n)
    # portas interiores abertas, para as divisões se lerem; a da entrada abre contra o armário
    porta_em((-.225, 1.2), '+z', .90, .20, c, math.radians(85))
    porta_em((4.575, 2.5), '+z', .85, .10, c, math.radians(92))
    porta_em((7.575, 2.5), '+z', .85, .10, c, math.radians(92))
    porta_em((7.7, 1.525), '+x', .85, .115, c, math.radians(95))
    porta_em((5.425, 1.4), '-z', .85, .10, c, math.radians(80))
    # mobiliário e equipamento, os mesmos dos capítulos de cada divisão
    roupeiro((-1.4, -1.195), (1.4, 3.03), '+x', 3, 2.2, c)                                 # armário de entrada, do projeto
    mobiliario_cozinha(c)
    mobiliario_sala(c)
    mobiliario_quarto(c)
    mobiliario_quarto_b(c)
    mobiliario_banho(c, porta=False)
    mobiliario_varanda()


CONSTRUTORES = {'sala': sala, 'cozinha': cozinha, 'quarto': quarto, 'banho': banho, 'materiais-interior': materiais_interior, 'casa-inteira': casa_inteira}


# ---------------------------------------------------------------- render

def camara(cap):
    c = CAPITULOS[cap]
    c = {**c, **c['alto']} if AO_ALTO[0] else c
    cd = bpy.data.cameras.new('cam')
    o = bpy.data.objects.new('cam', cd)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    cd.lens = c['lente']
    cd.sensor_width = 36
    cd.clip_start = .03
    if c['cam']:
        o.location = P(*c['cam'])
        r, i = math.radians(c['rumo']), math.radians(c.get('inclinacao', 0.0))
        o.rotation_euler = P(math.sin(r) * math.cos(i), -math.sin(i), math.cos(r) * math.cos(i)).to_track_quat('-Z', 'Y').to_euler()
        cd.shift_y = c.get('desl', 0.0)
        if c.get('enquadra'):
            enquadra(o, c['enquadra'], c.get('margem', .06))
    else:
        o.location = P(*c['de'])
        o.rotation_euler = (P(*c['para']) - P(*c['de'])).to_track_quat('-Z', 'Y').to_euler()
    return o


def enquadra(o, caixa_xyz, margem):
    """Sem rodar a câmara, põe-na onde a caixa (x, y, z) do código cabe toda na imagem, com a margem dada de cada lado.
    A proporção da imagem é a do perfil (ao alto: RES_ALTO); a lente estreita-se temporariamente para a margem ser exata."""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = RES_ALTO if AO_ALTO[0] else PERFIS['final']['res']
    (x0, x1), (y0, y1), (z0, z1) = caixa_xyz
    pts = [P(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    cd = o.data
    lente = cd.lens
    cd.lens = lente / (1 - 2 * margem)
    bpy.context.view_layer.update()
    loc, _ = o.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [v for p in pts for v in p])
    cd.lens = lente
    o.location = loc
    print('CAMARA (%.2f, %.2f, %.2f) lente %.0f' % (loc.x, loc.z, -loc.y, lente), flush=True)


def monta(cap, ao_alto=False):
    AO_ALTO[0] = ao_alto
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _malhas.clear(), MT.clear(), ANIM.clear(), ALVOS.clear(), _media.clear(), ALFA.clear()
    c = CAPITULOS[cap]
    SALPICO[0] = c.get('salpico', 1.0)
    materiais()
    RITMO[0] = (c.get('n0', c['n']) - 1) / max(1, c['n'] - 1)
    CONSTRUTORES[cap](geometria())
    simplifica()
    return camara(cap)


def estado(t, limiar=.5):
    """Põe a cena na imagem t (pode ser fracionária). Uma peça a meio da mistura vê-se se já passou o limiar."""
    t = t * RITMO[0]
    for f in ANIM:
        f(t)
    for o, a in ALFA.items():
        o.hide_render = a <= limiar
    bpy.context.view_layer.update()


def _retrato(t):
    """Tudo o que os movimentos mudam, para saber se a imagem está parada."""
    estado(t)
    return [(o.hide_render, *(x for l in o.matrix_world for x in l)) for o in bpy.data.objects] + [
        n.outputs[0].default_value for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.name == 'pintura'] + list(ALFA.values())


def prepara(cap, res, amostras, fios):
    sc = bpy.context.scene
    r, c = sc.render, sc.cycles
    r.engine = 'CYCLES'
    c.device = 'CPU'
    c.samples = amostras
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .02 if amostras > 100 else .04
    c.adaptive_min_samples = 16
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'ACCURATE' if amostras > 100 else 'FAST'
    c.use_light_tree = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 8, 6, 4, 2, 12
    c.sample_clamp_indirect = 4.0
    c.sample_clamp_direct = 0
    c.blur_glossy = 1.0
    c.caustics_reflective = c.caustics_refractive = False
    c.seed = 3                      # semente fixa: com a câmara parada o grão não mexe de imagem para imagem
    c.use_animated_seed = False
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = res
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    if fios:
        r.threads_mode, r.threads = 'FIXED', fios
    vs = sc.view_settings
    vs.view_transform = 'AgX'
    vs.look = 'AgX - ' + CAPITULOS[cap].get('revelacao', 'Medium High Contrast')
    vs.exposure = CAPITULOS[cap]['exposicao']


def passes(cap, liga):
    """Clips: grava a luz com grão e as passagens de cor, normal e distância, em EXR."""
    sc = bpy.context.scene
    sc.view_layers[0].cycles.denoising_store_passes = liga
    sc.cycles.use_denoising = not liga
    im = sc.render.image_settings
    if liga:
        sc.cycles.use_adaptive_sampling = False
        if hasattr(im, 'media_type'):
            im.media_type = 'MULTI_LAYER_IMAGE'
        im.file_format = 'OPEN_EXR_MULTILAYER'
        im.color_mode = 'RGBA'
        im.color_depth = '16'
        im.exr_codec = 'ZIP'


PASSAGENS = 8      # quando há peças a mexer: passagens por imagem, cada uma com a sua parte das amostras
OBTURADOR = .5     # parte do intervalo entre imagens em que o obturador está aberto


def traca(t, n, destino, semente):
    """Traça a imagem t do clip para EXR. Parada, numa só passagem. Com peças a mexer, em várias: cada passagem apanha um instante diferente
    dentro do obturador e um limiar diferente da mistura. A média dá o arrasto do movimento e a passagem de transparente a cheio, sem grão a mais."""
    sc = bpy.context.scene
    c, r = sc.cycles, sc.render
    total = c.samples
    meio = OBTURADOR / 2
    a, b = max(0, t - meio), min(n - 1, t + meio)
    r0, r1 = _retrato(a), _retrato(b)
    mexe = r0 != r1 or any(0 < v < 1 for v in ALFA.values())
    k = min(PASSAGENS, total) if mexe else 1
    c.seed = semente
    r.image_settings.exr_codec = 'NONE' if k > 1 else 'ZIP'      # as passagens apagam-se a seguir
    partes = []
    for i in range(k):
        # os instantes seguem outra ordem que os limiares, para um não arrastar o outro
        estado(t if k == 1 else a + (b - a) * ((i * 3 + 1) % k + .5) / k, (i + .5) / k if k > 1 else .5)
        c.use_sample_subset = k > 1
        if k > 1:
            c.sample_offset, c.sample_subset_length = total * i // k, total * (i + 1) // k - total * i // k
        p = destino[:-4] + '.parte%d.exr' % i
        r.filepath = p
        bpy.ops.render.render(write_still=True)
        partes.append(p)
    c.use_sample_subset = False
    if k == 1:
        os.replace(partes[0], destino)
        return k
    m = [np.zeros((), np.float32)] * 4
    for i, p in enumerate(partes):
        q = le_exr(p)
        peso = (total * (i + 1) // k - total * i // k) / total
        for j in range(4):
            m[j] = m[j] + (np.minimum(np.nan_to_num(q[j]), 1e4) * peso).astype(np.float32)
        os.remove(p)
    grava_exr(m, destino)
    return k


CANAIS = [('Combined', 'RGB'), ('Denoising Albedo', 'RGB'), ('Denoising Normal', 'XYZ'), ('Denoising Depth', 'Z')]


def grava_exr(m, p):
    oiio = _oiio()
    a = np.concatenate([x if x.ndim == 3 else x[..., None] for x in m], -1).astype(np.float32)
    e = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], 'half')
    e.channelnames = tuple('%s.%s' % (n, l) for n, ls in CANAIS for l in ls)
    e.attribute('compression', 'zip')
    tmp = p[:-4] + '.junta.exr'
    o = oiio.ImageOutput.create(tmp)
    if not o or not o.open(tmp, e) or not o.write_image(a) or not o.close():
        raise RuntimeError('não foi possível gravar ' + p)
    os.replace(tmp, p)


def _oiio():
    try:
        import OpenImageIO as oiio
    except ImportError:
        import glob
        sys.path += glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'python', 'lib', 'python*', 'site-packages'))
        import OpenImageIO as oiio
    return oiio


def le_exr(p):
    """Devolve (luz, cor, normal, distância) em float32. O Blender grava uma parte do ficheiro por passagem."""
    i = _oiio().ImageInput.open(p)
    r, k = {}, 0
    while i.seek_subimage(k, 0):
        n = list(i.spec().channelnames)
        a = np.asarray(i.read_image(k, 0, 0, len(n), 'float'), np.float32)
        for j, x in enumerate(n):
            r['.'.join(x.split('.')[-2:])] = a[..., j]
        k += 1
    i.close()

    def c(nome, letras):
        return np.stack([r['%s.%s' % (nome, l)] for l in letras], -1)
    return c('Combined', 'RGB'), c('Denoising Albedo', 'RGB'), c('Denoising Normal', 'XYZ'), r.get('Denoising Depth.Z', r.get('Denoising Depth.V'))


class Oidn:
    """Tira o grão com a biblioteca que vem com o Blender."""

    def __init__(s, fios=0):
        import ctypes as C, glob
        s.C = C
        lib = sorted(glob.glob(os.path.join(os.path.dirname(bpy.utils.resource_path('LOCAL')), 'lib', 'libOpenImageDenoise.so*')))
        L = s.L = C.CDLL(lib[0])
        V, Z, I, S = C.c_void_p, C.c_size_t, C.c_int, C.c_char_p
        for f, r, a in (('oidnNewDevice', V, [I]), ('oidnSetDeviceInt', None, [V, S, I]), ('oidnCommitDevice', None, [V]), ('oidnNewFilter', V, [V, S]),
                        ('oidnSetSharedFilterImage', None, [V, S, V, I, Z, Z, Z, Z, Z]), ('oidnSetFilterBool', None, [V, S, C.c_bool]),
                        ('oidnCommitFilter', None, [V]), ('oidnExecuteFilter', None, [V]), ('oidnReleaseFilter', None, [V]),
                        ('oidnGetDeviceError', I, [V, C.POINTER(S)])):
            g = getattr(L, f)
            g.restype, g.argtypes = r, a
        s.d = L.oidnNewDevice(1)
        if fios:
            L.oidnSetDeviceInt(s.d, b'numThreads', fios)
        L.oidnCommitDevice(s.d)

    def __call__(s, luz, cor=None, normal=None, limpo=False, nome=b'color', hdr=True):
        C, L = s.C, s.L
        h, w = luz.shape[:2]
        f = L.oidnNewFilter(s.d, b'RT')
        r = np.empty((h, w, 3), np.float32)
        g = [(nome, np.ascontiguousarray(luz, np.float32)), (b'output', r)]
        if cor is not None:
            g += [(b'albedo', np.ascontiguousarray(cor, np.float32)), (b'normal', np.ascontiguousarray(normal, np.float32))]
        for n, a in g:
            L.oidnSetSharedFilterImage(f, n, a.ctypes.data, 3, w, h, 0, 0, 0)
        if nome == b'color':
            L.oidnSetFilterBool(f, b'hdr', hdr)
            L.oidnSetFilterBool(f, b'cleanAux', limpo)
        L.oidnCommitFilter(f)
        L.oidnExecuteFilter(f)
        e = C.c_char_p()
        if L.oidnGetDeviceError(s.d, C.byref(e)):
            raise RuntimeError(e.value)
        L.oidnReleaseFilter(f)
        return r


def _media_caixa(a, r):
    """Média em quadrado de lado 2r+1."""
    for ax in (0, 1):
        b = np.concatenate([np.repeat(a.take([0], ax), r + 1, ax), a, np.repeat(a.take([-1], ax), r, ax)], ax)
        c = np.cumsum(b, ax, dtype=np.float64)
        n = a.shape[ax]
        a = ((c.take(range(2 * r + 1, 2 * r + 1 + n), ax) - c.take(range(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


def _vizinhos(a):
    """Mínimo e máximo de cada ponto e dos oito à volta."""
    lo = hi = a
    for ax in (0, 1):
        n = a.shape[ax]
        i, j = np.maximum(np.arange(n) - 1, 0), np.minimum(np.arange(n) + 1, n - 1)
        lo = np.minimum(np.minimum(lo, lo.take(i, ax)), lo.take(j, ax))
        hi = np.maximum(np.maximum(hi, hi.take(i, ax)), hi.take(j, ax))
    return lo, hi


class Filtro:
    """Média no tempo, ponto a ponto, só onde a superfície não mudou.

    Quando a luz da sala muda (teto a fechar, parede a ficar branca) a imagem vizinha é primeiro levada ao brilho da atual,
    medido em zona larga; só se rejeita o que mudou em pequeno, como uma sombra ou uma mancha de sol a mexer."""

    def __init__(s, caminho, fios=0):
        s.caminho, s.lidas, s.dn = caminho, {}, Oidn(fios)

    def le(s, i):
        if i not in s.lidas:
            luz, cor, nor, dis = le_exr(s.caminho(i))
            luz = np.minimum(np.nan_to_num(luz), 60)
            s.lidas[i] = (luz, cor, nor, dis, np.minimum(luz, 4) @ np.array([.3, .55, .15], np.float32) + .004)
        return s.lidas[i]

    def __call__(s, t, i0, i1, destino):
        L0, A0, N0, D0, Y0 = s.le(t)
        h, larg = L0.shape[:2]
        e = max(1, h // 225)                         # as médias de zona fazem-se em blocos de e x e: igual à vista e muito mais rápido

        def red(x):
            if e == 1:
                return x
            x = np.pad(x, ((0, -h % e), (0, -larg % e)), 'edge')
            return x.reshape(x.shape[0] // e, e, x.shape[1] // e, e).mean((1, 3))

        def amp(x):
            return x if e == 1 else x.repeat(e, 0).repeat(e, 1)[:h, :larg]

        largo, curto = max(8, h // 7 // e), max(4, h // 36 // e)
        # quanto pode a média de uma zona variar só por causa do grão: não se confunde grão com sombra
        r0, v0 = red(Y0), red(Y0 * Y0)
        folga = .19 ** 2 + 8 * np.maximum(_media_caixa(v0, curto) / np.square(_media_caixa(r0, curto)) - 1, 0) / ((2 * curto + 1) * e) ** 2
        graos = 8 * np.maximum(_media_caixa(v0, largo) / np.square(_media_caixa(r0, largo)) - 1, 0) / ((2 * largo + 1) * e) ** 2
        # nos contornos e na rede cada imagem apanha uma mistura diferente das duas superfícies: aceita-se o que cabe entre os vizinhos
        # do ponto, senão nunca entram na média e ficam a cintilar
        a0, a1 = _vizinhos(A0)
        n0, n1 = _vizinhos(N0)
        d0, d1 = _vizinhos(np.minimum(D0, 100)[..., None])
        S, A, N = L0.copy(), A0.copy(), N0.copy()
        W = np.ones(L0.shape[:2], np.float32)
        Pc, Py = L0.copy(), Y0.copy()                # a contribuição mais forte de cada ponto, para cortar faíscas
        for k in range(max(i0, t - JANELA), min(i1, t + JANELA) + 1):
            if k == t or not os.path.exists(s.caminho(k)):
                continue
            l, a, n, d, y = s.le(k)
            fora = lambda v, lo, hi: np.maximum(np.maximum(lo - v, v - hi), 0).max(-1)
            g = ((fora(a, a0, a1) < .07) & (fora(n, n0, n1) < .25) & (fora(np.minimum(d, 100)[..., None], d0, d1) < .015 * np.minimum(D0, 100) + .002)).astype(np.float32)
            r0, r = red(Y0 * g), red(y * g)
            G = np.clip((_media_caixa(r0, largo) + 1e-4) / (_media_caixa(r, largo) + 1e-4), .3, 3.3)
            # só conta como mudança de luz o que passa bem acima do grão; o resto deixava a imagem a respirar
            G = np.log(G)
            G = np.exp(G ** 3 / (G * G + .11 ** 2 + 2 * graos))
            q = np.log((_media_caixa(r0, curto) + 1e-3) / (_media_caixa(r * G, curto) + 1e-3))
            w = g * amp(np.exp(-np.square(q) / folga)) * (1 - .35 * abs(k - t) / JANELA)
            G = amp(G)
            c = l * (w * G)[..., None]
            S += c
            yk = y * w * G
            m = yk > Py
            Pc[m], Py[m] = c[m], yk[m]
            A += a * w[..., None]
            N += n * w[..., None]
            W += w
        for k in [k for k in s.lidas if k < t - JANELA]:
            del s.lidas[k]
        # faísca: um só instante a pesar muito mais do que todos os outros juntos
        resto = (S - Pc) / np.maximum(W - 1, .5)[..., None]
        teto = _media_caixa(np.minimum(resto @ np.array([.3, .55, .15], np.float32), 4), 2) * 10 + .5
        f = np.where(W > 2.5, np.minimum(1, teto / np.maximum(Py, 1e-4)), 1)[..., None]
        S = S - Pc * (1 - f)
        W = W[..., None]
        A, N = A / W, N / W
        A = np.clip(s.dn(A, nome=b'albedo'), 0, 1)
        N = s.dn(N, nome=b'normal')
        grava_final(s.dn(S / W, A, N, True), destino)


def grava_final(a, p):
    """Aplica a mesma revelação do render (vista e exposição da cena) e grava em PNG."""
    sc = bpy.context.scene
    h, w = a.shape[:2]
    im = bpy.data.images.new('revelada', w, h, float_buffer=True)
    b = np.ones((h, w, 4), np.float32)
    b[..., :3] = a[::-1]
    im.pixels.foreach_set(b.ravel())
    s = sc.render.image_settings
    if hasattr(s, 'media_type'):
        s.media_type = 'IMAGE'
    s.file_format, s.color_mode, s.color_depth = 'PNG', 'RGB', '8'
    tmp = p[:-4] + '.parte.png'
    im.save_render(tmp, scene=sc)
    bpy.data.images.remove(im)
    os.replace(tmp, p)


def ancoras(cap, cam, res=(1920, 1080)):
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    r = []
    for a, b, c, p in ALVOS.get(cap, []):
        q = w2c(sc, cam, p)
        o = cam.matrix_world.translation
        v = p - o
        t, onde, _, _, ob, _ = sc.ray_cast(bpy.context.view_layer.depsgraph, o, v.normalized(), distance=v.length - .03)
        if t and not ob.name.startswith(('vidro', 'sul')) or not (.02 < q.x < .98 and .03 < q.y < .97):
            print('AVISO âncora tapada ou fora da imagem:', cap, a, ob.name if t else '', round(q.x, 2), round(1 - q.y, 2))
        r.append({'rotulo': a, 'material': b, 'detalhe': c, 'x': round(q.x, 4), 'y': round(1 - q.y, 4)})
    return r


MOVIMENTOS = {
    'sala': [
        (0, 3, 'Sala em obra: laje à vista em cima, camada de betão no pavimento, placas de gesso com as juntas barradas.'),
        (3, 20, 'As placas do teto falso fecham por baixo da laje, fiada a fiada.'),
        (20, 38, 'A tinta branca cobre primeiro o teto, depois as paredes.'),
        (37, 56, 'O grés assenta em fiadas, da janela para a porta.'),
        (53, 61, 'Entra o rodapé, depois as tomadas e o aparelho de ar condicionado.'),
        (56, 77, 'A cozinha, aberta para a sala, e os móveis chegam, e a sala fica pronta.')],
    'cozinha': [
        (0, 10, 'O grés do pavimento sobe na parede da bancada, numa fiada de 60 x 60.'),
        (8, 22, 'Os módulos baixos e os altos encostam, da fachada para dentro.'),
        (20, 27, 'A bancada pousa e o copete remata a parede.'),
        (25, 33, 'Entram o lava-loiça, a placa e a torneira.'),
        (31, 37, 'A cozinha fica pronta a usar.')],
    'quarto': [],
    'banho': [
        (0, 16, 'No duche, o cerâmico sobe fiada a fiada sobre a impermeabilização. As outras paredes passam a tinta branca.'),
        (14, 22, 'O grés entra no chão. No duche assenta a base de resina branca, ao mesmo nível.'),
        (20, 30, 'Entram a sanita, o lavatório, as torneiras e o espelho.'),
        (27, 33, 'Entram o resguardo do duche e os acessórios.')],
    'materiais-interior': [],
    'casa-inteira': [],
}


def escreve_json():
    """guiao-interiores.json e ancoras-interiores.json, sempre a partir da cena: nada é escrito à mão."""
    g = {'versao': 1, 'data': '2026-12-25',
         'leitura': 'camara, movimento e imagens são para a produção e não se mostram. foco é o centro do recorte ao alto, de 0 a 1 a partir do canto '
                    'superior esquerdo. movimento usa frações da duração do clip. imagens 1 quer dizer só imagem final.',
         'referencial': 'metros, como em guiao.json: x ao longo das fachadas, y para cima, z positivo para a frente. Posições no piso 1 (pavimento a y = 3,24); '
                        'a fração T2-frente repete-se igual nos pisos 1 a 3. A vista exterior foi tirada à altura do piso 1.',
         'nota': 'Acabamentos de referência. Mobiliário indicativo.', 'capitulos': []}
    anc = {}
    for cap, c in CAPITULOS.items():
        cam = monta(cap)
        prepara(cap, (1920, 1080), 8, 0)
        estado(c['n'] - 1)
        anc[cap] = ancoras(cap, cam)
        v = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        q = cam.matrix_world.translation
        real = c['cam'] is not None
        dy = PP if real else 0
        k = {'posicao': [round(q.x, 3), round(q.z + dy, 3), round(-q.y, 3)], 'direcao': [round(v.x, 4) + 0.0, round(v.z, 4) + 0.0, round(-v.y, 4) + 0.0],
             'lente_mm': c['lente'], 'sensor_mm': 36, 'deslocamento_vertical': round(cam.data.shift_y, 4), 'parada': True}
        n, m = c['n'], c.get('n0', c['n'])
        g['capitulos'].append({
            'id': cap, 'imagens': n, 'ips': c['ips'], 'duracao_s': round(n / c['ips'], 2) if n > 1 else 0, 'foco': c['foco'], 'camara': k,
            'movimento': [{'de': round(a / (m - 1), 3), 'ate': round(b / (m - 1), 3), 'acao': t} for a, b, t in MOVIMENTOS[cap]],
            'nota': g['nota'] if real else 'Acabamentos de referência.'})
    for cap in ('materiais-interior', 'casa-inteira'):
        cam = monta(cap, True)
        prepara(cap, RES_ALTO, 8, 0)
        estado(0)
        anc[cap + '-m'] = ancoras(cap, cam, RES_ALTO)
    # a casa inteira publica-se recortada ao que não é fundo (recortar-casa-inteira.py escreve o recorte): as âncoras passam para esse recorte
    rc = os.path.join(AQUI, 'recorte-casa-inteira.json')
    if os.path.exists(rc):
        with open(rc) as f:
            rec = json.load(f)
        for k in ('casa-inteira', 'casa-inteira-m'):
            r = rec.get(k)
            for p in (anc.get(k) or []) if r else []:
                if isinstance(p.get('x'), float) and p['x'] == p['x']:
                    p['x'], p['y'] = round((p['x'] - r['l']) / r['w'], 4), round((p['y'] - r['t']) / r['h'], 4)
    for nome, d in (('guiao-interiores.json', g), ('ancoras-interiores.json', anc)):
        with open(os.path.join(AQUI, nome), 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
            f.write('\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--capitulo', choices=list(CAPITULOS))
    ap.add_argument('--perfil', choices=('prova', 'media', 'final'), default='prova')
    ap.add_argument('--imagens', help='a-b (inclusive), a partir de 0')
    ap.add_argument('--saida', default='.')
    ap.add_argument('--imagem-final', action='store_true')
    ap.add_argument('--instante', type=int, help='com --imagem-final: outra imagem do clip em vez da última (provas)')
    ap.add_argument('--vertical', action='store_true', help='com --imagem-final: <id>-m.png, 1080x1350 (materiais-interior e casa-inteira)')
    ap.add_argument('--ancoras', action='store_true')
    ap.add_argument('--vista', help='traça só a panorâmica da frente do edifício para este ficheiro .exr (é chamado sozinho quando falta)')
    ap.add_argument('--guarda-exr', action='store_true', help='não apaga <saida>/bruto no fim')
    ap.add_argument('--fios', type=int, default=0)
    ap.add_argument('--amostras', type=int)
    ap.add_argument('--res', help='1280x720')
    a = ap.parse_args()
    if a.vista:
        traca_vista(a.vista, a.fios)
        return
    if a.ancoras:
        escreve_json()
        return
    if not a.capitulo:
        ap.error('falta --capitulo')
    cap = CAPITULOS[a.capitulo]
    pf = PERFIS['imagem-final'] if a.imagem_final else PERFIS[a.perfil]
    if a.vertical and not (a.imagem_final and cap.get('alto')):
        ap.error('--vertical só com --imagem-final e um capítulo com versão ao alto (materiais-interior, casa-inteira); os outros recortam-se pelo foco')
    res = tuple(map(int, a.res.split('x'))) if a.res else RES_ALTO if a.vertical else pf['res']
    os.makedirs(a.saida, exist_ok=True)
    n = cap['n']
    if a.imagem_final:
        lista = [(n - 1, os.path.join(a.saida, a.capitulo + ('-m' if a.vertical else '') + ('' if a.instante is None else '-i%04d' % a.instante) + '.png'))]
    else:
        i0, i1 = map(int, a.imagens.split('-')) if a.imagens else (0, n - 1)
        lista = [(i, os.path.join(a.saida, '%s-%04d.png' % (a.capitulo, i))) for i in range(i0, min(i1, n - 1) + 1)]
    falta = [(i, p) for i, p in lista if not (os.path.exists(p) and os.path.getsize(p) > 0)]
    print('%s: %d imagens, %d por fazer' % (a.capitulo, len(lista), len(falta)), flush=True)
    if not falta:
        return
    t = time.time()
    monta(a.capitulo, a.vertical)
    prepara(a.capitulo, res, a.amostras or pf['amostras'], a.fios)
    sc = bpy.context.scene
    print('CENA %.1f s, %d objetos' % (time.time() - t, len(bpy.data.objects)), flush=True)
    if a.imagem_final or n == 1:
        t = time.time()
        estado(n - 1 if a.instante is None else a.instante)
        p = falta[0][1]
        sc.render.filepath = p[:-4] + '.parte.png'
        bpy.ops.render.render(write_still=True)
        os.replace(sc.render.filepath, p)
        print('IMAGEM %s final %.1f s' % (a.capitulo, time.time() - t), flush=True)
        return
    bruto = os.path.join(a.saida, 'bruto')
    os.makedirs(bruto, exist_ok=True)
    exr = lambda i: os.path.join(bruto, '%s-%04d.exr' % (a.capitulo, i))
    f = Filtro(exr, a.fios)
    por_filtrar = [i for i, _ in falta]
    destino = dict(falta)
    # só se traçam as imagens que ainda contam para algum PNG em falta
    precisa = [i for i, _ in lista if any(abs(i - j) <= JANELA for j in por_filtrar)]
    for i in precisa:
        t, k = time.time(), 0
        if not os.path.exists(exr(i)):
            passes(a.capitulo, True)
            k = traca(i, n, exr(i), i + 1)
        t1 = time.time()
        while por_filtrar and (por_filtrar[0] + JANELA <= i or i == precisa[-1]):
            j = por_filtrar.pop(0)
            f(j, 0, n - 1, destino[j])                      # aproveita vizinhas de outra parte do clip, se já existirem
        print('IMAGEM %s %04d %.1f s em %d passagens + filtro %.1f s' % (a.capitulo, i, t1 - t, k, time.time() - t1), flush=True)
    if not a.guarda_exr and all(os.path.exists(os.path.join(a.saida, '%s-%04d.png' % (a.capitulo, i))) for i in range(n)):
        for i in range(n):
            if os.path.exists(exr(i)):
                os.remove(exr(i))


if __name__ == '__main__':
    main()
