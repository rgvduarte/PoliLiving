"""Leitor de BVH mínimo: hierarquia, offsets, canais e ângulos por imagem. Só numpy."""
import numpy as np, math

def ler(caminho):
    toks = open(caminho).read().split()
    i = 0; juntas = []; pilha = []
    def prox():
        nonlocal i; i += 1; return toks[i - 1]
    while True:
        t = prox()
        if t in ('ROOT', 'JOINT'):
            j = {'nome': prox(), 'pai': pilha[-1] if pilha else None, 'off': None, 'canais': [], 'fim': None}
            juntas.append(j); pilha.append(len(juntas) - 1)
        elif t == 'End':
            prox(); prox()  # Site {
            prox(); fim = [float(prox()) for _ in range(3)]
            juntas[pilha[-1]]['fim'] = np.array(fim); prox()  # }
        elif t == 'OFFSET':
            juntas[pilha[-1]]['off'] = np.array([float(prox()) for _ in range(3)])
        elif t == 'CHANNELS':
            n = int(prox()); juntas[pilha[-1]]['canais'] = [prox() for _ in range(n)]
        elif t == '}':
            pilha.pop()
        elif t == 'MOTION':
            break
    assert prox() == 'Frames:'; n = int(prox()); prox(); prox(); dt = float(prox())
    dados = np.array([float(x) for x in toks[i:]], float)
    nc = sum(len(j['canais']) for j in juntas)
    dados = dados[:n * nc].reshape(n, nc)
    return juntas, dados, dt

def _rot(eixo, g):
    a = math.radians(g); c, s = math.cos(a), math.sin(a)
    return np.array({'X': ((1, 0, 0), (0, c, -s), (0, s, c)), 'Y': ((c, 0, s), (0, 1, 0), (-s, 0, c)), 'Z': ((c, -s, 0), (s, c, 0), (0, 0, 1))}[eixo], float)

def posicoes(juntas, linha):
    """Posição mundial de cada junta (e dos End Site) numa imagem."""
    out = {}; k = 0; R = {}; T = {}
    for n, j in enumerate(juntas):
        vals = linha[k:k + len(j['canais'])]; k += len(j['canais'])
        p = np.zeros(3); r = np.eye(3)
        for c, v in zip(j['canais'], vals):
            if c.endswith('position'): p['XYZ'.index(c[0])] = v
            else: r = r @ _rot(c[0], v)
        if j['pai'] is None:
            T[n] = j['off'] + p; R[n] = r
        else:
            T[n] = T[j['pai']] + R[j['pai']] @ (j['off'] + p); R[n] = R[j['pai']] @ r
        out[j['nome']] = T[n]
        if j['fim'] is not None:
            out[j['nome'] + '_fim'] = T[n] + R[n] @ j['fim']
    return out, R

def locais(juntas, linha):
    """Rotação local (matriz) de cada junta numa imagem, pelo nome."""
    out = {}; k = 0
    for j in juntas:
        vals = linha[k:k + len(j['canais'])]; k += len(j['canais'])
        r = np.eye(3)
        for c, v in zip(j['canais'], vals):
            if c.endswith('rotation'): r = r @ _rot(c[0], v)
        out[j['nome']] = r
    return out
