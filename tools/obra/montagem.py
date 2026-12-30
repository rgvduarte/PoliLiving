#!/usr/bin/env python3
"""Animação da construção: capa, terreno, nucleo, paredes, lajes, fachada, varandas, cobertura e preco.

Corre com um Python que tenha o módulo bpy (Blender 5.3 ou superior) e a cena de base.py:

  python tools/obra/montagem.py --capitulo paredes --perfil final --saida <pasta>            todas as imagens do clip
  python tools/obra/montagem.py --capitulo paredes --perfil final --imagens 0-59 --saida .   só uma parte (a contar de 0)
  python tools/obra/montagem.py --capitulo paredes --imagem-final --saida <pasta>            só a última, 1920x1080, mais amostras
  python tools/obra/montagem.py --compor --capitulo paredes --saida <pasta>                  junta as duas coisas (sem Blender)
  python tools/obra/montagem.py --ancoras                                                    posição dos pontos na imagem final

--capitulo aceita vários ids separados por vírgulas ou 'todos', um processo por capítulo.

O QUE FICA EM DISCO
    <saida>/<id>/bruto/NNNN.png    imagens traçadas; as que já existem são saltadas, por isso o mesmo comando retoma
    <saida>/<id>.png               imagem final; se já existir não se repete (apagar para voltar a traçar)
    <saida>/<id>/NNNN.png          imagens compostas a 1920x1080, prontas para montar-clips.sh
    ancoras-montagem.json          pontos do guião em frações da imagem (0 a 1, a partir do canto superior esquerdo)

COMO SE POUPA TEMPO SEM CINTILAR
    De terreno a varandas a câmara de obra é a mesma e está parada. Cada imagem só traça os retângulos onde alguma coisa
    mudou desde a anterior (peça, sombra, material); o resto é copiado. Na composição, o que nunca mudou no capítulo vem da
    imagem final do capítulo anterior, com toda a nitidez; no fim, 8 imagens a mais passam o clip para a imagem final do próprio.
    varandas acaba com a câmara a aproximar-se e cobertura começa com ela a subir: esses troços são traçados por inteiro.
    capa: a câmara aproxima-se, todas as imagens são traçadas. preco: câmara parada, a mesma vista em que a capa acaba; passa
    da capa para o fim do dia e as casas acendem-se, tudo na composição, a partir de três imagens (capa.png,
    preco/bruto/apagado.png e preco.png).

COMO SE MONTA
    Uma só grua, um só gancho. A ponta da lança está sempre na vertical da peça e há sempre cabo, moitão e gancho; nunca há duas
    peças no ar. Em cada etapa a grua leva uma ou duas peças do estaleiro ao sítio (classe Icada, método ica): sobe acima do que
    já está de pé, anda para o lado e só depois desce. As outras peças assentam em cadência rápida, com uma descida de 36 cm e
    sem cabos (método assenta), de baixo para cima e um piso de cada vez, como numa obra filmada em intervalos.

SEQUÊNCIA (factos do projeto e do fabricante; ver guiao.json)
    fundações, núcleo piso a piso, parede central com escoras nos topos, empenas com escoras por fora, lajes de baixo para cima,
    camada de betão depois das lajes de cada piso, saída das escoras, Baupanel (malha, betão, branco), caixilhos, postes inteiros,
    rede de baixo para cima, caixa de acesso à cobertura, camadas da cobertura e painéis solares.
    Imagem final de cobertura: o canto da frente do lado direito fica aberto em degrau (Obra.DEGRAU), para se verem as camadas, e
    as duas mesas de painéis desse quadrante não entram.

ESCOLHAS DE CENA, NÃO SÃO DADOS DO PROJETO
    Forma e profundidade das fundações, terreno de obra, forma, tamanho e posição da grua, cabos e balancins, escoras e maciços,
    divisão das paredes Baupanel em elementos, espessuras e cores das camadas da cobertura, canto aberto e o tempo de tudo isto.
"""
import argparse, glob, json, math, os, subprocess, sys, time
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
B = bpy = Vector = None          # só se carregam quando é preciso traçar


def _blender():
    global B, bpy, Vector
    if B is None:
        import base
        import bpy as _bpy
        from mathutils import Vector as _V
        B, bpy, Vector = base, _bpy, _V
        _receitas()


# ---------------------------------------------------------------- capítulos

IPS = 24
OBRA = dict(pos=(26.0, 9.5, 36.5), alvo=(1.0, 11.0, 0.0), lente=27.0, roda=0.0)      # o edifício inteiro e a ponta da lança
PERTO = dict(pos=(21.0, 8.0, 30.0), alvo=(2.6, 6.3, 0.0), lente=26.5, roda=0.0)      # um terço mais perto: a rede lê-se como rede
ALTO = dict(pos=(20.0, 25.5, 13.0), alvo=(3.2, 12.6, 1.9), lente=30.0, roda=0.6)       # para ver as caleiras por cima da rede
CAPA = dict(pos=(25.8, 1.75, 35.6), alvo=(1.6, 7.0, 0.0), lente=28.0, roda=0.0)
LONGE = dict(pos=(27.6, 1.80, 38.2), alvo=(1.6, 7.0, 0.0), lente=28.0, roda=0.0)

# dur em segundos; camaras: percurso [(instante, câmara)]; foco: centro do recorte ao alto
CAPITULOS = {
    'capa': dict(dur=3.0, camaras=[(0, LONGE), (3.0, CAPA)], hora='fim_de_tarde', amostras=dict(final=24), foco=[0.47, 0.5]),
    'terreno': dict(dur=4.2, camaras=[(0, OBRA)], hora='tarde', foco=[0.5, 0.62]),
    'nucleo': dict(dur=6.1, camaras=[(0, OBRA)], hora='tarde', foco=[0.5, 0.62]),
    'paredes': dict(dur=7.9, camaras=[(0, OBRA)], hora='tarde', foco=[0.5, 0.62]),
    'lajes': dict(dur=7.5, camaras=[(0, OBRA)], hora='tarde', foco=[0.5, 0.62]),
    'fachada': dict(dur=5.8, camaras=[(0, OBRA)], hora='tarde', foco=[0.5, 0.62]),
    'varandas': dict(dur=7.2, camaras=[(0, OBRA), (5.45, OBRA), (7.1, PERTO)], hora='tarde', foco=[0.5, 0.5]),
    'cobertura': dict(dur=6.8, camaras=[(0, PERTO), (2.1, ALTO)], hora='tarde', foco=[0.5, 0.6], repouso=(21.0, 11.8, -12.0)),
    'preco': dict(dur=3.0, camaras=[(0, CAPA)], hora='crepusculo', foco=[0.47, 0.5]),
}
ORDEM = list(CAPITULOS)
MONTAGEM = ORDEM[1:-1]

PERFIS = {
    'prova': dict(res=(640, 360), amostras=8, limiar=0.1),
    'media': dict(res=(960, 540), amostras=8, limiar=0.1),
    'final': dict(res=(1920, 1080), amostras=24, limiar=0.09),
    'imagem-final': dict(res=(2880, 1620), amostras=48, limiar=0.03),
}


def n_imagens(cap):
    return int(round(CAPITULOS[cap]['dur'] * IPS)) + 1


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def camara_em(cap, t):
    c = CAPITULOS[cap]['camaras']
    if t <= c[0][0]:
        return c[0][1]
    for (t0, a), (t1, b) in zip(c, c[1:]):
        if t < t1:
            u = (t - t0) / (t1 - t0)
            # capa: arranque e paragem muito leves, movimento quase constante
            u = suave(u) if cap != 'capa' else u + 0.10 * math.sin(2 * math.pi * u) / (2 * math.pi) * -4
            m = lambda p, q: p + (q - p) * u
            return dict(pos=tuple(map(m, a['pos'], b['pos'])), alvo=tuple(map(m, a['alvo'], b['alvo'])), lente=m(a['lente'], b['lente']), roda=m(a['roda'], b['roda']))
    return c[-1][1]


class Projecao:
    """Câmara em eixos do projeto. A inclinação divide-se entre rodar a câmara e deslocar a objetiva (prumadas direitas)."""

    def __init__(s, c, aspeto=16 / 9):
        s.c, s.p = c, np.array(c['pos'], float)
        d = np.array(c['alvo'], float) - s.p
        h = math.hypot(d[0], d[2])
        s.rumo, total = math.atan2(d[0], -d[2]), math.atan2(d[1], h)      # rumo 0 olha para -z do projeto
        s.incl = total * c['roda']
        s.tan = 18.0 / c['lente']
        s.desl = math.tan(total - s.incl) / (2 * s.tan)                     # em larguras de imagem, como no Blender
        s.asp = aspeto
        cr, sr, ci, si = math.cos(s.rumo), math.sin(s.rumo), math.cos(s.incl), math.sin(s.incl)
        f = np.array([sr * ci, si, -cr * ci])
        r = np.array([cr, 0.0, sr])
        s.R = np.stack([r, np.cross(r, f), f])                              # direita, cima, frente

    def __call__(s, q):
        """(x, y) de 0 a 1 a partir do canto superior esquerdo, e a distância segundo o eixo."""
        v = (np.asarray(q, float) - s.p) @ s.R.T
        w = np.maximum(v[..., 2], 1e-3)
        x = v[..., 0] / w / (2 * s.tan)
        y = v[..., 1] / w / (2 * s.tan) - s.desl
        return np.stack([0.5 + x, 0.5 - y * s.asp], -1), v[..., 2]


# ---------------------------------------------------------------- materiais da obra

def _receitas():
    S, T = B._simples, B._RECEITAS
    T.update({
        'terra': lambda k: _terra(k),
        'cal': lambda k: S(k, (0.72, 0.71, 0.68), 0.95),
        'sapata': lambda k: B._betao(k, (0.33, 0.325, 0.31), peca=0.03, riscas=0.0, rug=0.8, forca=1.3),
        'betonagem': lambda k: _betonagem(k),
        'parede_obra': lambda k: _parede_obra(k),
        'reboco_av': lambda k: _avanco(k, (0.80, 0.79, 0.765), 0.92, 2),
        'epoxi_av': lambda k: _avanco(k, (0.265, 0.268, 0.265), 0.58, 0),
        'isolamento': lambda k: S(k, (0.62, 0.66, 0.69), 0.8),
        'placas': lambda k: _placas(k),
        'tela': lambda k: S(k, (0.075, 0.077, 0.08), 0.7),
        'grua': lambda k: _chapa_usada(k, (0.50, 0.485, 0.43), 0.40),
        'grua_lanca': lambda k: _chapa_usada(k, (0.47, 0.46, 0.415), 0.42, 0.4),
        'grua_escuro': lambda k: _chapa_usada(k, (0.040, 0.041, 0.044), 0.55, 0.6),
        'grua_metal': lambda k: S(k, (0.34, 0.34, 0.33), 0.38, 0.9),
        'grua_vidro': lambda k: S(k, (0.020, 0.026, 0.030), 0.08),
        'grua_sinal': lambda k: _chapa_usada(k, (0.52, 0.30, 0.045), 0.5),
        'lastro': lambda k: S(k, (0.13, 0.13, 0.125), 0.7),
        'madeira_obra': lambda k: S(k, (0.23, 0.165, 0.10), 0.9),
        'pneu': lambda k: S(k, (0.024, 0.023, 0.022), 0.92),
        'cabo': lambda k: S(k, (0.035, 0.035, 0.038), 0.5, 0.3),
        'escora': lambda k: S(k, (0.42, 0.43, 0.44), 0.42, 0.8),
    })


def _chapa_usada(nome, cor, rug, sujo=1.0):
    """Pintura de máquina com uso: tom irregular, escorridos, e poeira da obra nas partes baixas e nas horizontais."""
    m, n, s = B._novo(nome)
    g = n.no('ShaderNodeNewGeometry')
    p = g.outputs['Position']
    q = n.no('ShaderNodeTexCoord').outputs['Object']
    tom = n.faixa(n.ruido(q, 0.9, 5, 0.65), 0.3, 0.7, 1 - 0.13 * sujo, 1 + 0.07 * sujo)
    risco = n.faixa(n.ruido(B._escala(n, q, (5.0, 5.0, 0.35)), 1.0, 3, 0.6), 0.52, 0.72, 0, 0.38 * sujo)
    cima = n.faixa(n.no('ShaderNodeSeparateXYZ', {0: g.outputs['Normal']}).outputs[2], 0.5, 0.95, 0, 0.35 * sujo)
    po = n.conta('MAXIMUM', n.conta('MULTIPLY', n.faixa(_altura_mundo(n).outputs[2], 0.1, 1.6, 0.75, 0.0), n.faixa(n.ruido(p, 1.7, 4), 0.3, 0.7, 0.4, 1.0)), n.conta('MAXIMUM', cima, risco))
    c = n.mistura(po, n.vezes(cor, tom), (0.20, 0.165, 0.115))
    B._principal(n, s, cor, Base_Color=c, Roughness=n.conta('ADD', rug, n.conta('MULTIPLY', po, 0.4)), Specular_IOR_Level=0.45)
    return m


def _altura_mundo(n):
    return n.no('ShaderNodeSeparateXYZ', {0: n.no('ShaderNodeNewGeometry').outputs['Position']})


def _terra(nome):
    """Terra de obra: seca e clara à superfície, mais escura e húmida onde se escavou."""
    m, n, s = B._novo(nome)
    p = n.no('ShaderNodeNewGeometry').outputs['Position']
    f = n.conta('MULTIPLY', B._variacao(n, 'dirt_floor', p, 2.7, 0.35), n.faixa(n.ruido(p, 0.16, 4, 0.6), 0.3, 0.7, 0.80, 1.20))
    z = _altura_mundo(n).outputs[2]
    c = n.mistura(n.faixa(z, -0.62, -0.42, 1, 0), (0.275, 0.222, 0.160), (0.190, 0.142, 0.092))
    alt = n.imagem(B.textura('dirt_floor')['altura'], B._escala(n, p, 1 / 2.7), caixa=False)
    b = n.no('ShaderNodeBump', {'Height': alt, 'Strength': 0.8, 'Distance': 0.03})
    B._principal(n, s, (0.27, 0.205, 0.14), Base_Color=n.vezes(c, f), Roughness=0.95, Normal=b.outputs[0], Specular_IOR_Level=0.2)
    return m


def _prop(n, nome):
    return n.no('ShaderNodeAttribute', attribute_type='OBJECT', attribute_name=nome).outputs['Fac']


def _betonagem(nome):
    """Betão feito em obra: escuro e húmido quando entra (seco = 0), claro no fim (seco = 1)."""
    m, n, s = B._novo(nome)
    co = n.no('ShaderNodeNewGeometry').outputs['Position']
    f, h, _ = B._mapeado(n, 'betao-macro', co, 4.0)
    q = _prop(n, 'seco')
    c = n.mistura(q, (0.150, 0.148, 0.141), (0.270, 0.267, 0.256))
    B._principal(n, s, (0.31, 0.305, 0.29), Base_Color=n.vezes(c, f), Roughness=n.faixa(q, 0, 1, 0.42, 0.85), Normal=B._relevo(n, h), Specular_IOR_Level=0.35)
    return m


def _frente(n, eixo, prop, largura, ruido):
    """1 onde a camada já chegou: coordenada do objeto (m) abaixo da propriedade, com um bordo irregular."""
    co = n.no('ShaderNodeTexCoord').outputs['Object']
    v = n.no('ShaderNodeSeparateXYZ', {0: co}).outputs[eixo]
    p = n.no('ShaderNodeNewGeometry').outputs['Position']
    v = n.conta('ADD', v, n.conta('MULTIPLY', n.conta('SUBTRACT', n.ruido(p, 1.5, 4, 0.6), 0.5), ruido))
    return n.faixa(n.conta('SUBTRACT', _prop(n, prop), v), -largura, largura, 0, 1)


def _parede_obra(nome):
    """Parede Baupanel em obra: núcleo isolante com malha de aço, betão projetado (cinza) e tinta branca (branco), por alturas."""
    m, n, s = B._novo(nome)
    p = n.no('ShaderNodeNewGeometry').outputs['Position']
    q = n.no('ShaderNodeSeparateXYZ', {0: p})
    fio = lambda v, passo, meia: n.conta('LESS_THAN', n.conta('PINGPONG', v, passo / 2), meia)
    malha = n.conta('MAXIMUM', fio(q.outputs[0], 0.16, 0.010), fio(q.outputs[2], 0.16, 0.010))
    onda = n.faixa(n.conta('PINGPONG', q.outputs[0], 0.04), 0, 0.04, 0.90, 1.05)
    junta = fio(n.conta('ADD', q.outputs[0], 0.2), 1.2, 0.012)
    eps = n.mistura(malha, n.vezes((0.60, 0.665, 0.70), onda), (0.20, 0.215, 0.23))
    eps = n.mistura(junta, eps, (0.24, 0.26, 0.28))
    fb, hb, _ = B._mapeado(n, 'betao-macro', p, 4.0)
    a, b = _frente(n, 2, 'cinza', 0.07, 0.55), _frente(n, 2, 'branco', 0.05, 0.35)
    c = n.mistura(a, eps, n.vezes((0.285, 0.282, 0.272), fb))
    c = n.mistura(b, c, (0.80, 0.79, 0.765))
    alt = n.conta('MULTIPLY', n.conta('MULTIPLY', a, n.conta('SUBTRACT', 1.0, b)), n.conta('MULTIPLY', n.ruido(p, 14, 3), 0.012))
    B._principal(n, s, Base_Color=c, Roughness=0.9, Normal=B._relevo(n, alt), Specular_IOR_Level=0.25)
    return m


def _avanco(nome, cor, rug, eixo):
    """Camada fina que se estende: transparente até a frente chegar (propriedade avanco, em metros no eixo do objeto)."""
    m, n, s = B._novo(nome)
    b = n.no('ShaderNodeBsdfPrincipled', {'Base Color': cor, 'Roughness': rug, 'Specular IOR Level': 0.25})
    x = n.no('ShaderNodeMixShader', {0: _frente(n, eixo, 'avanco', 0.05, 0.35), 1: n.no('ShaderNodeBsdfTransparent').outputs[0], 2: b.outputs[0]})
    n.t.links.new(x.outputs[0], s.inputs[0])
    return m


def _placas(nome):
    """Isolamento em placas, com as juntas à vista."""
    m, n, s = B._novo(nome)
    t = n.no('ShaderNodeTexBrick', {'Vector': n.no('ShaderNodeNewGeometry').outputs['Position'], 'Scale': 1.0, 'Mortar Size': 0.012, 'Mortar Smooth': 0.2, 'Brick Width': 1.25,
                                    'Row Height': 0.6, 'Color1': (0.50, 0.585, 0.65), 'Color2': (0.55, 0.63, 0.69), 'Mortar': (0.20, 0.24, 0.27)}, offset=0.5)
    B._principal(n, s, (0.52, 0.60, 0.66), Base_Color=t.outputs[0], Roughness=0.85)
    return m


# ---------------------------------------------------------------- estado da cena

def _veu(k):
    """Rede dos clips: uma chapa com a transparência que a quadrícula verdadeira tem naquela direção de olhar e com a quadrícula
    desenhada só até onde os píxeis a conseguem mostrar. Quando 5 cm não chegam a dois píxeis e meio, desenha-se um fio em cada
    dois, ou em cada quatro. Assim lê-se como rede e não cintila. As imagens finais usam a rede verdadeira."""
    m, n, s = B._novo(k)
    g = n.no('ShaderNodeNewGeometry')
    N, I, P = g.outputs['Normal'], g.outputs['Incoming'], g.outputs['Position']
    escalar = lambda a, b: n.no('ShaderNodeVectorMath', {0: a, 1: b}, operation='DOT_PRODUCT').outputs['Value']
    ponto = lambda a, b: n.conta('ABSOLUTE', escalar(a, b))
    T = n.no('ShaderNodeVectorMath', {0: N, 1: (0, 0, 1)}, operation='CROSS_PRODUCT').outputs[0]
    frente = n.conta('MAXIMUM', ponto(N, I), 0.05)
    p, f, d = B.MALHA_PASSO, B.MALHA_FIO, B.MALHA_FUNDO
    px = n.no('ShaderNodeValue')                                     # tamanho de um píxel a um metro; posto por poe_camara
    px.name, px.outputs[0].default_value = 'pixel', 0.001
    pe = n.conta('MULTIPLY', n.no('ShaderNodeCameraData').outputs['View Z Depth'], px.outputs[0])

    def cobre(e):
        """Parte tapada pelos fios que se repetem segundo e."""
        c = n.conta('MINIMUM', n.conta('MULTIPLY_ADD', n.conta('DIVIDE', ponto(e, I), frente), d / p, f / p), 1.0)
        vista = n.conta('SQRT', n.conta('MAXIMUM', n.conta('SUBTRACT', 1.0, n.conta('POWER', ponto(e, I), 2.0)), 0.02))
        largo = n.conta('DIVIDE', n.conta('MULTIPLY', escalar(e, P), 2 * math.pi), p)
        onda, resta = 0.0, 1.0
        for j in range(3):                                           # passo de 5, 10 e 20 cm
            q = n.conta('DIVIDE', n.conta('MULTIPLY', vista, p * 2 ** j), pe)
            ve = n.faixa(q, 2.2, 3.4, 0, 1)
            c1 = n.conta('COSINE', n.conta('DIVIDE', largo, 2.0 ** j))
            onda = n.conta('ADD', onda, n.conta('MULTIPLY', c1, n.conta('MULTIPLY', ve, resta)))
            resta = n.conta('MULTIPLY', resta, n.conta('SUBTRACT', 1.0, ve))
        forte = n.conta('MULTIPLY', n.conta('SINE', n.conta('MULTIPLY', c, math.pi)), VEU['onda'] * 2 / math.pi)
        return n.conta('MINIMUM', n.conta('MAXIMUM', n.conta('ADD', n.conta('MULTIPLY', c, VEU['tapa']), n.conta('MULTIPLY', onda, forte)), 0.0), 1.0)
    livre = n.conta('MULTIPLY', n.conta('SUBTRACT', 1.0, cobre(T)), n.conta('SUBTRACT', 1.0, cobre((0, 0, 1))))
    # diante do topo das lajes a rede verdadeira fica encostada ao betão e faz sombra a si própria
    laje = n.conta('GREATER_THAN', n.conta('FLOORED_MODULO', _altura_mundo(n).outputs[2], 3.24), 3.24 - 0.40)
    cor = n.vezes(tuple(VEU['tom'] * q for q in (0.98, 1.0, 1.02)), n.conta('MULTIPLY_ADD', laje, -VEU['encosto'], 1.0))
    metal = n.no('ShaderNodeBsdfAnisotropic', {'Color': cor, 'Roughness': 0.45})
    lado = n.no('ShaderNodeMixShader', {0: 0.4, 1: n.no('ShaderNodeBsdfDiffuse', {'Color': cor}).outputs[0], 2: n.no('ShaderNodeBsdfTranslucent', {'Color': cor}).outputs[0]})
    m1 = n.no('ShaderNodeMixShader', {0: 0.65, 1: metal.outputs[0], 2: lado.outputs[0]})
    m2 = n.no('ShaderNodeMixShader', {0: livre, 1: m1.outputs[0], 2: n.no('ShaderNodeBsdfTransparent').outputs[0]})
    n.t.links.new(m2.outputs[0], s.inputs[0])
    return m


VEU = dict(tom=0.42, tapa=0.92, onda=0.9, encosto=0.40)     # acertados pela rede verdadeira na imagem final de varandas


def _rede_veu(comp, alt, esp, montantes):
    """A rede de base.py sem a quadrícula: só a moldura e, no lugar dela, uma face com o material _veu."""
    m, a, h, q = B.Malha(), comp / 2, alt / 2, 0.025
    m.caixa(-a, a, h - q, h, -esp / 2, esp / 2, 0.002, 1)
    m.caixa(-a, a, -h, -h + q, -esp / 2, esp / 2, 0.002, 1)
    for u in montantes:
        for lado in (-1, 1):
            c = u + lado * 0.0135
            if -a + 0.01 < c < a - 0.01:
                m.caixa(c - 0.0115, c + 0.0115, -h + q, h - q, -esp / 2, esp / 2, 0.002, 1)
    m._junta([(-a, -h + q, 0), (a, -h + q, 0), (a, h - q, 0), (-a, h - q, 0)], [(0, 1, 2, 3)], 0)
    return m


class Cena:
    """Lista de acontecimentos. O estado de qualquer instante calcula-se do zero, por isso pode começar-se em qualquer imagem."""

    def __init__(s):
        s.ev, s.b0, s.filhos, s.atual, s.lideres = [], {}, {}, {}, []

    def junta(s, cap, t0, dur, objs, fn, nasce=True):
        """fn(u) devolve um dicionário com d=(dx, dy, dz) em metros do projeto, rot, esc, ver e propriedades do material.
        nasce: antes do acontecimento o objeto não existe. Sem isso, o acontecimento só conta a partir de t0."""
        objs = objs if isinstance(objs, (list, tuple)) else [objs]
        for o in objs:
            if o not in s.b0:
                s.b0[o] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy())
                s.filhos[o] = list(o.children_recursive)
        s.ev.append((ORDEM.index(cap), t0, dur, objs, fn, nasce))

    def estado(s, cap, t):
        c, r = ORDEM.index(cap), {}
        for k, t0, dur, objs, fn, nasce in s.ev:
            if c < k or (c == k and t < t0):
                if nasce:
                    for o in objs:
                        r[o] = dict(ver=False)
                continue
            u = 1.0 if c > k or dur <= 0 else min((t - t0) / dur, 1.0)
            e = fn(u)
            for o in objs:
                r.setdefault(o, {}).update({'ver': True, **e})
        return r

    def aplica(s, cap, t):
        """Põe a cena no instante t e devolve os contornos (pontos em eixos Blender, com sombra ou não) do que mudou."""
        novo, mudou, cont = s.estado(cap, t), [], []
        for o, e in novo.items():
            if s.atual.get(o) != e:
                mudou.append(o)
        cont += [s.contorno(o) for o in mudou if o in s.atual and s.atual[o]['ver']]
        for o in mudou:
            e, (l, r, k) = novo[o], s.b0[o]
            ver = e['ver']
            if s.atual.get(o, {}).get('ver') != ver:
                for q in [o] + s.filhos[o]:
                    q.hide_render = q.hide_viewport = not ver
            if ver:
                o.location = l + Vector(B.P(*e.get('d', (0, 0, 0))))
                if 'rot' in e:
                    o.rotation_euler = (r[0] + e['rot'][0], r[1] + e['rot'][1], r[2] + e['rot'][2])
                if 'esc' in e:
                    o.scale = e['esc']
                for p in e:
                    if p not in ('ver', 'd', 'rot', 'esc'):
                        if callable(e[p]):
                            e[p](o)
                        else:
                            o[p] = float(e[p])
                            for q in s.filhos[o]:
                                if p in q:
                                    q[p] = float(e[p])
                o.update_tag()
        s.atual = novo
        bpy.context.view_layer.update()
        cont += [s.contorno(o) for o in mudou if novo[o]['ver']]
        return [c for c in cont if c is not None]

    def contorno(s, o):
        pts = []
        for q in [o] + s.filhos[o]:
            if q.type == 'MESH' and not q.get('sem_caixa'):
                pts += [q.matrix_world @ Vector(c) for c in q.bound_box]
        return (np.array(pts), bool(o.visible_shadow)) if pts else None


def _cai(u):
    """Fração do caminho que falta: chega depressa, pousa devagar."""
    return (1 - u) ** 2.6


# ---------------------------------------------------------------- grua, cabos e balancim

GRUA = (18.0, -34.0)             # centro de rotação (x, z)
PIVO = -0.37 + 3.45              # eixo de articulação da lança, RECUO metros atrás do centro
RECUO = 1.5
TRO, NTRO = 12.2, 5              # troços da lança telescópica
REPOUSO = (13.6, 11.8, -12.0)    # onde o gancho espera, por cima do estaleiro (x, y, z)
FOLGA = 1.3                      # da ponta da lança ao gancho, no mínimo


def _rz(a, p):
    """Roda (x, y, z) de a radianos no plano da fachada."""
    c, s = math.cos(a), math.sin(a)
    p = np.asarray(p, float)
    return np.stack([c * p[..., 0] - s * p[..., 1], s * p[..., 0] + c * p[..., 1], p[..., 2]], -1)


class Icada:
    """Uma peça pendurada. chaves: [(t, x, y, z, graus)] com o ponto de baixo da peça; entre a primeira e a de largar manda a grua.
    O caminho é uma linha quebrada no tempo, amaciada: arranca e pousa parado, como uma máquina pesada."""
    MOLA = 0.085

    def __init__(s, t0, chaves, larga, base, prende, eixo, larg, cai=1.15, sobe=1.5, livre=14.05):
        """livre: cota do que já está de pé em redor; depois de largar, o balancim só anda para o lado acima dela; base: ponto de baixo no sítio final; prende: pontos de fixação no sítio final."""
        h, e = 1 / 96, 3.2 * s.MOLA
        k = np.array([(q[0], *q[1:4], math.radians(q[4] if len(q) > 4 else 0)) for q in chaves], float)
        s.t0, s.ta, s.ts, s.tf = t0, k[0, 0] - e, larga + e, k[-1, 0] + e
        s.ts_, s.base = np.arange(s.ta - 0.5, s.tf + 0.5, h), np.array(base, float)
        n = int(math.ceil(3.2 * s.MOLA / h))
        g = np.exp(-0.5 * (np.arange(-n, n + 1) * h / s.MOLA) ** 2)
        g /= g.sum()
        s.v = np.stack([np.convolve(np.pad(np.interp(s.ts_, k[:, 0], k[:, j]), n, 'edge'), g, 'valid') for j in range(1, 5)], -1)
        s.fim = k[-1, 1:]
        s.prende, s.eixo, s.larg, s.cai, s.sobe, s.livre = np.array(prende, float), eixo, larg, cai, sobe, livre

    def pose(s, t):
        """(ponto de baixo, ângulo) no instante t do capítulo."""
        if t >= s.tf:
            return s.fim[:3].copy(), float(s.fim[3])
        q = [float(np.interp(t, s.ts_, s.v[:, j])) for j in range(4)]
        return np.array(q[:3]), q[3]

    def desloca(s, origem, t):
        """Deslocação e rotação de um objeto cuja origem fica em 'origem' quando a peça está no sítio."""
        b, a = s.pose(t)
        o = np.asarray(origem, float)
        return b + _rz(a, o - s.base) - o, a

    def fixacoes(s, t):
        b, a = s.pose(min(t, s.ts))
        return b + _rz(a, s.prende - s.base), a

    def gancho(s, t):
        q = s.fixacoes(t)[0].mean(0)
        return q + (0, s.cai + s.sobe, 0)


class Grua:
    """Grua móvel sobre camião. Uma só lança, um só gancho: a ponta está sempre na vertical da peça e há um cabo da ponta ao gancho."""

    def __init__(s, cena):
        s.cena, s.linha = cena, None
        gx, gz = GRUA
        T = B.TERRENO + 0.01
        c = B.Malha()
        c.caixa(-9.0, 5.4, T + 0.80, T + 1.18, -0.62, 0.62, 0.04, 1)                                  # longarina
        c.caixa(-7.2, 5.4, T + 1.18, T + 1.46, -1.33, 1.33, 0.05, 0)                                  # plataforma
        for a, b in ((-7.1, -5.75), (-4.15, -1.75), (3.25, 5.3)):                                      # caixas laterais entre os rodados
            for z in (-1, 1):
                c.caixa(a, b, T + 0.62, T + 1.16, *sorted((z * 0.80, z * 1.31)), 0.04, 0)
                c.caixa(a + 0.12, b - 0.12, T + 0.70, T + 1.08, *sorted((z * 1.30, z * 1.325)), 0.01, 1)
        c.caixa(-9.5, -7.45, T + 0.70, T + 1.70, -1.27, 1.27, 0.14, 0)                                # cabina de estrada
        c.caixa(-9.42, -7.55, T + 1.70, T + 2.72, -1.20, 1.20, 0.20, 0)
        c.caixa(-9.445, -9.2, T + 1.78, T + 2.52, -1.05, 1.05, 0.05, 2)
        c.caixa(-9.56, -9.44, T + 0.70, T + 1.0, -1.25, 1.25, 0.03, 1)
        for z in (-1.205, 1.205):
            c.caixa(-9.15, -8.05, T + 1.80, T + 2.48, z - 0.006, z + 0.006, 0, 2)
        for x in (-8.45, -6.45, -4.95, -0.95, 0.55, 2.05):
            for z in (-1.12, 1.12):
                c.tubo((x, T + 0.58, z - 0.20), (x, T + 0.58, z + 0.20), 0.58, 26, 3, True)
                c.tubo((x, T + 0.58, z - 0.215), (x, T + 0.58, z + 0.215), 0.27, 18, 4, True)
                c.tubo((x, T + 0.58, z - 0.24), (x, T + 0.58, z + 0.24), 0.10, 12, 1, True)
                c.caixa(x - 0.68, x + 0.68, T + 1.19, T + 1.25, z - 0.24, z + 0.24, 0.02, 1)
        for x in (-2.95, 4.75):                                                                        # estabilizadores em prancha
            c.caixa(x - 0.15, x + 0.15, T + 0.86, T + 1.14, -3.35, 3.35, 0.02, 4)
            for z in (-3.3, 3.3):
                c.tubo((x, T + 0.12, z), (x, T + 1.30, z), 0.075, 12, 4, True)
                c.caixa(x - 0.55, x + 0.55, T - 0.01, T + 0.10, z - 0.55, z + 0.55, 0.01, 5)
        s.camiao = B._obj('grua-camiao', c.fazer('camiao', 6), B.P(gx, 0, gz), ['grua', 'grua_escuro', 'grua_vidro', 'pneu', 'grua_metal', 'madeira_obra'], 'grua')
        t = B.Malha()                                                                                  # torre que roda; frente para +x
        t.tubo((0, T + 1.44, 0), (0, T + 1.74, 0), 0.92, 28, 1, True)
        t.caixa(-3.0, 1.35, T + 1.74, T + 2.12, -1.18, 1.18, 0.05, 0)
        for k in range(3):                                                                             # contrapeso em lastros
            t.caixa(-4.35, -2.85, T + 1.80 + 0.44 * k, T + 2.21 + 0.44 * k, -1.36, 1.36, 0.04, 6)
        for z in (-0.46, 0.46):                                                                        # orelhas da articulação
            t.caixa(-RECUO - 0.45, -RECUO + 0.75, T + 2.10, T + 3.72, z - 0.05, z + 0.05, 0.03, 0)
        t.tubo((-RECUO, PIVO, -0.55), (-RECUO, PIVO, 0.55), 0.14, 16, 4, True)
        t.caixa(-2.7, -0.2, T + 2.12, T + 2.95, 0.62, 1.16, 0.05, 0)
        t.caixa(-0.45, 1.42, T + 1.95, T + 3.35, -1.40, -0.62, 0.10, 0)
        t.caixa(0.10, 1.435, T + 2.45, T + 3.22, -1.415, -0.605, 0.03, 2)
        for q in range(9):
            t.caixa(-2.55 + 0.26 * q, -2.42 + 0.26 * q, T + 2.30, T + 2.80, 1.155, 1.175, 0, 1)
        s.torre = B._obj('grua-torre', t.fazer('torre', 7), B.P(gx, 0, gz), ['grua', 'grua_escuro', 'grua_vidro', 'pneu', 'grua_metal', 'madeira_obra', 'lastro'], 'grua')
        s.trocos = []
        for k in range(NTRO):
            a, h = 0.46 - 0.055 * k, 0.60 - 0.072 * k
            l = B.Malha()
            # secção com o fundo arredondado, como as lanças verdadeiras
            sec = [(-a, h), (a, h), (a, -h * 0.35), (a * 0.62, -h * 0.86), (0, -h), (-a * 0.62, -h * 0.86), (-a, -h * 0.35)]
            l.perfil(sec, 0, TRO, 0)
            l.caixa(TRO - 0.30, TRO, -h - 0.04, h + 0.04, -a - 0.04, a + 0.04, 0.04, 1)
            if k == NTRO - 1:                                                                          # cabeça com roldanas
                for z in (-a - 0.02, a + 0.02):
                    l.caixa(TRO - 0.55, TRO + 0.42, -h - 0.30, h * 0.8, z - 0.03, z + 0.03, 0.02, 1)
                l.tubo((TRO + 0.10, -0.06, -a), (TRO + 0.10, -0.06, a), 0.27, 20, 2, True)
                l.tubo((TRO - 0.35, h + 0.10, -a), (TRO - 0.35, h + 0.10, a), 0.20, 16, 2, True)
            o = B._obj('grua-lanca-%d' % k, l.fazer('lanca', 3, True), (0, 0, 0), ['grua_lanca', 'grua_escuro', 'grua_metal'], 'grua')
            o.visible_shadow = False
            s.trocos.append(o)
        tubo = lambda nome, r, mat, n=8: B._obj(nome, B._partilhada(('tubo', r, n), lambda: B.Malha().tubo((0, 0, 0), (0, 1, 0), r, n, 0, True).fazer('tubo')), (0, 0, 0), [mat], 'grua')
        s.cilindro, s.haste = tubo('grua-cilindro', 0.17, 'grua_escuro', 14), tubo('grua-haste', 0.10, 'grua_metal', 14)
        q = B.Malha()
        for x in (-0.11, 0.11):
            q.tubo((x, 0, 0), (x, 1, 0), 0.021, 6)
        s.cabo = B._obj('grua-cabo', q.fazer('cabo'), (0, 0, 0), ['cabo'], 'grua')
        q = B.Malha()                                                                                  # moitão e gancho; origem no olhal do gancho
        q.caixa(-0.27, 0.27, 0.42, 1.02, -0.17, -0.10, 0.05, 1).caixa(-0.27, 0.27, 0.42, 1.02, 0.10, 0.17, 0.05, 1)
        q.tubo((0, 0.76, -0.13), (0, 0.76, 0.13), 0.22, 20, 0, True)
        q.caixa(-0.10, 0.10, 0.30, 0.50, -0.09, 0.09, 0.03, 0)
        pt = [(0, 0.34), (0, 0.17)] + [(0.13 * math.cos(b) + 0.02, 0.05 + 0.13 * math.sin(b)) for b in np.linspace(1.9, 5.9, 9)]
        for a, b in zip(pt, pt[1:]):
            q.tubo((a[0], a[1], 0), (b[0], b[1], 0), 0.045, 8, 0, True)
        s.gancho = B._obj('grua-gancho', q.fazer('gancho', 2), (0, 0, 0), ['grua_escuro', 'grua_sinal'], 'grua')
        q = B.Malha().caixa(-0.5, 0.5, -0.09, 0.09, -0.07, 0.07)
        s.viga = B._obj('grua-balancim', q.fazer('balancim'), (0, 0, 0), ['grua_sinal'], 'grua')
        s.pernas = [tubo('grua-perna-%d' % k, 0.019, 'cabo', 6) for k in range(2)]
        s.pendurais = [tubo('grua-pendural-%d' % k, 0.017, 'cabo', 6) for k in range(4)]
        for o in [s.cilindro, s.haste, s.cabo, s.gancho, s.viga] + s.pernas + s.pendurais:
            o.visible_shadow = False

    # ---- calendário do gancho

    def percurso(s):
        """Posição do gancho e altura da ponta ao longo de toda a obra."""
        s.t0, t = {}, 0.0
        for c in MONTAGEM:
            s.t0[c] = t
            t += CAPITULOS[c]['dur']
        s.fila = sorted(s.cena.icadas, key=lambda i: s.t0[i.cap] + i.ta)
        ts = np.arange(-1, t + 1, 1 / 96)
        G, qual = np.empty((len(ts), 3)), np.full(len(ts), -1)
        rep = np.array(REPOUSO)
        # trechos entre peças e no repouso: (início, fim, de, para, altura do gancho a que se anda para o lado)
        agora, onde, alto = -1.0, rep, 0.0
        trechos = []
        for c in MONTAGEM:
            ics = [i for i in s.fila if i.cap == c]
            for i in ics:
                a, b = s.t0[c] + i.ta, s.t0[c] + i.ts
                trechos.append((agora, a, onde, i.gancho(i.ta), alto))
                m = (ts >= a) & (ts <= b)
                G[m] = [i.gancho(q - s.t0[c]) for q in ts[m]]
                qual[ts >= a] = s.fila.index(i)
                agora, onde, alto = b, i.gancho(i.ts), i.livre + 0.3 + i.sobe + i.cai
            if ics:
                alvo = np.array(CAPITULOS[c].get('repouso', REPOUSO))
                fim = min(s.t0[c] + CAPITULOS[c]['dur'] - 0.12, agora + 1.15)
                trechos.append((agora, fim, onde, alvo, alto))
                agora, onde, alto = fim, alvo, 0.0
                prox = s.t0[c] + CAPITULOS[c]['dur']
                trechos.append((agora, prox, onde, onde, 0.0))
                agora = prox
        trechos.append((agora, 1e9, onde, onde, 0.0))
        piv = np.array([GRUA[0], GRUA[1]])
        for a, b, p, q, alto in trechos:
            m = (ts > a) & (ts < b)
            if not m.any():
                continue
            v, D = ts[m] - a, b - a
            r0, r1 = p[[0, 2]] - piv, q[[0, 2]] - piv
            longe = float(np.hypot(*(r1 - r0)))
            alto = max(p[1], q[1], alto if longe > 0.5 else 0.0)
            # sobe na vertical da peça, anda para o lado, e só desce quando já está quase por cima da seguinte
            sobe, desce = (min(max((alto - k) / 14, 0.25), 0.42 * D) for k in (p[1], q[1]))
            anda = min(max(longe / 24, 0.55), D - 0.75 * sobe - 0.55 * desce)
            f = np.array([suave(k) for k in (v - 0.75 * sobe) / anda])
            az0, az1 = math.atan2(r0[1], r0[0]), math.atan2(r1[1], r1[0])
            az, r = az0 + (az1 - az0) * f, np.hypot(*r0) + (np.hypot(*r1) - np.hypot(*r0)) * f
            G[m, 0], G[m, 2] = piv[0] + r * np.cos(az), piv[1] + r * np.sin(az)
            G[m, 1] = p[1] + (alto - p[1]) * np.array([suave(k / sobe) for k in v]) - (alto - q[1]) * np.array([suave((k - D + desce) / desce) for k in v])
        # altura da ponta: por cima do gancho e com a lança a passar por cima do que já está de pé
        H = np.maximum(G[:, 1] + 1.05 + FOLGA, 18.5)
        for n, (x, y, z) in enumerate(G):
            tq = ts[n]
            c = max((k for k in MONTAGEM if s.t0[k] <= tq + 1e-6), key=lambda k: s.t0[k], default='terreno')
            if c == 'terreno':
                continue
            ax, az_, topo = (5.5, 1.6, 12.8) if c == 'nucleo' else (9.95, 9.0, 14.0)
            f = np.linspace(0.05, 1, 39)
            px, pz = piv[0] + (x - piv[0]) * f, piv[1] + (z - piv[1]) * f
            d = (np.abs(px) < ax) & (np.abs(pz) < az_)
            if d.any():
                H[n] = max(H[n], float((PIVO + (topo + 0.95 - PIVO) / f[d]).max()))
        k = 40
        M = np.max(np.stack([np.roll(H, j) for j in range(-k, k + 1, 4)]), 0)
        g = np.exp(-0.5 * (np.arange(-k, k + 1) / 16.0) ** 2)
        H = np.convolve(np.pad(M, k, 'edge'), g / g.sum(), 'valid')
        s.linha = ts, G, H, qual

    def pose(s, cap, t):
        """Tudo o que a grua precisa no instante t do capítulo."""
        if s.linha is None:
            s.percurso()
        ts, G, H, qual = s.linha
        q = s.t0[cap] + t
        g = np.array([np.interp(q, ts, G[:, j]) for j in range(3)])
        h = float(np.interp(q, ts, H))
        n = int(qual[min(np.searchsorted(ts, q + 1e-9, 'right') - 1, len(ts) - 1)])
        i = s.fila[n] if n >= 0 else None
        dentro = i is not None and i.cap == cap and i.ta <= t <= i.ts
        if dentro:
            g = i.gancho(t)
        dx, dz = g[0] - GRUA[0], g[2] - GRUA[1]
        az, r = math.atan2(dz, dx), math.hypot(dx, dz)
        ang, comp = math.atan2(h - PIVO, r + RECUO), math.hypot(h - PIVO, r + RECUO)
        anda, ergue = 0.0, 1.0
        if cap == 'terreno':
            anda, ergue = 34 * _cai(min(max((t - 1.5) / 1.5, 0), 1)), suave((t - 2.35) / 1.7)
        base = math.pi                                                       # recolhida: deitada por cima da cabina do camião
        if ergue < 1:
            d = (az - base + math.pi) % (2 * math.pi) - math.pi
            az, ang, comp = base + d * suave((ergue - 0.25) / 0.75), math.radians(1.5) + (ang - math.radians(1.5)) * suave(ergue / 0.8), TRO + 0.2 + (comp - TRO - 0.2) * suave((ergue - 0.15) / 0.85)
            r = comp * math.cos(ang) - RECUO
            y = PIVO + comp * math.sin(ang)
            livre = max(y - 1.05 - g[1], 0.0) * suave((ergue - 0.55) / 0.45)
            g, h = np.array([GRUA[0] + anda + r * math.cos(az), y - 1.05 - 0.55 - livre, GRUA[1] + r * math.sin(az)]), y
            if ergue > 0.999:
                g[1] = REPOUSO[1]
        # linga: pontos de fixação, balancim e pernas
        L = None
        if i is not None:
            if dentro:
                A, fi = i.fixacoes(t)
            else:
                A, fi = i.fixacoes(i.ts)
                A = A + g - i.gancho(i.ts)
            c = A.mean(0) + (0, i.cai, 0)
            v = _rz(fi, np.array([1.0, 0, 0])) if i.eixo == 'x' else np.array([0, 0, 1.0])
            E = [c - v * i.larg / 2, c + v * i.larg / 2]
            L = dict(eixo=i.eixo, fi=fi, c=c, E=E, A=A, larg=i.larg)
        return dict(anda=anda, az=az, ang=ang, comp=comp, h=h, g=g, L=L)

    def eventos(s):
        fs = [(s.camiao, lambda p: dict(d=(p['anda'], 0, 0))), (s.torre, lambda p: dict(d=(p['anda'], 0, 0), rot=(0, 0, -p['az']))),
              (s.cilindro, lambda p: s._cil(p, 0.0, 0.62)), (s.haste, lambda p: s._cil(p, 0.0, 1.0)), (s.cabo, s._cabo), (s.gancho, lambda p: dict(d=tuple(p['g']))), (s.viga, s._viga)]
        fs += [(o, lambda p, j=j: s._troco(j, p)) for j, o in enumerate(s.trocos)]
        fs += [(o, lambda p, j=j: s._linga(p, p['L'] and p['L']['E'][j], p['g'])) for j, o in enumerate(s.pernas)]
        fs += [(o, lambda p, j=j: s._pendural(p, j)) for j, o in enumerate(s.pendurais)]
        for o, f in fs:
            s.cena.b0[o] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy())
            s.cena.filhos[o] = []
            s.cena.continuo.append((o, f))

    @staticmethod
    def _entre(a, b):
        """Tubo de comprimento 1 esticado de a até b."""
        v = Vector(B.P(*(np.asarray(b) - np.asarray(a))))
        return dict(d=tuple(float(q) for q in a), rot=tuple(v.to_track_quat('Z', 'Y').to_euler()), esc=(1, 1, v.length))

    def _troco(s, j, p):
        s0 = j * (p['comp'] - 0.10 - TRO) / (NTRO - 1)
        x, y = -RECUO + s0 * math.cos(p['ang']), PIVO + s0 * math.sin(p['ang'])
        return dict(d=(GRUA[0] + p['anda'] + x * math.cos(p['az']), y, GRUA[1] + x * math.sin(p['az'])), rot=(0, -p['ang'], -p['az']))

    def _cil(s, p, u0, u1):
        a, b = np.array([0.95, PIVO - 1.15]), np.array([-RECUO + 5.2 * math.cos(p['ang']) + 0.55 * math.sin(p['ang']), PIVO + 5.2 * math.sin(p['ang']) - 0.55 * math.cos(p['ang'])])
        q = lambda v: (GRUA[0] + p['anda'] + v[0] * math.cos(p['az']), v[1], GRUA[1] + v[0] * math.sin(p['az']))
        return s._entre(q(a + (b - a) * u0), q(a + (b - a) * u1))

    def _cabo(s, p):
        g = p['g']
        L = max(p['h'] - 0.06 - (g[1] + 0.95), 0.05)
        return dict(d=(g[0], g[1] + 0.95, g[2]), rot=(0, 0, 0), esc=(1, 1, L))

    def _viga(s, p):
        L = p['L']
        if L is None:
            return dict(ver=False)
        return dict(d=tuple(L['c']), rot=(0, -L['fi'], 0) if L['eixo'] == 'x' else (0, 0, math.pi / 2), esc=(L['larg'] + 0.24, 1, 1))

    def _linga(s, p, a, b):
        return dict(ver=False) if p['L'] is None else s._entre(a, b)

    def _pendural(s, p, j):
        L = p['L']
        if L is None or j >= len(L['A']):
            return dict(ver=False)
        a = L['A'][j]
        e = min(L['E'], key=lambda q: float(np.sum((q - a) ** 2)))
        return s._entre(a, e)


# ---------------------------------------------------------------- montagem

QUEDA = 0.36                     # altura de que assentam as peças que não vão na grua (m)
ASSENTA = 0.24                   # e o tempo que demoram (s)
CHAO = -0.34                     # cota de apoio das peças no estaleiro
INCLINA = 16.5                   # graus a que as lajes compridas descem entre as consolas
SAI = 6.35                       # instante, em lajes, em que as escoras começam a sair


class Obra(Cena):
    """Constrói todas as peças da obra e o seu calendário."""

    def __init__(s):
        super().__init__()
        s.continuo, s.icadas = [], []
        g = B.geometria()
        s.N, s.D = g['niveis'], g['dados']
        s.ed = B.carregar_edificio(interior=False)
        for i, o in list(s.ed['estrutura'].items()) + list(s.ed['nucleo'].items()) + list(s.ed['cobertura'].items()) + list(s.ed['fachada'].items()):
            if i.startswith(('laje-', 'central-', 'nucleo-p', 'fachada-', 'acabamento-')):
                B.mostrar(o, False)
        for o in list(s.ed['fundacao'].values()) + list(s.ed['luz'].values()):
            B.mostrar(o, False)
        for o in bpy.data.objects:                # sem cortinas enquanto é obra
            if o.name.startswith('cortina'):
                bpy.data.objects.remove(o)
        s.sitio()
        s.grua = Grua(s)
        for f in (s.terreno, s.nucleo, s.paredes, s.lajes, s.fachada, s.varandas, s.cobertura):
            f()
        s.grua.eventos()
        bpy.context.view_layer.update()

    def estado(s, cap, t):
        r = super().estado(cap, t)
        p = s.grua.pose(cap, t)
        for o, f in s.continuo:
            r[o] = {'ver': True, **f(p)}
        return r

    # ---- ajudas

    def assenta(s, cap, t0, objs, queda=QUEDA, dur=ASSENTA):
        """Peça da cadência rápida: aparece logo acima do sítio e assenta, sem grua nem cabos."""
        s.junta(cap, t0, dur, objs, lambda u: dict(d=(0, queda * (1 - u) ** 2, 0)))

    def ica(s, cap, chaves, larga, objs, base, prende, eixo, larg, chega=None, **k):
        """Peça que a grua leva do estaleiro ao sítio. Aparece no estaleiro no instante 'chega'. Devolve o instante em que fica pousada."""
        objs = objs if isinstance(objs, (list, tuple)) else [objs]
        i = Icada(0, chaves, larga, base, prende, eixo, larg, **k)
        i.cap, i.nome = cap, objs[0].name
        s.icadas.append(i)
        t0 = max(0.04, i.ta - 0.9) if chega is None else chega
        for o in objs:
            org = np.array([o.location.x, o.location.z, -o.location.y])

            def f(u, org=org):
                t = t0 + u * (i.tf - t0)
                d, a = i.desloca(org, t)
                pousa = QUEDA * max(1 - (t - t0) / ASSENTA, 0) ** 2
                return dict(d=(float(d[0]), float(d[1]) + pousa, float(d[2])), rot=(0, -a, 0))
            s.junta(cap, t0, i.tf - t0, o, f)
        return i.ts

    def cresce(s, cap, t0, dur, o, de=0.001, ate=1.0, some=False, nasce=True):
        """Escora telescópica: estica (ou encolhe) segundo o seu comprimento."""
        s.junta(cap, t0, dur, o, lambda u: dict(esc=(1, 1, de + (ate - de) * suave(u)), ver=not (some and u >= 1)), nasce=nasce)

    def escora(s, nome, topo, pe, sapata=True, r=0.045):
        """Escora provisória inclinada, no plano da fachada. A origem fica no topo e o comprimento segue o eixo vertical do objeto."""
        a, b = np.array(topo, float), np.array(pe, float)
        L = float(np.linalg.norm(b - a))
        m = B.Malha()
        m.tubo((0, 0, 0), (0, -L * 0.55, 0), r * 0.8, 12)
        m.tubo((0, -L * 0.45, 0), (0, -L, 0), r * 1.15, 12)
        m.tubo((0, -L * 0.47, 0), (0, -L * 0.45, 0), r * 1.6, 12, 0, True)
        m.caixa(-0.08, 0.08, -0.16, 0.12, -0.07, 0.07)
        if sapata:
            m.caixa(-0.17, 0.17, -L - 0.02, -L + 0.05, -0.17, 0.17)
        o = B._obj(nome, m.fazer('escora'), B.P(*a), ['escora'], 'obra')
        v = Vector(B.P(*(a - b)))
        o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
        return o

    # ---- terreno de obra

    def sitio(s):
        t = B.terreno(relva=False, arvores=True, faixa=False)
        zona = lambda x, y: -17 < x < 29 and -9.6 < y < 46          # em eixos Blender: atrás do edifício e dos lados
        for k in [k for k in t if k.startswith(('arvore', 'arbusto'))]:
            me = t[k].data
            fica = [p for p in me.polygons if not zona(*p.center[:2])]
            v, f = [], []
            for p in fica:
                f.append(tuple(range(len(v), len(v) + 4)))
                v += [tuple(me.vertices[i].co) for i in p.vertices]
            n = bpy.data.meshes.new(k)
            n.from_pydata(v, [], f)
            n.update()
            t[k].data = n
            if not f:
                B.mostrar(t[k], False)
        # terra à volta: malha com pequenas ondas, bordo irregular a entrar na relva
        X0, X1, Z0, Z1, ax, az = -16.5, 28.5, -44.5, 9.51, 10.45, 9.45
        xs = np.unique(np.concatenate([np.linspace(X0, -ax, 24), np.linspace(-ax, ax, 80), np.linspace(ax, X1, 68)]))
        zs = np.unique(np.concatenate([np.linspace(Z0, -az, 126), np.linspace(-az, az, 72), [Z1]]))
        XX, ZZ = np.meshgrid(xs, zs)
        onda = s.rugoso(XX, ZZ)
        bordo = np.minimum(np.minimum(XX - X0, X1 - XX), ZZ - Z0) + 1.3 * np.sin(0.9 * XX + 0.7) * np.cos(1.1 * ZZ) + 0.7 * np.sin(2.3 * ZZ + XX)
        Y = B.TERRENO + 0.012 + 0.6 * onda - 0.12 * np.clip(1 - bordo / 1.6, 0, 1)
        Y = np.where(ZZ > 9.4, B.TERRENO - 0.012, np.where((np.abs(XX) < ax + 0.01) & (np.abs(ZZ) < az + 0.01), B.TERRENO + 0.012, Y))
        buraco = lambda x, z: abs(x) < ax - 1e-3 and abs(z) < az - 1e-3
        s._grelha('terra-obra', xs, zs, Y, buraco)
        # poço da obra: a mesma terra, com altura calculada em cada instante
        s.px, s.pz = np.linspace(-ax, ax, 200), np.linspace(-az, az, 180)
        s.PX, s.PZ = np.meshgrid(s.px, s.pz)
        s.pr = s.rugoso(s.PX, s.PZ)
        s.poco = s._grelha('terra-poco', s.px, s.pz, np.full(s.PX.shape, B.TERRENO), None)

    @staticmethod
    def rugoso(x, z):
        r, y = np.random.default_rng(4), 0.0
        for f in np.geomspace(0.5, 12, 16):
            a, b = r.uniform(0, 2 * np.pi, 2)
            y = y + 0.009 * f ** -0.35 * np.sin(f * (x * math.cos(a) + z * math.sin(a)) + b)
        return y

    def _grelha(s, nome, xs, zs, Y, fora):
        nx, nz = len(xs), len(zs)
        v = [B.P(xs[i], Y[j, i], zs[j]) for j in range(nz) for i in range(nx)]
        f = [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(nz - 1) for i in range(nx - 1)
             if fora is None or not fora((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2)]
        m = bpy.data.meshes.new(nome)
        m.from_pydata(v, [], f)
        m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
        m.materials.append(None)
        m.update()
        return B._obj(nome, m, (0, 0, 0), ['terra'], 'obra')

    # as faixas de fundação, em planta: (x0, x1, z0, z1). Forma indicativa: o projeto de estabilidade é que a define
    FAIXAS = [(-10.2, -9.2, -9.3, 9.3), (9.2, 10.2, -9.3, 9.3), (-2.0, -1.0, -9.3, 9.3), (-5.8, -2.4, -1.9, 1.9), (-0.6, 5.8, -1.9, 1.9), (-2.4, -0.6, -1.0, 1.0)]

    def altura(s, x, z, r, corte, enche, brita):
        """Cota do terreno dentro do poço. corte: posição da frente de escavação; enche e brita: 0 a 1."""
        sup = B.TERRENO + 0.012 + 0.6 * r
        borda = np.minimum(10.45 - np.abs(x), 9.45 - np.abs(z))
        fundo = np.interp(borda, [0, 0.03, 0.30], [B.TERRENO - 0.02, -0.42, -0.80]) + 1.6 * r
        for a, b, c, d in s.FAIXAS:
            q = np.minimum(np.minimum(x - a, b - x), np.minimum(z - c, d - z))
            fundo = np.where(q > -0.06, np.minimum(fundo, np.interp(q, [-0.06, 0.05], [-0.80, -1.30]) + 1.6 * r), fundo)
        frente = corte - x + 0.25 * np.sin(2.1 * z) + 0.35 * np.sin(0.8 * z + 1)
        k = np.clip(frente / 1.6, 0, 1)
        y = sup + (fundo - sup) * k * k * (3 - 2 * k)
        if enche > 0:
            nivel = -0.85 + 0.46 * enche + (1.3 - 0.7 * enche) * r      # encosta quase à face de baixo da laje do piso 0
            y = np.maximum(y, np.where(borda > 0.02, nivel, y))
        if brita > 0:
            k = np.clip((brita * 24 - 12 - x + 0.3 * np.sin(2.3 * z)) / 0.8, 0, 1) * (borda > 0.02)
            y = y * (1 - k) + (B.TERRENO - B.BRITA - 0.012) * k
        return np.where(borda < 1e-3, B.TERRENO + 0.012, y)       # o bordo coincide com o da terra à volta

    def _poe_poco(s, corte, enche, brita):
        def f(o):
            y = s.altura(s.PX, s.PZ, s.pr, corte, enche, brita)
            v = np.empty(len(o.data.vertices) * 3, 'f')
            o.data.vertices.foreach_get('co', v)
            v[2::3] = y.ravel()
            o.data.vertices.foreach_set('co', v)
            o.data.update()
        return f

    def terreno(s):
        dig = lambda u: -11.6 + 24.5 * u
        s.junta('capa', 0, 0, s.poco, lambda u: dict(poe=_Chave(s._poe_poco, -20, 0, 0)))
        s.junta('terreno', 1.0, 1.35, s.poco, lambda u: dict(poe=_Chave(s._poe_poco, dig(u), 0, 0)), nasce=False)
        # marcação a cal, em troços curtos que desaparecem quando a escavação lá chega
        m, tr = B.Malha(), []
        for a, b, c, d in [(-10.2, -9.2, -9.3, 9.3), (9.2, 10.2, -9.3, 9.3), (-2.0, -1.0, 1.9, 9.3), (-2.0, -1.0, -9.3, -1.9), (-5.8, 5.8, -1.9, 1.9)]:
            for p, q in (((a, c), (a, d)), ((b, c), (b, d)), ((a, c), (b, c)), ((a, d), (b, d))):
                n = max(1, int(round(math.hypot(q[0] - p[0], q[1] - p[1]) / 0.4)))
                for k in range(n):
                    e = [(p[j] + (q[j] - p[j]) * (k + i) / n) for i in (0, 1) for j in (0, 1)]
                    m.caixa(min(e[0], e[2]) - 0.045, max(e[0], e[2]) + 0.045, -0.02, 0.022, min(e[1], e[3]) - 0.045, max(e[1], e[3]) + 0.045)
                    tr.append(((e[0] + e[2]) / 2, (e[1] + e[3]) / 2))
        cal = B._obj('cal', m.fazer('cal'), B.P(0, B.TERRENO, 0), ['cal'], 'obra')
        tr = np.array(tr)
        v0 = np.array([v.co[:] for v in cal.data.vertices])

        def apaga(corte):
            def f(o):
                y = s.altura(tr[:, 0], tr[:, 1], s.rugoso(tr[:, 0], tr[:, 1]), corte, 0, 0) - B.TERRENO
                v = v0.copy()
                v[:, 2] += np.repeat(np.where(y < -0.10, -9.0, y), 8)
                o.data.vertices.foreach_set('co', v.ravel().astype('f'))
                o.data.update()
            return f
        s.junta('capa', 0, 0, cal, lambda u: dict(poe=_Chave(apaga, -20)))
        s.junta('terreno', 1.0, 1.35, cal, lambda u: dict(poe=_Chave(apaga, dig(u)), ver=u < 1), nasce=False)
        # o betão sobe dentro da escavação
        m = B.Malha()
        xs = sorted({q for f in s.FAIXAS for q in f[:2]})
        zs = sorted({q for f in s.FAIXAS for q in f[2:]})
        for a, b in zip(xs, xs[1:]):
            ini = None
            for c, d in zip(zs, zs[1:]):
                dentro = any(f[0] <= a and b <= f[1] and f[2] <= c and d <= f[3] for f in s.FAIXAS)
                if dentro and ini is None:
                    ini = c
                if ini is not None and (not dentro or d == zs[-1]):
                    m.caixa(a, b, -0.55, 0, ini, d if dentro else c)
                    ini = None
        o = B._obj('sapatas', m.fazer('sapatas'), B.P(0, -0.75, 0), ['betonagem'], 'obra', seco=0.0)
        s.junta('terreno', 2.2, 1.2, o, lambda u: dict(d=(0, -0.53 * (1 - suave(u)), 0), seco=0.0, ver=u > 0))
        s.junta('terreno', 3.3, 0.9, o, lambda u: dict(seco=u), nasce=False)

    # ---- núcleo

    def nucleo(s):
        """Piso a piso, de baixo para cima e de trás para a frente. A grua traz a parede da frente da escada nos pisos 0 e 3."""
        cap, nu = 'nucleo', s.D['nucleo']
        base, topo = [-0.75, 2.91, 6.15, 9.39], [2.91, 6.15, 9.39, 12.63]
        pe, pt = nu['elevador']['porta'], nu['escada']['porta']
        # (x, z, vão, lado da consola), do tardoz para a frente; elevador e escada ao mesmo tempo
        pares = [[((-5.1, -3.1), (-1.4, -1.2), None, 0), ((0.1, 5.1), (-1.4, -1.2), None, 0)],
                 [((-5.3, -5.1), (-1.4, 1.4), None, -1), ((-0.1, 0.1), (-1.4, 1.4), (pt[0], pt[1], 2.125), -1)],
                 [((-3.1, -2.9), (-1.4, 1.4), (pe[0], pe[1], 2.1), 1), ((5.1, 5.3), (-1.4, 1.4), None, 1)],
                 [((-5.1, -3.1), (1.2, 1.4), None, 0), ((0.1, 5.1), (1.2, 1.4), None, 0)]]
        inicio, passo = [0.10, 1.95, 2.60, 3.25], 0.078
        for n in range(4):
            y0, y1 = base[n] + (0.006 if n else 0), topo[n] - 0.006
            for k, par in enumerate(pares):
                for j, (x, z, vao, lado) in enumerate(par):
                    l = (x[1] - x[0], y1 - y0, z[1] - z[0])
                    f = [(vao[0] - z[0], vao[1] - z[0], n * 3.24 - y0, n * 3.24 + vao[2] - y0)] if vao else []
                    cy = (y0 + y1) / 2
                    o = B._obj('nuc-%d-%d-%d' % (n, k, j), B._parede(*l, f), B.P(sum(x) / 2, cy, sum(z) / 2), ['betao'], 'obra')
                    if lado:
                        xx = sorted((lado * 0.1, lado * 0.25))
                        for q in ([-0.33] if n == 0 else []) + [topo[n]]:
                            m = 1.18 if x[0] in (-3.1, -0.1) else 1.39
                            B.caixa('consola', xx, (q - 0.15 - cy, q - 0.006 - cy), (-m, m), 'betao', 'obra', 0.006, o)
                    if k == 3 and j == 1 and n in (0, 3):
                        t = 0.55 if n == 0 else 3.22
                        X, Z, xe, ze = sum(x) / 2, sum(z) / 2, 17.6, -11.5
                        cima = y1 + 0.35                                     # por cima das paredes vizinhas; depois desce a prumo
                        s.ica(cap, [(t, xe, CHAO, ze), (t + 0.34, xe - 0.6, cima, ze + 0.8), (t + 0.82, X, cima, Z), (t + 0.96, X, cima - 0.1, Z), (t + 1.38, X, y0, Z)], t + 1.38,
                              o, (X, y0, Z), [(X - 1.7, y1, Z), (X + 1.7, y1, Z)], 'x', 3.4, chega=0.05 if n == 0 else 2.3, livre=6.3 if n == 0 else 12.8)
                    else:
                        s.assenta(cap, inicio[n] + passo * (2 * k + j), o)

    # ---- paredes

    def paredes(s):
        """Primeiro a parede central, depois a empena esquerda e a direita, sempre da frente para trás: a grua está atrás e nunca
        passa por cima do que já montou. Leva o primeiro painel da parede central e o primeiro da empena direita."""
        cap = 'paredes'
        painel = {}
        for k, (a, b) in enumerate(((1.4, 3.8), (3.8, 6.2), (6.2, 8.8))):
            for j, g in enumerate((-1, 1)):
                z = sorted((g * a, g * b))
                y0, y1 = -0.75, 12.88
                cy, cz = (y0 + y1) / 2, sum(z) / 2
                j0, j1 = (0.0 if abs(q) > 8.7 or abs(q) < 1.5 else 0.01 for q in z)
                o = B.caixa('central-%d-%d' % (k, j), (-1.6, -1.4), (y0, y1), (z[0] + j0, z[1] - j1), 'betao', 'obra', 0.006)
                for q in (-0.33, 2.91, 6.15, 9.39, 12.63):
                    for l in (-1, 1):
                        B.caixa('consola', sorted((l * 0.1, l * 0.25)), (q - 0.15 - cy, q - cy), (-(b - a) / 2 + 0.01, (b - a) / 2 - (0 if b > 8.7 else 0.01)) if g > 0
                                else (-(b - a) / 2 + (0 if b > 8.7 else 0.01), (b - a) / 2 - 0.01), 'betao', 'obra', 0.006, o)
                painel[k, j] = o, cz, b - a

        def roda(t, o, x, y0, y1, z, larg, xe, ze, meio):
            """Painel de altura total: vem deitado, a grua ergue-o pelo topo e leva-o ao alto até ao sítio."""
            e, c = CHAO + 0.30, y0 + 1.0
            ch = [(t, xe, e, ze, -90), (t + 0.08, xe, e, ze, -87), (t + 0.64, xe, e, ze, 0), (t + 0.74, xe, c, ze, 0)]
            ch += [(t + 0.74 + q, *p, 0) for q, p in meio] + [(t + 1.66, x, c, z, 0), (t + 1.96, x, y0, z, 0)]
            return s.ica(cap, ch, t + 1.96, o, (x, y0, z), [(x, y1, z - larg * 0.32), (x, y1, z + larg * 0.32)], 'z', larg * 0.64, chega=0.05 if o.name.startswith('central') else 0.12, sobe=1.2)
        o, cz, lz = painel[2, 1]
        roda(0.80, o, -1.5, -0.75, 12.88, cz, lz, 7.6, -11.0, [(0.27, (8.6, 0.4, -3.5)), (0.56, (5.6, 0.4, 4.9)), (0.78, (0.6, 0.35, 7.4))])
        fila = [painel[k, j][0] for k, j in ((1, 1), (0, 1), (0, 0), (1, 0), (2, 0))]
        for i, o in enumerate(fila):
            s.assenta(cap, 2.93 + 0.13 * i, o)
        # escoras da parede central: nos dois topos, fora do caminho das lajes, e travamento ao núcleo na outra ponta de cada troço
        for g, t in ((1, 3.08), (-1, 3.62)):
            for i, (h, pe) in enumerate(((8.6, 5.0), (4.4, 2.7))):
                for l in (-1, 1):
                    z = g * 8.93
                    m = B.caixa('macico-%d-%d-%d' % (g, i, l), (-1.5 + l * pe - 0.40, -1.5 + l * pe + 0.40), (-0.86, -0.42), (z - 0.24, z + 0.24), 'betao_laje', 'obra', 0.02)
                    s.junta(cap, t - 0.08, 0.0, m, lambda u: dict())
                    s.junta('lajes', SAI + 0.62, 0.0, m, lambda u: dict(ver=False), nasce=False)
                    e = s.escora('escora-central-%d-%d-%d' % (g, i, l), (-1.5 + l * 0.14, h, z), (-1.5 + l * pe, -0.40, z))
                    s.cresce(cap, t, 0.34, e)
                    s.cresce('lajes', SAI + 0.05 * i, 0.5, e, 1.0, 0.02, some=True, nasce=False)
            for i, h in enumerate((2.35, 8.85)):
                for l, x in ((-1, -3.05), (1, 0.02)):
                    e = s.escora('travamento-%d-%d-%d' % (g, i, l), (-1.5 + l * 0.12, h, g * 1.53), (x, h, g * 1.53), False, 0.04)
                    s.cresce(cap, t + 0.42, 0.25, e)
                    s.cresce('lajes', SAI + 0.05 * i, 0.4, e, 1.0, 0.02, some=True, nasce=False)
        # empenas
        t_dir = 4.50
        quando = {}
        for k in range(7):
            quando['esq', k] = 3.85 + 0.15 * (6 - k)
            quando['dir', k] = t_dir + 2.12 + 0.11 * (5 - k)
        for k in range(7):
            for lado in ('esq', 'dir'):
                g = -1 if lado == 'esq' else 1
                o = s.ed['estrutura']['empena-%s-p%d' % (lado, k + 1)]
                z0, z1 = B._limites_z('p%d' % (k + 1))
                cz = (z0 + z1) / 2
                if (lado, k) == ('dir', 6):
                    t = roda(t_dir, o, 9.7, -0.75, 13.98, cz, z1 - z0, 7.4, -14.2, [(0.30, (11.4, 0.4, -7.0)), (0.64, (11.3, 0.35, 2.5))]) - 0.05
                else:
                    t = quando[lado, k]
                    s.assenta(cap, t, o)
                    t += 0.20
                e = s.escora('escora-%s-%d' % (lado, k), (g * 9.86, 7.75, cz), (g * 14.5, -0.36, cz))
                s.cresce(cap, t, 0.30, e)
                s.cresce('lajes', SAI + (6 - k) * 0.05, 0.5, e, 1.0, 0.02, some=True, nasce=False)

    # ---- lajes

    @staticmethod
    def alveolar(lx, lz):
        """Laje alveolar de 25 cm com os alvéolos segundo x, abertos nos topos."""
        def faz():
            m = B.Malha()
            h, a = 0.125, lz / 2 - 0.004
            m.perfil([(-a, -h), (a, -h), (a, -h + 0.03), (a - 0.025, h - 0.03), (a - 0.025, h), (-a + 0.025, h), (-a + 0.025, h - 0.03), (-a, -h + 0.03)], -lx / 2, lx / 2)
            for k in range(5):
                z = (k - 2) * lz / 5.35
                for x in (-lx / 2 - 0.002, lx / 2 + 0.002):
                    m.tubo((x - 0.001, 0, z), (x + 0.001, 0, z), 0.088, 16, 1, True)
            return m.fazer('alveolar', 2, True)
        return B._partilhada(('alveolar', round(lx, 2), round(lz, 2)), faz)

    def lajes(s):
        """Um piso de cada vez, de baixo para cima; em cada piso do núcleo para as fachadas. A grua traz a última laje do piso 2 e
        a da cobertura: desce inclinada, para caber entre as consolas, e só endireita à altura do apoio."""
        cap = 'lajes'
        niveis = [-0.33, 2.91, 6.15, 9.39, 12.63]
        lados = ((-9.6, -1.6), (-1.4, 9.6))
        s.junta(cap, 0.0, 0.7, s.poco, lambda u: dict(poe=_Chave(s._poe_poco, 20, suave(u), 0)), nasce=False)
        inicio, dura = [0.15, 1.04, 1.93, 3.10, 3.99], [0.84, 0.84, 0.84, 0.84, 0.90]
        grua = {2: 1.16, 4: 4.62}                                   # nível: instante em que a laje sai do estaleiro
        for n, y in enumerate(niveis):
            ultimo, fila = n == 4, []
            centro = [(-9.6, -0.1), (-0.1, 9.6)] if ultimo else [(-9.6, -5.3), (5.3, 9.6)]
            for j, (a, b) in enumerate(centro):
                fila.append([B.caixa('laje-centro-%d-%d' % (n, j), (a + 0.01, b - 0.01), (y, y + 0.25), (-1.39, 1.39), 'betao_laje', 'obra', 0.006)])
            if not ultimo:
                fila.append([B.caixa('laje-patamar-%d' % n, (-2.89, -0.11), (y, y + 0.25), (-1.18, 1.18), 'betao_laje', 'obra', 0.006)])
                for g in (-1, 1):
                    p = B._parede(2.78, 2.90, 0.21, [(q['x'][0] + 2.89, q['x'][1] + 2.89, 0.33, 0.33 + 2.125) for q in s.D['nucleo']['portas'] if q['z'] * g > 0])
                    fila.append([B._obj('patamar-%d-%d' % (n, g), p, B.P(-1.5, y + 0.33 + 1.455 - 0.17, g * 1.295), ['betao'], 'obra')])
            for k in range(6):                                               # cinco filas de 1,20 m e, no fim, a laje da varanda
                for j, (a, b) in enumerate(lados):
                    par = []
                    for g in (-1, 1):
                        lx, zc = b - a - 0.02, g * (2.0 + 1.2 * k if k < 5 else 8.2)
                        o = B._obj('laje-%d-%d-%d-%d' % (n, g, j, k), s.alveolar(lx, 1.2), B.P((a + b) / 2, y + 0.125, zc), ['betao_laje', 'grua_escuro'], 'obra')
                        if k == 5:
                            B.caixa('isol', (-lx / 2, lx / 2), (-0.12, 0.12), sorted((-g * 0.61, -g * 0.79)), 'betao_laje' if ultimo else 'isolamento', 'obra', 0, o)
                        if n in grua and (g, j, k) == (1, 1, 5):
                            t, X, xe, ze, cima = grua[n], (a + b) / 2, 17.4, -11.5, 15.4
                            desce = 0.42 + 0.030 * (cima - y)                # quanto mais fundo, mais tempo
                            ch = [(t, xe, CHAO, ze, 0), (t + 0.42, xe, 13.0, ze + 0.2, 0), (t + 0.60, xe - 1.6, cima, ze + 2.4, 3), (t + 1.02, X, cima, zc - 0.2, INCLINA), (t + 1.12, X, cima - 0.6, zc, INCLINA),
                                  (t + 1.05 + desce * 0.72, X, y + 1.9, zc, INCLINA), (t + 1.05 + desce * 0.92, X, y + 0.30, zc, 0), (t + 1.09 + desce, X, y, zc, 0)]
                            s.ica(cap, ch, ch[-1][0], o, (X, y, zc), [(X + p, y + 0.25, zc + q) for p in (-3.2, 3.2) for q in (-0.42, 0.42)], 'x', 6.4,
                                  chega=0.05 if n == 2 else 3.4, sobe=1.7)
                        else:
                            par.append(o)
                    fila.append(par)
            for i, objs in enumerate(fila):
                for q, o in enumerate(objs):
                    s.assenta(cap, inicio[n] + dura[n] * (i + 0.5 * q) / len(fila), o)
            if ultimo:
                continue
            # camada de betão: só depois de todas as lajes do piso, com a frente a avançar da esquerda para a direita
            t1, zonas = [1.04, 1.93, 3.10, 3.99][n], []
            for a, b in lados:
                for g in (1, -1):
                    zonas += [((a, b), sorted((g * 1.4, g * 7.4))), ((a, b), sorted((g * 7.6, g * 8.795)))]
            zonas += [((-9.6, -5.3), (-1.4, 1.4)), ((-2.9, -0.1), (-1.18, 1.18)), ((5.3, 9.6), (-1.4, 1.4))]
            for i, (x, z) in enumerate(zonas):
                dur = 0.70
                m = B.Malha().caixa(0, x[1] - x[0], 0, 0.08, -(z[1] - z[0]) / 2, (z[1] - z[0]) / 2)
                o = B._obj('camada-%d-%d' % (n, i), m.fazer('camada'), B.P(x[0], y + 0.25, sum(z) / 2), ['betonagem'], 'obra', seco=0.0)
                f0, f1 = (x[0] + 9.6) / 19.2, (x[1] + 9.6) / 19.2
                s.junta(cap, t1, dur, o, lambda u, f0=f0, f1=f1: dict(esc=(min(max((suave(u) - f0) / (f1 - f0), 1e-3), 1), 1, 1), ver=suave(u) > f0, seco=0.0))
                s.junta(cap, t1 + dur + 0.1, 0.9, o, lambda u: dict(seco=u), nasce=False)

    # ---- fachada

    def fachada(s):
        """Os painéis Baupanel põem-se ao alto a partir da varanda, piso a piso. A grua traz o último da frente, no piso 3:
        pousa-o no bordo da varanda, solta-se, e o painel recua até ao sítio."""
        cap, ed, D = 'fachada', s.ed, s.D
        cortes = [(-9.6, -5.6), (-5.6, -1.6), (-1.4, 2.6), (2.6, 5.6), (5.6, 9.6)]
        geo = {k['id']: k for k in B.geometria()['caixas']}
        inicio, grua = [0.12, 0.62, 1.12, 1.62], {3: 0.95}
        cinza, branco, caixilho = [1.75, 2.15, 2.55, 3.15], [2.85, 3.15, 3.45, 3.95], [3.50, 3.80, 4.10, 4.60]

        def apruma(t0, o, g):
            """Roda à volta da aresta de baixo, do lado da varanda, de inclinado até ao prumo."""
            def f(u):
                a = math.radians(13) * (1 - u) ** 2
                y, z = 1.455 * math.cos(a) + 0.165 * math.sin(a), 1.455 * math.sin(a) - 0.165 * math.cos(a)
                return dict(d=(0, y - 1.455, g * (z + 0.165)), rot=(g * a, 0, 0))
            s.junta(cap, t0, 0.28, o, f)
        for n in range(4):
            y0, y1 = n * 3.24, n * 3.24 + 2.91
            for g, nome in ((1, 'frente'), (-1, 'tras')):
                xs = [(geo[o['id']]['x'], o) for i, o in ed['fachada'].items() if i.startswith(('vao-%s-p%d' % (nome, n), 'porta-entrada' if g > 0 and n == 0 else '-'))]
                for j, (a, b) in enumerate(cortes):
                    furos = [(q[0] - a, q[1] - a, 0.0, 2.6) for q, _ in xs if q[0] > a and q[1] < b]
                    X, L = (a + b) / 2, b - a
                    furos += [(0, 0.155, 2.755, 2.91)] if j in (0, 2) else [(L - 0.155, L, 2.755, 2.91)] if j in (1, 4) else []      # recorte nas consolas
                    o = B._obj('bau-%s-%d-%d' % (nome, n, j), B._parede(b - a, 2.91, 0.33, furos), B.P(X, (y0 + y1) / 2, g * 7.48), ['parede_obra'], 'obra', cinza=-9.0, branco=-9.0)
                    if g > 0 and j == 4 and n in grua:
                        t, xe, ze, zv = grua[n], 16.2, -11.5, 9.20
                        cima = 14.55
                        desce = 0.40 + 0.030 * (cima - y0)
                        ch = [(t, xe, CHAO, ze), (t + 0.42, xe, 13.0, ze + 0.2), (t + 0.60, xe - 1.0, cima, ze + 2.4), (t + 0.98, X, cima, zv), (t + 1.06, X, cima - 0.2, zv), (t + 1.02 + desce, X, y0 + 0.004, zv), (t + 1.02 + desce + 0.30, X, y0 + 0.004, zv),
                              (t + 1.02 + desce + 0.62, X, y0, 7.48)]
                        s.ica(cap, ch, t + 1.02 + desce, o, (X, y0, 7.48), [(X - 1.3, y1, 7.48), (X + 1.3, y1, 7.48)], 'x', 2.6, chega=0.05, cai=0.8, sobe=1.2)
                    else:
                        apruma(inicio[n] + 0.040 * (2 * j + (g > 0)), o, g)
                    s.junta(cap, cinza[n] + j * 0.03, 0.70, o, lambda u: dict(cinza=-1.9 + 3.8 * u, branco=-9.0), nasce=False)
                    s.junta(cap, branco[n] + j * 0.02, 0.55, o, lambda u: dict(cinza=9.0, branco=-1.8 + 3.6 * u), nasce=False)
                for i in ('teto', 'paramento'):
                    o = ed['acabamento']['%s-varanda-%s-p%d' % (i, nome, n)]
                    B.pintar(o, 'reboco_av')
                    o['avanco'] = -9.0
                    s.junta(cap, branco[n], 0.55, o, lambda u: dict(avanco=-0.4 + 3.9 * u))
                for i, (_, o) in enumerate(sorted(xs, key=lambda q: q[0][0])):      # os caixilhos entram nos vãos a partir da varanda
                    s.junta(cap, caixilho[n] + 0.045 * i + (0 if g > 0 else 0.02), 0.26, o, lambda u, g=g: dict(d=(0, 0, g * 0.38 * (1 - u) ** 2)))
        # base: brita, lancil, patamar, degrau e rampa
        t = B.terreno(relva=False, arvores=False, envolvente=False, rua=False)
        for k, o in t.items():
            if k == 'relva':
                bpy.data.objects.remove(o)
            elif k == 'lancil-faixa':
                s.junta(cap, 2.3, 0.8, o, lambda u: dict(d=(0, -0.32 * (1 - suave(u)), 0), ver=u > 0))
            else:
                s.junta(cap, 3.4, 0.45, o, lambda u: dict(d=(0, -0.12 * (1 - suave(u)), 0)))
        s.junta(cap, 2.2, 1.3, s.poco, lambda u: dict(poe=_Chave(s._poe_poco, 20, 1, u)), nasce=False)
        s.junta(cap, 3.4, 0.0, ed['fundacao']['embasamento'], lambda u: dict())
        for i, o in ed['exterior'].items():
            s.junta(cap, 2.6, 1.2, o, lambda u: dict(d=(0, -0.75 * (1 - suave(u)), 0), ver=u > 0))

    # ---- varandas

    def varandas(s):
        """Chão, postes da esquerda para a direita, bandas de rede de baixo para cima. A grua traz o último poste e uma banda do piso 3."""
        cap, ed = 'varandas', s.ed
        for n in range(4):
            for nome in ('frente', 'tras'):
                o = ed['acabamento']['chao-varanda-%s-p%d' % (nome, n)]
                B.pintar(o, 'epoxi_av')
                o['avanco'] = -20.0
                s.junta(cap, 0.0, 0.8, o, lambda u: dict(avanco=-10.0 + 20.5 * u))
        xs = s.D['pilaretes']['x']
        for nome, g in (('frente', 1), ('tras', -1)):
            for k in range(21):
                o = ed['fachada']['poste-%s-%d' % (nome, k + 1)]
                if g > 0 and k == 20:
                    t, X, Z = 0.92, o.location.x, -o.location.y
                    y0, xe, ze = o.location.z - o.dimensions.z / 2, 9.6, -11.4
                    ch = [(t, xe, CHAO, ze, -90), (t + 0.06, xe, CHAO, ze, -87), (t + 0.50, xe, CHAO, ze, 0), (t + 0.60, xe, 0.6, ze, 0), (t + 0.88, 12.0, 0.8, -1.5, 0), (t + 1.16, 11.6, 0.8, 8.6, 0),
                          (t + 1.34, X + 0.2, 0.7, Z + 0.55, 0), (t + 1.46, X, 0.5, Z, 0), (t + 1.64, X, y0, Z, 0)]
                    s.ica(cap, ch, t + 1.64, o, (X, y0, Z), [(X - 0.03, 13.98, Z), (X + 0.03, 13.98, Z)], 'x', 0.7, chega=0.05, sobe=0.9)
                else:
                    s.assenta(cap, 0.12 + 0.090 * k + (0 if g > 0 else 0.03), o)
        t0 = 2.70                                       # bandas do piso 0 ao 3; a platibanda fecha
        for n in range(5):
            for g, nome in ((-1, 'tras'), (1, 'frente')):
                if n == 4:
                    s.assenta(cap, 5.58 + (0.10 if g > 0 else 0), ed['cobertura']['malha-cobertura-' + nome])
                    continue
                for j, q in enumerate(('T1', 'T2')):
                    o = ed['fachada']['malha-%s-p%d-%s' % (nome, n, q)]
                    if n == 3 and g > 0 and j == 1:
                        X, y0, Z, t, xe, ze, cima = o.location.x, 9.24, 8.88, 3.92, 17.0, -11.5, 15.0
                        ch = [(t, xe, CHAO, ze), (t + 0.42, xe, 13.5, ze + 0.2), (t + 0.60, xe - 1.6, cima, ze + 2.4), (t + 1.00, X, cima, 9.16), (t + 1.08, X, cima - 0.2, 9.16), (t + 1.34, X, y0, 9.12), (t + 1.64, X, y0, 9.12), (t + 1.78, X, y0, Z)]
                        s.ica(cap, ch, t + 1.34, o, (X, y0, Z), [(X - 3.4, 10.74, Z), (X + 3.4, 10.74, Z)], 'x', 6.8, chega=2.7, sobe=1.7)
                    else:
                        s.assenta(cap, t0 + n * 0.27 + 0.05 * (2 * j + (g > 0)), o)
        s.assenta(cap, t0 + 0.18, ed['fachada']['malha-alpendre'])

    # ---- cobertura

    # canto da frente, do lado direito, aberto em degrau para se verem as camadas: (até onde vai em x, a partir de que z)
    DEGRAU = dict(pendente=(7.5, 6.6), isolamento=(6.1, 5.6), tela=(4.7, 4.6), acabamento=(3.3, 3.6))

    def cobertura(s):
        """Caixa de acesso, camada de pendente, isolamento, impermeabilização, acabamento e painéis solares. Caleiras pela folha 13."""
        cap, N = 'cobertura', s.N
        cx = s.ed['cobertura']['nucleo-cobertura']
        X, Z = cx.location.x, -cx.location.y
        topo = B.ACESSO['y'][1]
        ch = [(0.62, 16.8, CHAO, -11.5), (0.96, 16.8, 8.0, -11.0), (1.22, 13.5, 15.2, -7.0), (1.62, X, 15.2, Z), (1.98, X, 12.88, Z)]
        s.ica(cap, ch, 1.98, cx, (X, 12.88, Z), [(X + a, topo, Z + b) for a in (-0.65, 0.65) for b in (-0.6, 0.6)], 'x', 1.3, chega=0.05, sobe=1.3)

        # superfícies: (z, y) de trás para a frente, com a camada de cima descontada em e metros
        def pele(e):
            q = [(0, N['cumeeira'] - e), (8.38 - e, 13.15 - e), (8.38 - e, 13.02 - e), (8.71 + e, 13.02 - e), (8.71 + e, 13.16 - e), (8.80 - 0.2 * e, 13.16 - e)]
            return [(-a, b) for a, b in q[:0:-1]] + q
        p = [(0, N['cumeeira'] - 0.066), (8.314, 13.084), (8.314, 12.954), (8.795, 12.954)]
        nua = [(-a, b) for a, b in p[:0:-1]] + p
        chapa = [(-8.795, 12.88), (8.795, 12.88)]

        def corta(q, a, b):
            """Troço da linha entre z = a e z = b."""
            em = lambda v: next(p0[1] + (p1[1] - p0[1]) * (v - p0[0]) / (p1[0] - p0[0]) for p0, p1 in zip(q, q[1:]) if p0[0] <= v <= p1[0] and p1[0] > p0[0])
            a, b = max(a, q[0][0]), min(b, q[-1][0])
            return ([] if a == q[0][0] else [(a, em(a))]) + [v for v in q if a <= v[0] <= b] + ([] if b == q[-1][0] else [(b, em(b))])

        def faixa(nome, t0, dur, mat, cima, baixo, a, b, **props):
            """Troço de camada entre z = a e z = b, que se estende da esquerda para a direita. Devolve o comprimento."""
            camada = nome.split('-')[0]
            x1, zc = s.DEGRAU[camada]
            L = 9.6 + (x1 if a >= zc - 1e-6 else 9.6)
            m = B.Malha().perfil(corta(cima, a, b) + corta(baixo, a, b)[::-1], 0, L)
            o = B._obj(nome, m.fazer(nome, normais=True), B.P(-9.6, 0, 0), [mat], 'obra', **props)
            s.junta(cap, t0, dur, o, lambda u: dict(esc=(min(max(19.2 * suave(u) / L, 1e-3), 1), 1, 1), **({'seco': 0.0} if props else {})))
            return o, L
        z = [0, 1.2, 2.4, 3.6, 4.6, 5.6, 6.6, 8.2, 8.8]
        for i, (a, b) in enumerate(((-8.8, 6.6), (6.6, 8.8))):
            o, _ = faixa('pendente-%d' % i, 2.10, 0.85, 'betonagem', nua, chapa, a, b, seco=0.0)
            s.junta(cap, 2.85, 0.8, o, lambda u: dict(esc=(1, 1, 1), seco=u), nasce=False)
        for k in range(8):                                 # isolamento e tela da caleira para a cumeeira, nas duas águas
            for g in (1, -1):
                a, b = sorted((g * z[7 - k], g * z[8 - k]))
                faixa('isolamento-%d-%d' % (k, g), 2.75 + k * 0.05, 0.70, 'placas', pele(0.012), nua, a, b)
                t0 = 3.25 + k * 0.06
                _, L = faixa('tela-%d-%d' % (k, g), t0, 0.75, 'tela', pele(0.006), pele(0.012), a, b)
                if k == 0:
                    continue
                r = B.Malha().tubo((0, 0, a), (0, 0, b), 1.0, 20, 0, True)
                y = lambda v: N['cumeeira'] - 0.27 * abs(v) / 8.38
                ra = lambda u: 0.16 * math.sqrt(max(1 - 0.92 * suave(u), 0.01))
                o = B._obj('rolo-%d-%d' % (k, g), r.fazer('rolo'), B.P(-9.6, (y(a) + y(b)) / 2, 0), ['tela'], 'obra')
                o.rotation_euler = (math.atan2(y(b) - y(a), b - a), 0, 0)
                s.junta(cap, t0, 0.75, o, lambda u, ra=ra, L=L: dict(d=(min(19.2 * suave(u), L) * 0.997, ra(u) - 0.004, 0), esc=(ra(u), 1, ra(u)), ver=19.2 * suave(u) < L - 0.02))
        for i, (a, b) in enumerate(((-8.372, 3.6), (3.6, 8.372))):      # nas caleiras fica a impermeabilização à vista
            faixa('acabamento-%d' % i, 3.95, 0.80, 'cobertura', pele(0.0), pele(0.006), a, b)
        # painéis solares, com os apoios; as duas mesas do quadrante aberto não entram
        mesas = {i: [o for q, o in s.ed['pv'].items() if q == 'pv-%d' % i or q.startswith('pv-%d-' % i)] for i in range(1, 9)}
        for o in mesas[7] + mesas[8]:
            B.mostrar(o, False)
        for k, i in enumerate((1, 5, 2, 3, 4)):
            s.assenta(cap, 4.70 + 0.12 * k, mesas[i])
        o = s.ed['pv']['pv-6']
        X, Z, y0 = o.location.x, -o.location.y, o.location.z - 0.2
        ch = [(4.05, 16.6, CHAO, -11.5), (4.40, 16.4, 9.0, -11.0), (4.66, 14.0, 15.2, -7.0), (5.12, X, 15.2, Z), (5.52, X, y0, Z)]
        s.ica(cap, ch, 5.52, mesas[6], (X, y0, Z), [(X + a, o.location.z, Z + b) for a in (-2.4, 2.4) for b in (-0.6, 0.6)], 'x', 4.8, chega=3.1, sobe=1.6)


class _Chave:
    """Função com argumentos comparáveis, para só se refazer uma malha quando os argumentos mudam."""

    def __init__(s, f, *a):
        s.f, s.a = f, a

    def __call__(s, o):
        s.f(*s.a)(o)

    def __eq__(s, q):
        return isinstance(q, _Chave) and s.a == q.a

    __hash__ = None


# ---------------------------------------------------------------- traçar

def poe_camara(c):
    q = Projecao(c)
    s = bpy.context.scene
    o = B.camara(B.P(*c['pos']), B.P(*c['alvo']), c['lente'])
    o.rotation_euler = (math.pi / 2 + q.incl, 0, -q.rumo)
    o.data.shift_x, o.data.shift_y = 0, q.desl
    o.data.dof.use_dof = False
    s.camera = o
    veu = bpy.data.materials.get('rede')
    if veu and 'pixel' in veu.node_tree.nodes:
        veu.node_tree.nodes['pixel'].outputs[0].default_value = 36.0 / c['lente'] / s.render.resolution_x
    return q


def prepara(perfil, fios, res=None, amostras=None):
    p = PERFIS[perfil]
    if perfil != 'imagem-final' and B.GUARDA == 'malha':    # o véu imita a quadrícula de 5 cm; os perfis verticais traçam-se a sério
        B._rede = _rede_veu
        B._RECEITAS['rede'] = _veu
    s = B.preparar('clip' if perfil != 'imagem-final' else 'final', threads=fios)
    s.render.resolution_x, s.render.resolution_y = res or p['res']
    s.cycles.samples = amostras or p['amostras']
    s.cycles.adaptive_threshold = p['limiar']
    s.cycles.adaptive_min_samples = min(4, s.cycles.samples)
    s.cycles.seed = 3
    s.render.fps = IPS
    s.render.use_persistent_data = True
    return s


def _le(p):
    from PIL import Image
    with Image.open(p) as im:
        return np.asarray(im.convert('RGB'))


def _grava(p, a):
    from PIL import Image
    os.makedirs(os.path.dirname(p), exist_ok=True)
    Image.fromarray(a).save(p[:-4] + '.parte.png', compress_level=3)
    os.replace(p[:-4] + '.parte.png', p)


def retangulos(cont, proj, w, h, sol, margem, fechada=False):
    """Junta os contornos em poucos retângulos de píxeis (x0, y0, x1, y1), com as sombras no chão incluídas."""
    rs = []
    for pts, sombra in cont:
        q = np.stack([pts[:, 0], pts[:, 2], -pts[:, 1]], -1)
        grupos = [q]
        if sombra and sol is not None:
            k = np.maximum(q[:, 1] + 1.3, 0) / sol[1]
            if fechada:                              # com a fachada fechada, a sombra do que está à frente não passa da parede
                k = np.where((q[:, 2] > 7.3) & (q[:, 0] < 9.8), np.minimum(k, (q[:, 2] - 7.2) / sol[2]), k)
            grupos[0] = np.concatenate([q, q - sol * k[:, None]])
        xy, d = proj(grupos[0])
        if d.min() < 0.5:
            return [(0, 0, w, h)]
        a, b = xy.min(0) * (w, h) - margem, xy.max(0) * (w, h) + margem
        r = (max(int(a[0]), 0), max(int(a[1]), 0), min(int(b[0]) + 1, w), min(int(b[1]) + 1, h))
        if r[2] - r[0] > 2 and r[3] - r[1] > 2:
            rs.append(r)
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    junta = lambda a, b: (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
    custo = 0.03 * w * h                             # cada retângulo a mais tem um preço fixo
    while len(rs) > 1:
        m = min(((area(junta(a, b)) - area(a) - area(b), i, j) for i, a in enumerate(rs) for j, b in enumerate(rs) if i < j))
        if m[0] > custo and len(rs) <= 5:
            break
        a, b = rs[m[1]], rs[m[2]]
        rs = [r for k, r in enumerate(rs) if k not in m[1:]] + [junta(a, b)]
    return rs


def traca(pasta, r=None):
    """Traça a imagem inteira ou um retângulo; devolve a imagem em 8 bits."""
    s = bpy.context.scene.render
    w, h = s.resolution_x, s.resolution_y
    s.use_border = s.use_crop_to_border = r is not None
    if r is not None:
        s.border_min_x, s.border_max_x = (r[0] + 0.01) / w, (r[2] + 0.01) / w
        s.border_min_y, s.border_max_y = (h - r[3] + 0.01) / h, (h - r[1] + 0.01) / h
    p = os.path.join(pasta, 'recorte-%d.png' % os.getpid())
    s.image_settings.file_format, s.filepath = 'PNG', p
    s.image_settings.color_mode = 'RGB'
    bpy.ops.render.render(write_still=True)
    a = _le(p)
    os.remove(p)
    if r is not None and a.shape[:2] != (r[3] - r[1], r[2] - r[0]):
        raise RuntimeError('recorte com tamanho inesperado: %s %s' % (a.shape, r))
    return a


def cola(fundo, a, r, borda):
    """Cola o recorte com um bordo de passagem para dentro, exceto nos limites da imagem."""
    h, w = fundo.shape[:2]
    x = np.minimum(np.arange(r[0], r[2]) - r[0] + (1e4 if r[0] == 0 else 0), r[2] - 1 - np.arange(r[0], r[2]) + (1e4 if r[2] == w else 0))
    y = np.minimum(np.arange(r[1], r[3]) - r[1] + (1e4 if r[1] == 0 else 0), r[3] - 1 - np.arange(r[1], r[3]) + (1e4 if r[3] == h else 0))
    m = np.clip(np.minimum(x[None], y[:, None]) / borda, 0, 1)[..., None]
    z = fundo[r[1]:r[3], r[0]:r[2]]
    fundo[r[1]:r[3], r[0]:r[2]] = np.round(z * (1 - m) + a * m).astype(np.uint8)


def capitulo_montagem(cap, a):
    s = prepara(a.perfil, a.fios, a.res, a.amostras or CAPITULOS[cap].get('amostras', {}).get(a.perfil))
    obra = Obra()
    sol = B.luz(CAPITULOS[cap]['hora'])
    d = sol.rotation_euler.to_matrix() @ Vector((0, 0, 1))
    d = np.array([d.x, d.z, -d.y])
    n = n_imagens(cap)
    if a.imagem_final:
        t = CAPITULOS[cap]['dur'] if a.instante is None else a.instante
        obra.aplica(cap, t)
        poe_camara(camara_em(cap, t))
        t0 = time.time()
        _grava(os.path.join(a.saida, '%s.png' % cap), traca(a.saida))
        print('GRAVADO %s.png %.1f s' % (cap, time.time() - t0), flush=True)
        return
    pasta = os.path.join(a.saida, cap, 'bruto')
    os.makedirs(pasta, exist_ok=True)
    caminho = lambda i: os.path.join(pasta, '%04d.png' % i)
    ini, fim = map(int, a.imagens.split('-')) if a.imagens else (0, n - 1)
    lista = [i for i in range(ini, min(fim, n - 1) + 1) if i % a.passo == 0 or i == n - 1]
    dt = CAPITULOS[cap]['dur'] / (n - 1)
    w, h = s.render.resolution_x, s.render.resolution_y
    ultima, feito, conta = None, -1, []
    for i in lista:
        if os.path.exists(caminho(i)):
            continue
        t0, c0 = time.time(), time.process_time()
        cam = camara_em(cap, i * dt)
        antes = [j for j in range(max(0, i - 12), i) if os.path.exists(caminho(j))]
        parte = bool(antes) and camara_em(cap, antes[-1] * dt) == cam
        if parte and feito != antes[-1]:
            ultima = _le(caminho(antes[-1])).copy()
            obra.aplica(cap, antes[-1] * dt)
        cont = obra.aplica(cap, i * dt)
        proj = poe_camara(cam)
        area = 1.0
        if a.simular:
            parte = i > 0 and camara_em(cap, (i - 1) * dt) == cam
            conta.append(min(1.0, sum((r[2] - r[0]) * (r[3] - r[1]) for r in retangulos(cont, proj, w, h, d, w // 90, cap in ('fachada', 'varandas'))) / (w * h)) if parte else 1.0)
            continue
        if parte:
            rs = retangulos(cont, proj, w, h, d, w // 90, cap in ('fachada', 'varandas'))
            area = sum((r[2] - r[0]) * (r[3] - r[1]) for r in rs) / (w * h)
            if area > 0.9:
                ultima = traca(pasta).copy()
            else:
                for r in rs:
                    cola(ultima, traca(pasta, r), r, w // 160)
        else:
            ultima = traca(pasta).copy()
        _grava(caminho(i), ultima)
        feito = i
        print('%s %d/%d  %.1f s (%.0f s de processador)  %.0f %% da imagem' % (cap, i, n - 1, time.time() - t0, time.process_time() - c0, 100 * area), flush=True)
    if conta:
        print('SIMULADO %s: %d imagens, equivalem a %.0f inteiras' % (cap, len(conta), sum(conta)), flush=True)


# ---------------------------------------------------------------- capa e preco

def capitulo_pronto(cap, a):
    """Edifício pronto. capa: a câmara aproxima-se, todas as imagens são traçadas por inteiro.
    preco: câmara parada, cai a noite e as casas acendem-se; bastam duas imagens, uma com as luzes apagadas e a final."""
    s = prepara('imagem-final' if cap == 'preco' and a.perfil == 'final' else a.perfil, a.fios, a.res, a.amostras or CAPITULOS[cap].get('amostras', {}).get(a.perfil))
    ed = B.carregar_edificio()
    B.terreno()
    B.luz(CAPITULOS[cap]['hora'], exposicao=CAPITULOS[cap].get('exposicao'))
    if cap == 'capa':
        B.materiais()['luz'].node_tree.nodes['emissao'].inputs[1].default_value = 18.0
    pasta = os.path.join(a.saida, cap, 'bruto')
    os.makedirs(pasta, exist_ok=True)

    def grava(p, t):
        t0 = time.time()
        poe_camara(camara_em(cap, t))
        _grava(p, traca(pasta))
        print('%s  %s  %.1f s' % (cap, os.path.basename(p), time.time() - t0), flush=True)
    if a.imagem_final:
        return grava(os.path.join(a.saida, '%s.png' % cap), CAPITULOS[cap]['dur'])
    if cap == 'preco':
        for o in ed['luz'].values():
            o.hide_render = True
        if not os.path.exists(os.path.join(pasta, 'apagado.png')):
            grava(os.path.join(pasta, 'apagado.png'), 0)
        return
    n = n_imagens(cap)
    ini, fim = map(int, a.imagens.split('-')) if a.imagens else (0, n - 1)
    for i in range(ini, min(fim, n - 1) + 1):
        p = os.path.join(pasta, '%04d.png' % i)
        if (i % a.passo == 0 or i == n - 1) and not os.path.exists(p):
            if a.simular:
                continue
            grava(p, CAPITULOS[cap]['dur'] * i / (n - 1))


# ---------------------------------------------------------------- composição

def _amplia(a, w, h):
    from PIL import Image
    return a if a.shape[:2] == (h, w) else np.asarray(Image.fromarray(a).resize((w, h), Image.LANCZOS))


def compoe(cap, a):
    from PIL import Image, ImageDraw, ImageFilter
    w, h = a.res or (1920, 1080)
    pasta = os.path.join(a.saida, cap)
    final = os.path.join(a.saida, cap + '.png')
    F = _amplia(_le(final), w, h).astype('f') if os.path.exists(final) else None
    for p in glob.glob(os.path.join(pasta, '[0-9][0-9][0-9][0-9].png')):
        os.remove(p)
    n = n_imagens(cap)
    funde = 8 if F is not None else 0                       # imagens a mais, já com tudo parado, em que o clip passa para a imagem final
    if cap == 'preco':                                      # o sol apaga-se, depois as casas acendem-se uma a uma
        A = _amplia(_le(os.path.join(a.saida, 'capa.png')), w, h).astype('f')
        N = _amplia(_le(os.path.join(pasta, 'bruto', 'apagado.png')), w, h).astype('f')
        q, yy, xx = Projecao(camara_em(cap, 0)), *np.mgrid[0:h, 0:w]
        casas = []
        for k in range(8):                                  # frente: quatro pisos, dos dois lados da parede central
            y, (x0, x1) = 3.24 * (k // 2), ((-9.7, -1.5), (-1.5, 9.7))[k % 2]
            v = q(np.array([(x0, y - 0.45, 8.8), (x1, y - 0.45, 8.8), (x1, y + 2.79, 8.8), (x0, y + 2.79, 8.8)]))[0] * (w, h)
            im = Image.new('L', (w, h))
            ImageDraw.Draw(im).polygon([tuple(p) for p in v], fill=255)
            casas.append(np.asarray(im).astype('f') / 255)
        soma = np.maximum(sum(casas), 1)
        for i in range(n):
            t = CAPITULOS[cap]['dur'] * i / (n - 1)
            f = suave(t / 1.7)
            m = sum(c * suave((t - 1.05 - 0.17 * o) / 0.45) for c, o in zip(casas, (2, 0, 5, 3, 1, 6, 7, 4))) / soma
            m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 400))).astype('f') / 255
            m = np.maximum(m, suave((t - 1.2) / 1.6) * (1 - np.clip(sum(casas), 0, 1)))[..., None]
            o = A * (1 - f) + N * f + (F - N) * m * f
            if i == n - 1:
                o = F
            _grava(os.path.join(pasta, '%04d.png' % i), np.clip(np.round(o), 0, 255).astype(np.uint8))
        return
    brutos = {int(os.path.basename(p)[:4]): p for p in glob.glob(os.path.join(pasta, 'bruto', '[0-9][0-9][0-9][0-9].png'))}
    antes = ORDEM[ORDEM.index(cap) - 1]
    p = os.path.join(a.saida, antes + '.png')
    P = _amplia(_le(p), w, h).astype('f') if cap not in ('capa', 'terreno') and os.path.exists(p) else None      # da capa para o terreno é a página que dissolve
    dt = CAPITULOS[cap]['dur'] / (n - 1)                    # quantas imagens, desde o início, têm a câmara em que o capítulo anterior parou
    fixa = 0 if P is None else next((i for i in range(n) if camara_em(cap, i * dt) != camara_em(antes, 99)), n + funde)
    L0 = _amplia(_le(brutos[0]), w, h).astype('f')
    for i in range(n + funde):
        j = max(k for k in brutos if k <= i)
        o = L = _amplia(_le(brutos[j]), w, h).astype('f')
        if fixa > 1 and i < fixa:
            # o que não mudou desde o início do capítulo vem da imagem final do anterior; mudanças ligeiras de luz somam-se
            d = np.abs(L - L0).max(-1)
            m = Image.fromarray(np.clip(d * 12, 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
            m = np.clip((np.asarray(m).astype('f') - 70) / 110, 0, 1)[..., None]
            o = (P + L - L0) * (1 - m) + L * m
            if fixa < n:                                    # a câmara vai arrancar: larga aos poucos a imagem parada
                f = suave((i - fixa + 7) / 7)
                o = o * (1 - f) + L * f
        elif P is not None and fixa <= 1 and i < (5 if fixa else 14):
            # passagem do capítulo anterior; é curta quando a câmara arranca do mesmo sítio
            f = suave(i / (4 if fixa else 13))
            o = P * (1 - f) + L * f
        if i >= n:
            f = suave((i - n + 1) / funde)
            o = o * (1 - f) + F * f
        _grava(os.path.join(pasta, '%04d.png' % i), np.clip(np.round(o), 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- âncoras

def ancoras():
    """Posição dos pontos do guião na imagem final de cada capítulo."""
    g = json.load(open(os.path.join(AQUI, 'guiao.json'), encoding='utf8'))
    r = {}
    for c in g['capitulos']:
        if c['id'] in CAPITULOS and any(p.get('p3d') for p in c['pontos']):
            q = Projecao(camara_em(c['id'], 99))
            r[c['id']] = []
            for p in c['pontos']:
                if not p.get('p3d') and (c['id'], p['rotulo']) not in MUDA:
                    continue                                      # ponto sem sítio na imagem (pílula): não se projeta, dava NaN no JSON
                xy, _ = q(MUDA.get((c['id'], p['rotulo']), p['p3d']))
                r[c['id']].append(dict(rotulo=p['rotulo'], x=round(float(xy[0]), 4), y=round(float(xy[1]), 4)))
    f = os.path.join(AQUI, 'ancoras-montagem.json')
    json.dump(r, open(f, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(f)
    for c, ps in r.items():
        for p in ps:
            print('%-10s %-18s %.3f %.3f' % (c, p['rotulo'], p['x'], p['y']))


# pontos deslocados em relação ao guião para ficarem à vista nesta câmara
MUDA = {
    ('terreno', 'Fundação'): (9.7, -0.75, -2.0),
    ('nucleo', 'Elevador'): (-4.0, 8.3, 1.4),
    ('nucleo', 'Escada'): (2.4, 8.3, 1.4),
    ('lajes', 'Camada de betão'): (4.8, 3.24, 6.4),
    ('varandas', 'Postes'): (3.6, 8.4, 8.86),
    ('varandas', 'Rede'): (6.2, 7.0, 8.9),
    ('cobertura', 'Camadas'): (5.4, 13.2, 6.0),
    ('cobertura', 'Caleira'): (3.0, 13.25, 8.45),
    ('cobertura', 'Remate'): (-6.0, 13.6, 8.88),
    ('cobertura', 'Fotovoltaico'): (5.2, 13.37, -2.7),
}


# ---------------------------------------------------------------- linha de comandos

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--capitulo', help='um id, vários separados por vírgulas ou todos')
    a.add_argument('--perfil', choices=('prova', 'media', 'final'), default='prova')
    a.add_argument('--imagens', help='a-b (inclusive), a partir de 0')
    a.add_argument('--saida', default='.')
    a.add_argument('--imagem-final', action='store_true')
    a.add_argument('--instante', type=float, help='com --imagem-final: outro instante, em segundos (provas)')
    a.add_argument('--passo', type=int, default=1, help='traça só uma imagem em cada N (provas)')
    a.add_argument('--simular', action='store_true', help='não traça: conta quantas imagens inteiras equivalem ao capítulo')
    a.add_argument('--compor', action='store_true')
    a.add_argument('--ancoras', action='store_true')
    a.add_argument('--fios', type=int, default=0)
    a.add_argument('--amostras', type=int)
    a.add_argument('--res', type=lambda v: tuple(map(int, v.split('x'))), help='1280x720')
    a = a.parse_args()
    if a.ancoras:
        return ancoras()
    caps = ORDEM if a.capitulo == 'todos' else a.capitulo.split(',')
    a.saida = os.path.abspath(a.saida)
    if a.compor:
        for c in caps:
            compoe(c, a)
        return
    if len(caps) > 1:                          # um processo por capítulo: cena limpa, memória devolvida entre capítulos
        resto = sys.argv[1:]
        k = [i for i, v in enumerate(resto) if v.startswith('--capitulo')][0]
        depois = resto[k + (1 if '=' in resto[k] else 2):]
        return max([subprocess.run([sys.executable, '-u', os.path.abspath(__file__), *resto[:k], '--capitulo', c, *depois]).returncode for c in caps])
    c = caps[0]
    if a.imagem_final:
        if a.instante is None and os.path.exists(os.path.join(a.saida, c + '.png')):
            print('%s.png já existe: apagar para voltar a traçar' % c, flush=True)
            return
        a.perfil = 'imagem-final'
    _blender()
    (capitulo_pronto if c in ('capa', 'preco') else capitulo_montagem)(c, a)


if __name__ == '__main__':
    sys.exit(main())
