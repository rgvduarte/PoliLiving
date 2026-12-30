#!/usr/bin/env python3
"""A capa com vida: um ciclo de 30 segundos sobre a imagem final, com luzes que mudam e pessoas que entram, saem e passam.

  python vida.py lista   --vista larga                                   o que se passa em cada imagem, sem traçar
  python vida.py tracar  --vista larga --saida <pasta> --imagens 0-719   traça só os recortes onde há pessoas (retoma onde ia)
  python vida.py compor  --vista larga --saida <pasta> --tracado <pasta> --res 1920x1080     imagens em bruto RGB de 16 bits, para o ffmpeg
A primeira e a última imagem são a imagem final da capa, por isso o ciclo não tem emenda. O fundo não se volta a traçar: a cada recorte
tira-se o mesmo recorte sem pessoas, traçado na mesma cena, e só a diferença entra na imagem final, luz a luz.
As pessoas são figuras de escala, não representam ninguém.
"""
import argparse, math, os, sys, time
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import capa as K
import gente as G

CICLO, IPS = 30.0, 24
N = round(CICLO * IPS)
PP = 3.24

# ---------------------------------------------------------------- luzes: divisão -> (segundo em que muda, segundo em que volta). As acesas apagam-se, as apagadas acendem-se
MUDA = {'casa-d3-quarto': (1.6, 19.4), 'casa-e0-quarto': (5.2, 15.8), 'casa-d2-quarto2': (8.1, 21.6), 'casa-d1-quarto': (12.4, 25.7), 'casa-e3-sala': (10.2, 17.5),
        'casa-e2-quarto': (18.3, 28.4), 'casa-d0-quarto': (20.9, 27.2)}
NOVAS = {'casa-d3-quarto': (0.60, 0.45), 'casa-e2-quarto': (0.58, 0.60), 'casa-d2-quarto2': (0.62, 0.50), 'casa-d0-quarto': (0.62, 0.55), 'casa-e3-quarto': (0.6, 0.5)}


def pesos(t):
    r = K.pesos(None)
    for g, (a, b) in MUDA.items():
        tem = g in K.ACENDE
        q, tom = K.ACENDE[g][:2] if tem else NOVAS[g]
        def liga(d, s):                                  # acende depressa, apaga um pouco mais devagar, como uma lâmpada
            u = min(max((t - d) / (0.40 if s else 0.55), 0.0), 1.0)
            u = 1 - (1 - u) ** 3
            return u if s else 1 - u
        k = min(liga(a, 0) + (liga(b, 1) if t >= b else 0), 1) if tem else (liga(a, 1) if t < b else liga(b, 0))
        r[g] = k * q * np.array(K.CASAS) * (1 + (tom - 0.4) * np.array((-0.10, 0.06, 0.45)))
    return r


# ---------------------------------------------------------------- pessoas

def altura_chao(x, z):
    """Cota do chão em cada ponto do percurso: passeio, rampa, patamar e átrio (folha 2)."""
    if z > 10.35:
        return -0.37
    if z < 7.6:
        return 0.0
    if x > 0.7:
        return -0.03 - 0.34 * min((x - 0.7) / 6.0, 1.0)
    return -0.03


class Percurso:
    """Linha por pontos com cantos arredondados, percorrida a passo constante."""

    def __init__(s, pts, raio=0.9):
        p = np.array(pts, float)
        q = [p[0]]
        for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
            u, w = a - b, c - b
            r = min(raio, 0.45 * np.linalg.norm(u), 0.45 * np.linalg.norm(w))
            a1, c1 = b + u / np.linalg.norm(u) * r, b + w / np.linalg.norm(w) * r
            q += [(1 - t) ** 2 * a1 + 2 * t * (1 - t) * b + t * t * c1 for t in np.linspace(0, 1, 14)]
        s.p = np.array(q + [p[-1]])
        s.d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.p, axis=0), axis=1))])
        s.total = s.d[-1]

    def __call__(s, d):
        f = lambda e: np.array([np.interp(e, s.d, s.p[:, k]) for k in (0, 1)])
        a, b = f(max(d - 0.22, 0)), f(min(d + 0.22, s.total))
        return f(d), math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))


PELE = {'a': (0.46, 0.27, 0.18), 'b': (0.33, 0.18, 0.11), 'c': (0.50, 0.31, 0.21)}
# cores: pele, calças, casaco, sapatos, cabelo
ELENCO = {
    'chega': dict(estilo='35_01', vel=1.22, corpo=('mulher', 1.68, 'comprido', 'medio'), cores=(PELE['a'], (0.035, 0.037, 0.05), (0.33, 0.19, 0.095), (0.03, 0.025, 0.02), (0.045, 0.026, 0.016))),
    'pai': dict(estilo='16_15', vel=1.15, corpo=('homem', 1.80, 'casaco', 'curto'), cores=(PELE['b'], (0.05, 0.065, 0.10), (0.10, 0.125, 0.135), (0.03, 0.03, 0.03), (0.02, 0.015, 0.012))),
    'filha': dict(estilo='02_01', vel=1.15, corpo=('crianca', 1.16, 'casaco', 'medio'), cores=(PELE['b'], (0.07, 0.085, 0.14), (0.42, 0.095, 0.045), (0.45, 0.44, 0.42), (0.035, 0.02, 0.014))),
    'varanda': dict(estilo='02_01', vel=0.95, corpo=('homem', 1.76, 'camisola', 'curto'), cores=(PELE['c'], (0.06, 0.06, 0.07), (0.44, 0.42, 0.38), (0.05, 0.04, 0.03), (0.06, 0.035, 0.02))),
    'casa1': dict(estilo='16_16', vel=1.0, corpo=('mulher', 1.66, 'camisola', 'medio'), cores=(PELE['c'], (0.05, 0.05, 0.06), (0.12, 0.16, 0.18), (0.05, 0.04, 0.03), (0.05, 0.03, 0.018))),
    'casa2': dict(estilo='02_01', vel=1.0, corpo=('homem', 1.78, 'camisola', 'curto'), cores=(PELE['a'], (0.05, 0.05, 0.06), (0.20, 0.10, 0.07), (0.05, 0.04, 0.03), (0.03, 0.02, 0.014))),
    'sai2': dict(estilo='08_01', vel=1.65, corpo=('homem', 1.78, 'casaco', 'curto'), cores=(PELE['c'], (0.09, 0.09, 0.10), (0.05, 0.06, 0.08), (0.04, 0.035, 0.03), (0.04, 0.03, 0.02))),
    'chega2': dict(estilo='07_01', vel=1.38, corpo=('mulher', 1.70, 'casaco', 'comprido'), cores=(PELE['b'], (0.06, 0.07, 0.09), (0.36, 0.30, 0.22), (0.05, 0.04, 0.035), (0.025, 0.018, 0.012))),
    'espera': dict(estilo='16_16', vel=1.65, corpo=('mulher', 1.66, 'comprido', 'medio'), cores=(PELE['b'], (0.05, 0.05, 0.06), (0.16, 0.17, 0.19), (0.04, 0.035, 0.03), (0.03, 0.02, 0.014))),
    'mae': dict(estilo='35_01', vel=1.15, corpo=('mulher', 1.67, 'casaco', 'comprido'), cores=(PELE['a'], (0.06, 0.06, 0.075), (0.30, 0.22, 0.16), (0.04, 0.03, 0.025), (0.05, 0.03, 0.018))),
    'fala1': dict(estilo='16_15', vel=1.0, corpo=('homem', 1.77, 'casaco', 'curto'), cores=(PELE['b'], (0.08, 0.08, 0.09), (0.14, 0.15, 0.17), (0.04, 0.035, 0.03), (0.03, 0.02, 0.015))),
    'fala2': dict(estilo='16_16', vel=1.0, corpo=('mulher', 1.65, 'comprido', 'medio'), cores=(PELE['c'], (0.06, 0.055, 0.06), (0.38, 0.26, 0.14), (0.05, 0.04, 0.03), (0.035, 0.022, 0.014))),
    'varanda3': dict(estilo='02_01', vel=0.9, corpo=('homem', 1.74, 'camisola', 'curto'), cores=(PELE['a'], (0.07, 0.07, 0.08), (0.20, 0.24, 0.30), (0.05, 0.04, 0.03), (0.03, 0.02, 0.015))),
    'varanda2': dict(estilo='16_16', vel=0.9, corpo=('mulher', 1.64, 'camisola', 'medio'), cores=(PELE['a'], (0.07, 0.06, 0.06), (0.30, 0.12, 0.10), (0.05, 0.04, 0.03), (0.04, 0.025, 0.015))),
}
VEL = {n: e['vel'] for n, e in ELENCO.items()}
PORTA = (-0.05, 7.3)                                     # eixo da porta da rua
PASSEIO = 1.24                                           # metros por segundo
CHEGA = Percurso([(17.2, 11.75), (9.0, 11.75), (7.0, 9.75), (0.9, 9.55), (-0.02, 8.4), (-0.08, 6.6), (-0.10, 2.6)], 1.0)
SAI = Percurso([(-0.10, 2.8), (-0.06, 6.6), (0.0, 8.3), (0.9, 9.45), (6.8, 9.6), (8.6, 10.62), (17.4, 10.62)], 1.0)
T_SAI, T_CHEGA = 5.0, 13.0
CHEGA2 = Percurso([(17.2, 12.0), (9.2, 12.0), (7.0, 9.9), (0.9, 9.55), (-0.02, 8.4), (-0.08, 6.6), (-0.10, 3.6)], 1.0)
VIAGENS = [('sai2', SAI, 4.3), ('chega2', CHEGA2, 17.0)]
ESPERA_VEM = Percurso([(17.2, 11.75), (11.0, 11.1), (9.6, 10.75)], 1.0)   # quem espera à porta: vem da direita, fica no passeio e vai-se embora com quem sai
ESPERA_VAI = Percurso([(9.6, 10.75), (17.4, 10.75)], 1.0)
T_ESPERA = (26.0, 12.7)                                  # quando aparece e quando volta a partir    # quem anda sozinho na rua, por onde e quando parte (o ciclo fecha: o que passa dos 30 s continua no princípio)
SACADA = (-4.165, 2)                                     # sala do piso 2, à esquerda
T_VARANDA = (16.0, 31.5)
SACADA2 = (4.165, 1)                                     # sala do piso 1, à direita
T_VARANDA2 = (1.5, 12.5)
VARANDAS = [('varanda', SACADA, T_VARANDA, -1), ('varanda2', SACADA2, T_VARANDA2, 1)]
SACADA3 = (4.165, 3)                                     # sala do piso 3, à direita: alguém à varanda o ciclo inteiro, com a porta fechada atrás
ATRAS = 0.95                                             # a mãe segue o pai e a filha a esta distância, pelo mesmo percurso
CONVERSA = [('fala1', -6.95, 11.15, 84, 0.0), ('fala2', -6.15, 11.05, -96, 2.1)]   # duas pessoas à conversa no passeio, o ciclo inteiro: quem, x, z, rumo, fase
DENTRO = [('casa1', 0.7, 1, -5.6, -1.9, 5.7), ('casa2', 14.6, 3, 3.0, -1.0, 5.6), ('casa2', 24.0, 1, 2.6, -1.0, 5.6), ('casa1', 17.2, 0, -2.0, -5.6, 5.7),
          ('sai2', 21.0, 2, 2.8, -1.0, 5.6), ('chega2', 8.0, 0, 3.0, -0.8, 5.6), ('varanda2', 19.5, 3, -5.6, -2.0, 5.7), ('pai', 26.0, 2, -2.0, -5.6, 5.7),
          ('casa1', 11.0, 3, 3.0, -1.0, 5.6), ('casa2', 28.5, 1, -2.0, -5.6, 5.7)]     # quem, quando, piso, de x, até x, z


def rel(t, t0):
    """Tempo desde t0 dentro do ciclo de 30 s: o que começa perto do fim continua no princípio."""
    return (t - t0) % CICLO


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def folha(t, abre, fecha, ate=82.0):
    """Ângulo de uma porta: abre em 0,8 s e fecha devagar, com mola. Periódica no ciclo."""
    return max(ate * suave((t + k * CICLO - abre) / 0.8) * (1 - suave((t + k * CICLO - fecha) / 1.7)) for k in (-1, 0, 1))


def espera(t, C):
    n, a, b = 'espera', *T_ESPERA
    d = rel(t, a) * 1.3
    if d <= ESPERA_VEM.total:
        (x, z), g = ESPERA_VEM(d)
        k = suave((ESPERA_VEM.total - d) / 0.5)
        return [(n, x, altura_chao(x, z), z, g, dict(andar=C[n].fase(d), passo=0.35 + 0.65 * k, bracos=0.8))]
    tt, t2 = a + rel(t, a), b + CICLO
    if tt < t2:                                          # parada, a olhar para o telemóvel e de vez em quando para a porta
        (x, z), g = ESPERA_VEM(ESPERA_VEM.total)
        t1 = a + ESPERA_VEM.total / 1.3
        k = suave((tt - t1) / 0.7) * (1 - suave((tt - (t2 - 1.6)) / 0.7))
        vira = 180 * suave((tt - (t2 - 0.9)) / 0.9)
        olha = (14 + 10 * math.sin((tt - t1) * 0.5)) * k
        return [(n, x, altura_chao(x, z), z, g + vira, dict(andar=None, extra={
            'cabeca': [('x', -12 * k), ('y', olha)], 'peito': [('x', 1.5 * math.sin((tt - t1) * 1.4) * k)],
            'bracoR': [('x', -30 * k), ('z', 6 * k)], 'antebracoR': [('x', -68 * k), ('y', 24 * k)], 'bracoL': [('x', -12 * k)], 'antebracoL': [('x', -36 * k), ('y', -30 * k)]}))]
    d = (tt - t2) * VEL[n]
    if d <= ESPERA_VAI.total:
        (x, z), g = ESPERA_VAI(d)
        return [(n, x, altura_chao(x, z), z, g, dict(andar=C[n].fase(d), passo=0.35 + 0.65 * suave(d / 0.5), bracos=0.8))]
    return []


def na_varanda(t, nome, sacada, janela, lado, C):
    """Sai à varanda, encosta-se à guarda e volta para dentro. lado: -1 à esquerda, 1 à direita."""
    a, b = janela
    tt = a + rel(t, a)
    if not (a <= tt <= b):
        return []
    x0, f = sacada
    ida = Percurso([(x0 + 0.5 * lado, 4.9), (x0, 6.3), (x0, 7.9), (x0 + 0.22 * lado, 8.42)], 0.5)
    v = VEL[nome]
    d1, d2 = (tt - a) * v, (b - tt) * v
    if d1 < ida.total:
        (x, z), g = ida(d1)
        k = suave((ida.total - d1) / 0.5)
        return [(nome, x, f * PP - (0.03 if z > 7.65 else 0), z, g, dict(andar=C[nome].fase(d1), passo=0.35 + 0.65 * k))]
    if d2 < ida.total:
        (x, z), g = ida(d2)
        return [(nome, x, f * PP - (0.03 if z > 7.65 else 0), z, g + 180, dict(andar=C[nome].fase(ida.total - d2), passo=0.35 + 0.65 * suave((ida.total - d2) / 0.5)))]
    (x, z), g = ida(ida.total)
    t1, t2 = a + ida.total / v, b - ida.total / v
    k = suave((tt - t1) / 0.8) * (1 - suave((tt - (t2 - 1.5)) / 0.7))
    vira = 180 * suave((tt - (t2 - 0.9)) / 0.9)
    olha = 24 * math.sin((tt - t1) * 0.9) * k
    return [(nome, x, f * PP - 0.03, z, g + vira, dict(andar=None, extra={
        'bacia': [('x', 7 * k)], 'peito': [('x', 8 * k)], 'cabeca': [('x', -6 * k), ('y', olha)], 'coxaL': [('x', -7 * k)], 'coxaR': [('x', -7 * k)],
        'bracoL': [('x', -46 * k), ('z', 8 * k)], 'bracoR': [('x', -46 * k), ('z', -8 * k)], 'antebracoL': [('x', -34 * k), ('y', -28 * k)], 'antebracoR': [('x', -34 * k), ('y', 28 * k)]}))]


def na_varanda_sempre(t, nome, sacada, lado, C):
    """À varanda o ciclo inteiro, encostado à guarda, com a porta fechada atrás. Periódico em 30 s: o ciclo fecha sem emenda."""
    x0, f = sacada
    w = 2 * math.pi / CICLO
    olha, peso = 20 * math.sin(3 * w * t), 0.5 + 0.5 * math.sin(2 * w * t + 1.0)
    return [(nome, x0 + 0.22 * lado, f * PP - 0.03, 8.42, 23 * lado, dict(andar=None, extra={
        'bacia': [('x', 7), ('z', 3 * peso - 1.5)], 'peito': [('x', 8)], 'cabeca': [('x', -6), ('y', olha)], 'coxaL': [('x', -7)], 'coxaR': [('x', -7)],
        'bracoL': [('x', -46), ('z', 8)], 'bracoR': [('x', -46), ('z', -8)], 'antebracoL': [('x', -34), ('y', -28)], 'antebracoR': [('x', -34), ('y', 28)]}))]


def conversa(t, C):
    """Duas pessoas à conversa no passeio, o ciclo inteiro, de frente uma para a outra. Só gestos periódicos em 30 s."""
    w = 2 * math.pi / CICLO
    r = []
    for n, x, z, g, fase in CONVERSA:
        s1, s2, s3 = math.sin(3 * w * t + fase), math.sin(5 * w * t + 2 * fase), math.sin(2 * w * t + fase)
        gesto = max(0.0, s2)                              # de vez em quando a mão sobe
        r.append((n, x, altura_chao(x, z), z, g + 5 * s3, dict(andar=None, extra={
            'cabeca': [('x', -3 + 4 * s1), ('y', 7 * s3)], 'peito': [('x', 1.5 * s1)],
            'bracoR': [('x', -12 - 30 * gesto), ('z', -6)], 'antebracoR': [('x', -30 - 50 * gesto), ('y', 18 * gesto)],
            'bracoL': [('x', -8), ('z', 4)], 'antebracoL': [('x', -28), ('y', -20)]})))
    return r


def quem(t, C):
    """Pessoas em cena no instante t: (nome, x, y do chão, z, rumo, argumentos da pose), e o ângulo de cada porta."""
    r = []
    d = rel(t, T_SAI) * VEL['pai']
    if 0 <= d <= SAI.total:                              # adulto e criança de mão dada
        (x, z), g = SAI(d)
        a = math.radians(g)
        junto = 1 - 0.62 * suave((8.9 - z) / 1.0) if x < 1.2 else 1.0        # na porta passam mais juntos, a criança meio passo à frente
        for n, lado, frente, extra in (('pai', -0.25, -0.30 * (1 - junto), {'bracoL': [('z', -3)]}), ('filha', 0.27, 0.32 * (1 - junto), {'bracoR': [('x', -10), ('z', -46)], 'antebracoR': [('z', -30)]})):
            px, pz = x + math.cos(a) * lado * junto + math.sin(a) * frente, z - math.sin(a) * lado * junto + math.cos(a) * frente
            r.append((n, px, altura_chao(px, pz), pz, g, dict(andar=C[n].fase(d), bracos=0.7, extra=extra)))
    dm = d - ATRAS                                       # a mãe, um passo atrás, pelo mesmo percurso
    if 0 <= dm <= SAI.total:
        (x, z), g = SAI(dm)
        r.append(('mae', x, altura_chao(x, z), z, g, dict(andar=C['mae'].fase(dm), bracos=0.75)))
    d = rel(t, T_CHEGA) * VEL['chega']
    if 0 <= d <= CHEGA.total:
        (x, z), g = CHEGA(d)
        r.append(('chega', x, altura_chao(x, z), z, g, dict(andar=C['chega'].fase(d), bracos=0.75)))
    for n, P, t0 in VIAGENS:
        d = rel(t, t0) * VEL[n]
        if 0 <= d <= P.total:
            (x, z), g = P(d)
            r.append((n, x, altura_chao(x, z), z, g, dict(andar=C[n].fase(d))))
    r += espera(t, C)
    for n, sacada, janela, lado in VARANDAS:
        r += na_varanda(t, n, sacada, janela, lado, C)
    r += na_varanda_sempre(t, 'varanda3', SACADA3, 1, C)
    r += conversa(t, C)
    for n, q, f, xa, xb, z in DENTRO:
        d = rel(t, q) * VEL[n]
        if 0 <= d <= abs(xb - xa):
            r.append((n, xa + math.copysign(d, xb - xa), f * PP, z, 90 if xb > xa else -90, dict(andar=C[n].fase(d), passo=0.85, bracos=0.7)))
    # portas: a da rua abre à passagem de cada pessoa; cada sacada quando a pessoa sai e quando volta
    passagens = [(T_SAI + 3.6 / VEL['pai'], 1.3), (T_CHEGA + (CHEGA.total - 5.4) / VEL['chega'], 1.5)]
    passagens += [(t0 + (3.6 if P is SAI else P.total - 5.4) / VEL[n], 1.3 if P is SAI else 1.5) for n, P, t0 in VIAGENS]   # a porta fica a 3,6 m do início de SAI e a 5,4 m do fim das chegadas
    portas = {'rua': max(folha(t, tp - 0.9, tp + dur) for tp, dur in passagens)}
    for n, sacada, (a, b), lado in VARANDAS:
        portas[n] = folha(t, a + 0.9, b - 0.9, 86)
    return r, portas


# ---------------------------------------------------------------- cena e traçado

_ESTILOS = {}


def estilo(nome):
    """Marcha medida (captura de movimento da CMU), uma por pessoa, partilhada entre corpos."""
    if nome not in _ESTILOS:
        import json
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ciclos.json')) as f:
            _ESTILOS[nome] = G.Estilo(json.load(f)[nome])
    return _ESTILOS[nome]


def corpos(so=None):
    C = {}
    for n, e in ELENCO.items():
        if so is None or n in so:
            C[n] = G.Pessoa(*e['corpo'], estilo=estilo(e['estilo']))
            C[n].passada()
    return C


def no_sitio(P, x, y, z, rumo, kw):
    v = P.pose(**kw)
    a = math.radians(rumo)
    c, s = math.cos(a), math.sin(a)
    return np.stack([v[:, 0] * c + v[:, 2] * s + x, v[:, 1] + y, -v[:, 0] * s + v[:, 2] * c + z], -1)


def saco(P, v, rumo):
    """Saco de compras na mão direita, sempre a prumo."""
    m = v[P.maoR].mean(0)
    a = math.radians(rumo)
    f, l = np.array((math.sin(a), 0, math.cos(a))), np.array((math.cos(a), 0, -math.sin(a)))
    q = []
    for y, e, w in ((-0.10, 0.15, 0.055), (-0.44, 0.16, 0.075)):
        q += [m + np.array((0, y, 0)) + f * e * i + l * w * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in (-1, 1):                                    # asas
        for d in (-0.008, 0.008):
            q += [m + np.array((0, -0.10, 0)) + f * (0.09 * i + d), m + np.array((0, 0.0, 0)) + f * (0.03 * i + d)]
    F = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (8, 9, 11, 10), (12, 13, 15, 14)]
    return np.array(q), F


class Cena:
    def __init__(s, vista, amostras, fios):
        v = dict(K.VISTAS[vista], bosque=False)
        s.vista, s.v = vista, v
        s.res = (2880, 1620) if vista == 'larga' else (1620, 2880)
        s.B, s.bpy, s.s, s.cam, s.ed = K.cena(v, s.res, amostras, fios, 0.0, True)
        B, bpy, sc = s.B, s.bpy, s.s
        s.T = K.tamanho(s.res)
        sc.render.use_persistent_data = True
        sc.cycles.use_adaptive_sampling = False
        sc.cycles.use_denoising = False
        vl = sc.view_layers[0]
        vl.cycles.denoising_store_passes = True
        a = vl.aovs.add()
        a.name, a.type = 'gente', 'VALUE'
        im = sc.render.image_settings
        im.media_type = 'MULTI_LAYER_IMAGE'
        im.file_format, im.color_mode, im.color_depth, im.exr_codec = 'OPEN_EXR_MULTILAYER', 'RGBA', '16', 'NONE'
        sc.render.film_transparent = True
        sc.render.use_border = sc.render.use_crop_to_border = True
        s.C = corpos()
        s.obj = {}
        for n, e in ELENCO.items():
            me = bpy.data.meshes.new('gente-' + n)
            P = s.C[n]
            P.maoR = np.flatnonzero(P.W[:, G.OSSOS.index('maoR')] > 0.8)
            me.from_pydata(np.zeros((len(P.v), 3)).tolist(), [], P.f)
            for k, (parte, rug) in enumerate((('pele', 0.6), ('calcas', 0.9), ('casaco', 0.9), ('sapatos', 0.5), ('cabelo', 0.55))):
                m = B._simples('gente-%s-%s' % (n, parte), e['cores'][k], rug)
                s._marca(m)
                me.materials.append(m)
            me.polygons.foreach_set('material_index', P.m.astype('i4'))
            me.polygons.foreach_set('use_smooth', np.ones(len(P.f), bool))
            o = bpy.data.objects.new('gente-' + n, me)
            sc.collection.objects.link(o)
            o.hide_render = True
            s.obj[n] = o
        q, F = saco(s.C['chega'], s.C['chega'].pose(0.0), 0)
        me = bpy.data.meshes.new('saco')
        me.from_pydata(q.tolist(), [], F)
        m = B._simples('gente-saco', (0.62, 0.50, 0.34), 0.85)
        s._marca(m)
        me.materials.append(m)
        s.obj['saco'] = o = bpy.data.objects.new('saco', me)
        sc.collection.objects.link(o)
        o.hide_render = True
        s.portas = {'rua': s._porta('porta-entrada')}
        for n, sacada, _, _ in VARANDAS:
            s.portas[n] = s._porta_em(sacada)

    def _marca(s, m):
        """Os materiais das pessoas escrevem na passagem 'gente': é o recorte da figura, com os bordos lisos."""
        t = m.node_tree
        n = t.nodes.new('ShaderNodeOutputAOV')
        n.aov_name = 'gente'
        n.inputs['Value'].default_value = 1.0

    def _porta_em(s, onde):
        x, f = onde
        from mathutils import Vector
        s.bpy.context.view_layer.update()
        alvo = Vector(s.B.P(x, f * PP + 1.3, 7.48))
        q = [o for o in s.bpy.data.objects if o.type == 'MESH' and o.data.name.startswith('vao')]
        o = min(q, key=lambda o: (o.matrix_world.translation - alvo).length)
        print('porta da sacada:', o.name, tuple(round(c, 2) for c in o.matrix_world.translation), flush=True)
        return s._porta(o.name)

    def _porta(s, nome):
        """Separa a folha do aro, para poder abrir. A dobradiça fica do lado contrário ao puxador."""
        bpy = s.bpy
        o = bpy.data.objects.get(nome) or next(q for q in bpy.data.objects if q.name.startswith(nome))
        me = o.data
        v = np.array([c.co for c in me.vertices])
        a, h = np.abs(v[:, 0]).max(), v[:, 2].max()
        tudo = [(list(p.vertices), p.material_index, p.use_smooth) for p in me.polygons]
        e = 0.0225
        dentro = lambda f: all(abs(v[i][0]) < a - e for i in f) and not all(v[i][2] < -h + 0.013 for i in f)
        print('porta', o.name, 'meia largura %.3f, meia altura %.3f' % (a, h), 'eixos', v.min(0).round(3), v.max(0).round(3), flush=True)
        r = []
        for parte, cond in (('aro', lambda f: not dentro(f)), ('folha', dentro)):
            fs = [t for t in tudo if cond(t[0])]
            u, inv = np.unique(np.concatenate([t[0] for t in fs]), return_inverse=True)
            m2, c, F = bpy.data.meshes.new(nome + '-' + parte), 0, []
            for t in fs:
                F.append([int(k) for k in inv[c:c + len(t[0])]])
                c += len(t[0])
            m2.from_pydata(v[u].tolist(), [], F)
            for m in me.materials:
                m2.materials.append(m)
            m2.polygons.foreach_set('material_index', np.array([t[1] for t in fs], 'i4'))
            m2.polygons.foreach_set('use_smooth', np.array([t[2] for t in fs], bool))
            q = bpy.data.objects.new(nome + '-' + parte, m2)
            s.s.collection.objects.link(q)
            q.matrix_world = o.matrix_world.copy()
            r.append(q)
        o.hide_render = True
        return r[1], o.matrix_world.copy(), (-(a - e), 0.0, 0.0)

    def abre(s, p, g):
        from mathutils import Matrix, Vector
        folha, m, e = p
        e = Vector(e)
        folha.matrix_world = m @ Matrix.Translation(e) @ Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Translation(-e)

    def arruma(s, t):
        """Põe a cena no instante t. Devolve a caixa, em píxeis do quadro, que é preciso traçar (ou None)."""
        ps, portas = quem(t, s.C)
        cx = []
        for o in s.obj.values():
            o.hide_render = True
        for n, x, y, z, g, kw in ps:
            v = no_sitio(s.C[n], x, y, z, g, kw)
            s._poe(s.obj[n], v)
            b = s.caixa(v)
            if n == 'chega':
                q, _ = saco(s.C[n], v, g)
                s._poe(s.obj['saco'], q)
            fora = z > 8.8
            alt = b[3] - b[1]
            cx.append((b[0] - (16 + 0.10 * alt), b[1] - 14, b[2] + (16 + 0.10 * alt), b[3] + (0.55 * alt if fora else 16)))
        for k, g in portas.items():
            s.abre(s.portas[k], g)
            if g > 0.05:
                x, f = (PORTA[0], 0) if k == 'rua' else dict((n, sc) for n, sc, _, _ in VARANDAS)[k]
                q = np.array([(x + dx, f * PP + dy, dz) for dx in (-0.75, 0.75) for dy in (-0.05, 2.7) for dz in ((7.6, 9.8) if k == 'rua' and dy < 0 else (7.6,))])
                b = s.caixa(q)
                cx.append((b[0] - 14, b[1] - 10, b[2] + 14, b[3] + 14))
        W, H = s.T
        cx = [(max(0, math.floor(a)), max(0, math.floor(b)), min(W, math.ceil(c)), min(H, math.ceil(d))) for a, b, c, d in cx]
        return [c for c in cx if c[2] - c[0] > 8 and c[3] - c[1] > 8]

    def _poe(s, o, v):
        o.hide_render = False
        o.data.vertices.foreach_set('co', np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1).astype('f4').ravel())
        o.data.update()

    def caixa(s, q):
        u = s.cam(q) * np.array(s.T)
        return (*u.min(0), *u.max(0))

    def traca(s, c, p):
        """Traça a caixa c e devolve os grupos de luz sem grão, e o recorte das pessoas."""
        import interiores as I
        W, H = s.T
        r = s.s.render
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (c[0] + 0.25) / W, (c[2] + 0.25) / W, (H - c[3] + 0.25) / H, (H - c[1] + 0.25) / H      # a meio do píxel, para nunca arredondar ao lado
        r.filepath = p
        s.bpy.ops.render.render(write_still=True)
        f = K._canais(p)
        if not hasattr(s, 'dn'):
            s.dn = I.Oidn(s.fios if hasattr(s, 'fios') else 4)
        dn = s.dn
        A, N_ = np.clip(dn(f('Denoising Albedo'), nome=b'albedo'), 0, 1), dn(f('Denoising Normal', 'XYZ'), nome=b'normal')
        g, resto = {}, f('Combined')
        for q in K.GRUPOS[1:]:
            x = f('Combined_' + q)
            resto = resto - x
            if x.max() > 1e-4:
                g[q] = dn(np.minimum(x, 60), A, N_, True)
        g['ceu'] = dn(np.maximum(resto, 0), A, N_, True)
        try:
            al = f('gente', 'V')
        except KeyError:
            al = f('gente', 'X')
        os.remove(p)
        return g, np.clip(al[..., 0], 0, 1)


def junta_caixas(cs):
    """Caixas que se tocam passam a uma só."""
    cs = [list(c) for c in cs]
    i = 0
    while i < len(cs):
        for j in range(i + 1, len(cs)):
            a, b = cs[i], cs[j]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                cs[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                del cs[j]
                i = -1
                break
        i += 1
    return [tuple(c) for c in cs]


SO_PESSOAS = 0.004                                       # abaixo disto a diferença é grão


def tracar(a):
    c = Cena(a.vista, a.amostras, a.fios)
    c.fios = a.fios
    i0, i1 = map(int, a.imagens.split('-'))
    os.makedirs(a.saida, exist_ok=True)
    W, H = c.T
    # a mesma cena sem ninguém, só nas zonas por onde se passa
    todas = junta_caixas([q for i in range(N) for q in c.arruma(i / IPS)])
    for o in c.obj.values():
        o.hide_render = True
    for p in c.portas.values():
        c.abre(p, 0)
    zero = {}
    for k, q in enumerate(todas):
        f = os.path.join(a.saida, 'vazio-%d.npz' % k)
        if not os.path.exists(f):
            t0 = time.time()
            g, _ = c.traca(q, os.path.join(a.saida, 'v%d.exr' % k))
            np.savez(f + '.parte.npz', caixa=np.array(q), **{n: x.astype('f2') for n, x in g.items()})
            os.replace(f + '.parte.npz', f)
            print('vazio', k, q, '%.1f s' % (time.time() - t0), flush=True)
        z = np.load(f)
        assert tuple(z['caixa']) == tuple(q), 'o percurso mudou: apagar vazio-*.npz'
        zero[q] = {n: z[n].astype('f4') for n in z.files if n != 'caixa'}
    for i in range(i0, i1 + 1, a.passo):
        f = os.path.join(a.saida, 'i%04d.npz' % i)
        if os.path.exists(f):
            continue
        t0 = time.time()
        fora = {}
        for k, q in enumerate(junta_caixas(c.arruma(i / IPS))):
            g, al = c.traca(q, os.path.join(a.saida, 't%d-%d.exr' % (i, k)))
            v = next(w for w in todas if w[0] <= q[0] and w[1] <= q[1] and w[2] >= q[2] and w[3] >= q[3])
            fora['caixa%d' % k], fora['alfa%d' % k] = np.array(q), al.astype('f2')
            for n in set(g) | set(zero[v]):
                b = zero[v].get(n)
                b = np.zeros((*al.shape, 3), 'f4') if b is None else b[q[1] - v[1]:q[3] - v[1], q[0] - v[0]:q[2] - v[0]]
                x = g.get(n, np.zeros((*al.shape, 3), 'f4'))
                d = x - b
                if np.abs(d).max() > SO_PESSOAS:
                    fora['d%d-%s' % (k, n)] = d.astype('f2')
                    fora['p%d-%s' % (k, n)] = (x * (al[..., None] > 0)).astype('f2')
        np.savez(f + '.parte.npz', **fora)
        os.replace(f + '.parte.npz', f)
        print('imagem %d  %s  %.1f s' % (i, [tuple(int(x) for x in fora[k]) for k in fora if k.startswith('caixa')], time.time() - t0), flush=True)


# ---------------------------------------------------------------- composição

def orla(h, w, r):
    """1 no meio do recorte e 0 nos bordos, com passagem suave de r píxeis."""
    f = lambda n: np.clip(np.minimum(np.arange(n) + 0.5, n - np.arange(n) - 0.5) / r, 0, 1)
    a = np.minimum(f(h)[:, None], f(w)[None])
    return (a * a * (3 - 2 * a)).astype('f4')


class Compositor:
    def __init__(s, a):
        import bpy
        K.reveladora(bpy)
        p = os.path.join(a.saida, a.vista)
        s.L = K.Luzes(p, a.vista)
        s.ch, s.a = s.L.ch, a
        s.f = {q: 1 + s.ch * (K.CHAO[a.vista][0] - 1) for q in ('casa',)}
        z = np.load(p + '.npz')
        lo = z['longe'].astype('f4')[..., None] if 'longe' in z.files else 0
        s.fceu = (1 + s.ch * (np.array(K.CEU_CHAO, 'f4') - 1)) * (1 + lo * (np.array(K.CEU_LONGE, 'f4') - 1))
        s.R = K.Revelador(bpy, os.path.join(a.tracado, 'rev-%s-%d.png' % (a.vista, os.getpid())))
        s.halo, K.HALO = K.HALO, 0
        s.T = s.ch.shape[1], s.ch.shape[0]

    def dobra(s, x, ch):
        L, a = s.L.L, s.L.joelho
        lum = x @ L
        k = np.where(lum > a, (a + (lum - a) / (1 + (lum - a) / a)) / np.maximum(lum, 1e-6), 1)[..., None]
        return x * (1 + ch * (k - 1))

    def linear(s, i):
        """Imagem i em luz linear, antes do brilho da objetiva, e as caixas que mudaram."""
        w = pesos(i / IPS)
        base = s.L(w)                                    # já com a dobra do chão
        f = os.path.join(s.a.tracado, 'i%04d.npz' % i)
        cs = []
        if os.path.exists(f):
            z = np.load(f)
            if z.files:
                base = base.copy()
            for k in range(sum(n.startswith('caixa') for n in z.files)):
                x0, y0, x1, y1 = q = [int(c) for c in z['caixa%d' % k]]
                al = z['alfa%d' % k].astype('f4')[..., None]
                h, l = al.shape[:2]
                ch = s.ch[y0:y1, x0:x1]
                soma, pess = np.zeros((h, l, 3), 'f4'), np.zeros((h, l, 3), 'f4')
                for n in z.files:
                    if n.startswith('d%d-' % k):
                        g = n.split('-', 1)[1]
                        wg = np.asarray(w.get(g, 0.0), 'f4') * np.ones(3, 'f4')
                        fc = s.fceu[y0:y1, x0:x1] if g == 'ceu' else s.f['casa'][y0:y1, x0:x1]
                        soma += z[n].astype('f4') * wg * fc
                        pess += z['p%d-%s' % (k, g)].astype('f4') * wg
                m = orla(h, l, 12)[..., None]
                chao = np.maximum(s.L.soma[y0:y1, x0:x1] + soma * m, 0)
                base[y0:y1, x0:x1] = s.dobra(chao, ch) * (1 - al) + pess * al
                cs.append(tuple(q))
        return base, cs

    def revela(s, x):
        """Brilho da objetiva e revelação. x tem lados múltiplos de 4."""
        from PIL import Image
        import interiores as I
        h, w = x.shape[:2]
        b = x * np.clip((x @ s.L.L - 0.8) / 0.8, 0, 1)[..., None]
        b = b.reshape(h // 4, 4, w // 4, 4, 3).mean((1, 3))
        def borra(q, r):
            for _ in range(3):
                q = I._media_caixa(q, r)
            return q
        W = s.T[0]
        g = 0.6 * borra(b, max(1, round(W * 0.00055))) + 0.4 * borra(b, max(1, round(W * 0.0025)))
        return s.R(x + s.halo * np.stack([np.asarray(Image.fromarray(g[..., c].astype('f4')).resize((w, h), Image.BILINEAR)) for c in range(3)], -1))


def compor(a):
    c = Compositor(a)
    W, H = c.T
    res = tuple(map(int, a.res.split('x')))
    v = K.VISTAS[a.vista]
    mold = K.moldura(v, (W, H), 1.0)
    rng = np.random.default_rng(9)
    grao = K.grao(rng, res[1], res[0], a.grao)           # o mesmo grão em todas as imagens: não ferve e o ciclo não tem emenda
    A = lambda n: -(-n // 4) * 4
    HH, WW = A(H), A(W)
    enche = lambda x: np.pad(x, ((0, HH - H), (0, WW - W), (0, 0)), 'edge')
    rev = luz_antes = saida = None
    sujas = []
    t0 = time.time()
    i0, i1 = map(int, a.imagens.split('-'))
    f = max(1, round(W * 0.0025)) * 3 * 4 + 12           # até onde chega o brilho da objetiva
    for i in range(i0, i1 + 1, a.passo):
        x, cs = c.linear(i)
        w = {k: tuple(np.round(np.asarray(q, float) * np.ones(3), 6)) for k, q in pesos(i / IPS).items()}
        muda = []
        if rev is None or w != luz_antes:
            muda = [(0, 0, WW, HH)]
        else:
            muda = junta_caixas([(max(0, q[0] - f) // 4 * 4, max(0, q[1] - f) // 4 * 4, min(WW, A(q[2] + f)), min(HH, A(q[3] + f))) for q in cs + sujas])
        if muda:
            X = enche(x)
            if muda[0] == (0, 0, WW, HH):
                rev = c.revela(X)
            else:
                rev = rev.copy()
                for q in muda:
                    e = [max(0, q[0] - f - f % 4 // 4 * 4), max(0, q[1] - f), min(WW, q[2] + f), min(HH, q[3] + f)]
                    e = [e[0] // 4 * 4, e[1] // 4 * 4, A(e[2]), A(e[3])]
                    y = c.revela(X[e[1]:e[3], e[0]:e[2]])
                    rev[q[1]:q[3], q[0]:q[2]] = y[q[1] - e[1]:q[3] - e[1], q[0] - e[0]:q[2] - e[0]]
            saida = np.clip(K.recorta(rev[:H, :W], res, mold) + grao, 0, 1)
        luz_antes, sujas = w, cs
        if a.fluxo:
            a.fluxo.write((saida * 65535 + 0.5).astype('<u2').tobytes())
        if a.ver:
            from PIL import Image
            Image.fromarray((saida * 255 + 0.5).astype('u1')).save(os.path.join(a.ver, 'v%04d.png' % i))
        if i % 24 == 0:
            print('compor %d  %.0f s' % (i, time.time() - t0), file=sys.stderr, flush=True)
    if a.fluxo:
        a.fluxo.close()


def lista(a):
    C = corpos()
    cam = K.Camara(K.VISTAS[a.vista], (2880, 1620) if a.vista == 'larga' else (1620, 2880), K.MARGEM)
    print('percursos: sai %.1f m, chega %.1f m' % (SAI.total, CHEGA.total))
    for i in range(0, N, 12):
        ps, d = quem(i / IPS, C)
        print('%5.1f s' % (i / IPS), ' '.join('%s(%.1f %.1f %.0f° u=%.2f)' % (n, x, z, g, cam(np.array([x, y, z]))[0]) for n, x, y, z, g, _ in ps), ' '.join('%s %.0f°' % q for q in d.items() if q[1] > 0.1))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('que', choices=['lista', 'tracar', 'compor'])
    p.add_argument('--vista', default='larga')
    p.add_argument('--saida')
    p.add_argument('--tracado')
    p.add_argument('--imagens', default='0-%d' % (N - 1))
    p.add_argument('--passo', type=int, default=1)
    p.add_argument('--amostras', type=int, default=64)
    p.add_argument('--fios', type=int, default=4)
    p.add_argument('--res', default='1920x1080')
    p.add_argument('--grao', type=float, default=2.4)
    p.add_argument('--ver', help='grava também as imagens nesta pasta')
    p.add_argument('--fluxo', action='store_true')
    a = p.parse_args()
    if a.que == 'compor' and a.fluxo:
        a.fluxo = os.fdopen(os.dup(1), 'wb')
        os.dup2(2, 1)
    {'lista': lista, 'tracar': tracar, 'compor': compor}[a.que](a)
