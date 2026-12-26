"""Pessoas da capa: corpo e esqueleto do MakeHuman (CC0), roupa simples feita sobre o corpo e passo calculado.
As marchas medidas (Estilo) vêm da base de captura de movimento da CMU (mocap.cs.cmu.edu, uso livre; ver marcha.py e ciclos.json).

Pessoa(...).pose(andar=fase, ...) devolve os vértices em metros, com a pessoa virada para +z, os pés no chão (y = 0) e a bacia em x = z = 0.
Só numpy. O passo segue as curvas correntes da anca, do joelho e do tornozelo ao longo de um ciclo.
"""
import gzip, json, math, os, re
import numpy as np

DADOS = os.environ.get('POLI_CORPO', '/home/user/makehumancommunity/mpfb2/src/mpfb/data')
_base = None


def _le():
    global _base
    if _base is None:
        v, g, k = [], {}, None
        for l in open(DADOS + '/3dobjs/base.obj'):
            if l.startswith('v '):
                v.append([float(x) for x in l.split()[1:4]])
            elif l.startswith('g '):
                k = l[2:].strip()
            elif l.startswith('f '):
                g.setdefault(k, []).append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
        w = json.load(open(DADOS + '/rigs/standard/weights.default.json'))['weights']
        _base = np.array(v), g, w
    return _base


def _alvo(nome, n):
    d = np.zeros((n, 3))
    for l in gzip.open(DADOS + '/targets/macrodetails/' + nome + '.target.gz', 'rt'):
        if l.strip() and l[0] != '#':
            i, x, y, z = l.split()
            d[int(i)] += (float(x), float(y), float(z))
    return d


OSSOS = ['bacia', 'tronco', 'peito', 'cabeca'] + [o + s for s in 'LR' for o in ('ombro', 'braco', 'antebraco', 'mao', 'coxa', 'perna', 'pe')]
PAI = {'bacia': None, 'tronco': 'bacia', 'peito': 'tronco', 'cabeca': 'peito', **{o + s: p if p == 'peito' or p == 'bacia' else p + s for s in 'LR'
       for o, p in (('ombro', 'peito'), ('braco', 'ombro'), ('antebraco', 'braco'), ('mao', 'antebraco'), ('coxa', 'bacia'), ('perna', 'coxa'), ('pe', 'perna'))}}
JUNTA = {'bacia': 'pelvis', 'tronco': 'spine-4', 'peito': 'spine-2', 'cabeca': 'neck', 'ombro': 'clavicle', 'braco': 'shoulder', 'antebraco': 'elbow', 'mao': 'hand', 'coxa': 'upper-leg', 'perna': 'knee', 'pe': 'ankle'}


def _osso(n):
    s = n[-1] if n[-2:] in ('.L', '.R') else ''
    m = n[:-2] if s else n
    for p, o in (('upperleg', 'coxa'), ('lowerleg', 'perna'), ('foot|toe', 'pe'), ('upperarm', 'braco'), ('lowerarm', 'antebraco'), ('wrist|finger|metacarpal', 'mao'), ('clavicle|shoulder', 'ombro')):
        if re.match(p, m):
            return o + s
    if re.match('root|pelvis|spine05', m):
        return 'bacia'
    if re.match('spine0[34]', m):
        return 'tronco'
    if re.match('spine0[12]|breast', m):
        return 'peito'
    return 'cabeca'


def _roda(eixo, g):
    a = math.radians(g)
    c, s = math.cos(a), math.sin(a)
    return np.array({'x': ((1, 0, 0), (0, c, -s), (0, s, c)), 'y': ((c, 0, s), (0, 1, 0), (-s, 0, c)), 'z': ((c, -s, 0), (s, c, 0), (0, 0, 1))}[eixo], float)


def _curva(pontos):
    t, y = np.array(pontos, float).T
    t2 = np.concatenate([t - 1, t, t + 1])
    y2 = np.concatenate([y, y, y])
    q = np.linspace(0, 1, 200, endpoint=False)
    f = np.interp(q, t2, y2)
    k = np.fft.rfft(f)
    k[9:] = 0                                            # periódica e lisa
    f = np.fft.irfft(k, 200)
    return lambda u: float(np.interp((u % 1.0) * 200, np.arange(201), np.append(f, f[0])))


class Estilo:
    """Um ciclo de marcha medido (ver tools/obra/capa/marcha.py): curvas periódicas em graus, fase 0 quando o calcanhar esquerdo pousa.
    Convenções: flexão para a frente positiva (anca, ombro, tronco, cabeça, inclinação da bacia); joelho flexão positiva; tornozelo flexão plantar
    positiva; obliquidade da bacia positiva com a anca esquerda mais alta; rotação da bacia e do tronco positiva com o lado esquerdo à frente;
    inclinação lateral do tronco positiva para a esquerda; abdução do ombro positiva para fora; lateral em comprimentos de perna, para a esquerda."""

    def __init__(s, d, suavidade=12):
        s.d = d
        s.fase_direita = d.get('_fase_direita', 0.5)
        def periodica(y):
            y = np.asarray(y, float); k = np.fft.rfft(y); k[suavidade:] = 0
            f = np.fft.irfft(k, len(y))
            return lambda u: float(np.interp((u % 1.0) * len(f), np.arange(len(f) + 1), np.append(f, f[0])))
        def media(a, b, desl):
            """curva simétrica: média do lado esquerdo com o direito deslocado de meio ciclo"""
            a, b = np.asarray(a, float), np.asarray(b, float); n = len(a)
            return 0.5 * (a + np.roll(b, -int(round(desl * n))))
        s.anca = periodica(media(d['anca_rel'], d['ancaR_rel'], s.fase_direita))
        jo = media(d['joelho'], d['joelhoR'], s.fase_direita)
        jo = jo - max(jo.min() - 8.0, 0.0)                 # alguns esqueletos da captura andam de joelho um pouco dobrado
        s.joelho = periodica(jo)
        s.tornozelo = periodica(media(d['tornozelo'], d['tornozeloR'], s.fase_direita))
        s.ombro = periodica(media(d['ombro'], d['ombroR'], s.fase_direita))
        s.abducao = periodica(media(d['ombro_abd'], d['ombro_abdR'], s.fase_direita))
        s.cotovelo = periodica(media(d['cotovelo'], d['cotoveloR'], s.fase_direita))
        # bacia e tronco: anti-simétricos de meio em meio ciclo, mantidos como medidos (menos a média, que é postura)
        for k in ('bacia_incl', 'bacia_obl', 'bacia_rot', 'tronco_incl', 'tronco_lat', 'tronco_rot', 'cabeca_incl', 'cabeca_lat', 'lateral'):
            y = np.asarray(d[k], float)
            setattr(s, k, periodica(y - y.mean()))
            setattr(s, k + '_media', float(y.mean()))
        s.cadencia = d.get('_cadencia', 110.0)


def rodrigues(eixo, g):
    k = np.asarray(eixo, float); k = k / np.linalg.norm(k)
    a = math.radians(g); K = np.array(((0, -k[2], k[1]), (k[2], 0, -k[0]), (-k[1], k[0], 0)))
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


# fase 0: o calcanhar pousa; 0,60: o pé larga o chão. Graus, flexão positiva
ANCA = _curva([(0, 28), (.1, 24), (.2, 15), (.3, 5), (.4, -5), (.5, -11), (.6, -5), (.7, 10), (.8, 24), (.87, 30), (.94, 29)])
JOELHO = _curva([(0, 4), (.08, 14), (.15, 17), (.25, 11), (.35, 5), (.42, 5), (.5, 13), (.6, 38), (.7, 60), (.75, 60), (.85, 36), (.93, 10)])
TORNOZELO = _curva([(0, 1), (.07, -5), (.2, 3), (.35, 8), (.46, 10), (.55, -4), (.62, -17), (.7, -9), (.8, 0), (.9, 1)])


class Pessoa:
    """tipo: 'mulher', 'homem' ou 'crianca'. roupa: 'casaco' (até à anca), 'comprido' (sobretudo) ou 'camisola'. cabelo: 'curto', 'medio' ou 'comprido'."""

    def __init__(s, tipo, altura, roupa='casaco', cabelo='curto', saco=None, largo=1.0, estilo=None):
        s.estilo = estilo
        v, g, w = _le()
        n = len(v)
        v = v.copy()
        if tipo == 'crianca':
            v += _alvo('caucasian-female-child', n)
        else:
            q = 'female' if tipo == 'mulher' else 'male'
            v += 0.7 * _alvo('caucasian-%s-young' % q, n) + 0.3 * _alvo('african-%s-young' % q, n)
        e = altura / (v[:13380, 1].max() - v[:13380, 1].min())
        v = v * e
        # centro de cada articulação: o cubo de marca do modelo
        s.j = {}
        for o in OSSOS:
            l = o[-1] if o[-1] in 'LR' and o[:-1] in JUNTA else ''
            k = 'joint-' + (l.lower() + '-' if l else '') + JUNTA[o[:-1] if l else o]
            s.j[o] = v[np.unique(np.array(g[k]))].mean(0)
        s.perna = float(np.linalg.norm(s.j['coxaL'] - s.j['peL']))
        s.repouso = {}
        for l in 'LR':
            u, f = s.j['antebraco' + l] - s.j['braco' + l], s.j['mao' + l] - s.j['antebraco' + l]
            n_ = np.cross(f, u)                                     # rodar f por +teta em torno de n_ alinha-o com u
            teta = math.degrees(math.acos(np.clip(np.dot(u, f) / np.linalg.norm(u) / np.linalg.norm(f), -1, 1)))
            fora = math.degrees(math.atan2(abs(u[0]), -u[1]))     # braço aberto para o lado, em graus da vertical
            s.repouso[l] = (n_ / np.linalg.norm(n_), teta, fora)
        W = np.zeros((n, len(OSSOS)))
        for k, x in w.items():
            for i, p in x:
                if i < n:
                    W[int(i), OSSOS.index(_osso(k))] += p
        b, h = v[:13380], s.j
        cint, joel, torn = h['bacia'][1] + 0.05 * altura, h['pernaL'][1], h['peL'][1]
        dono = lambda f: W[f].sum(0)
        k = altura / 1.7
        # normais do corpo, para afastar a roupa da pele
        def normais(v, fs):
            N = np.zeros_like(v)
            for f in fs:
                a = np.cross(v[f[2]] - v[f[0]], v[f[3 % len(f)]] - v[f[1]])
                for i in f:
                    N[i] += a
            return N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
        V, F, M, P = [], [], [], []
        def junta(v, faces, mat, W):
            u, inv = np.unique(np.concatenate([np.array(f) for f in faces]), return_inverse=True)
            base, c = sum(len(x) for x in V), 0
            V.append(v[u]); P.append(W[u])
            for f in faces:
                F.append([base + int(x) for x in inv[c:c + len(f)]]); M.append(mat); c += len(f)
        qual = lambda f: OSSOS[int(np.argmax(dono(f)))]
        # pele: cabeça e mãos; sapatos: os pés
        junta(v, [f for f in g['body'] if qual(f) == 'cabeca' or qual(f)[:-1] == 'mao'], 0, W)
        N = normais(v, g['body'])
        sap = v + N * 0.010 * k
        sap[:, 1] = np.maximum(sap[:, 1], b[:, 1].min() - 0.012 * k)
        junta(sap, [f for f in g['body'] if qual(f)[:-1] == 'pe'], 3, W)
        t = g['helper-tights']
        N = normais(v, t)
        y = v[:, 1]
        perna = np.clip((cint - y) / (cint - torn), 0, 1)
        baixo = v + N * ((0.012 + 0.020 * largo * perna ** 1.3) * k)[:, None]
        cima = v + N * (0.022 * k * largo)
        # a meio da canela a calça cai direita
        junta(baixo, [f for f in t if qual(f)[:-1] in ('coxa', 'perna') or (qual(f) == 'bacia' and y[f].mean() < cint + 0.02)], 1, W)
        # pega no tronco e nos braços; a bainha do casaco passa a cintura
        bainha = cint - {'camisola': 0.04, 'casaco': 0.10, 'comprido': 0.235}[roupa] * altura
        sovaco = h['bracoL'][1] - 0.115 * altura
        def fora_casaco(f):
            q = qual(f)
            if roupa != 'camisola' and q in ('bacia', 'tronco', 'coxaL', 'coxaR') and y[f].mean() < sovaco:
                return False                             # daqui para baixo é o pano que cai
            return q in ('tronco', 'peito') or q[:-1] in ('ombro', 'braco', 'antebraco') or (q == 'bacia' or q[:-1] == 'coxa') and y[f].mean() > bainha
        folga = (0.024 + 0.030 * np.clip((cint + 0.10 * altura - y) / (0.30 * altura), 0, 1)) * k * largo
        junta(v + N * folga[:, None], [f for f in t if fora_casaco(f)], 2, W)
        if roupa == 'comprido':
            pass
        if roupa != 'camisola':
            vs, fs, ws = s._pano(v, W, np.unique(np.concatenate([np.array(f) for f in t])), cint, bainha, h, altura, k * largo)
            base = sum(len(x) for x in V)
            V.append(vs); P.append(ws); F += [[base + i for i in f] for f in fs]; M += [2] * len(fs)
        ca = g['helper-hair']
        N3 = normais(v, ca)
        topo = v[:13380, 1].max()
        lim = topo - {'curto': 0.075, 'medio': 0.15, 'comprido': 0.24}[cabelo] * altura
        junta(v + N3 * 0.006 * k, [f for f in ca if y[f].mean() > lim], 4, W)
        s.v, s.f, s.m, W = np.concatenate(V), F, np.array(M), np.concatenate(P)
        s.W = W / np.maximum(W.sum(1), 1e-9)[:, None]
        s.altura, s.pele = altura, None
        s.pes = {l: np.flatnonzero((s.W[:, OSSOS.index('pe' + l)] > 0.6)) for l in 'LR'}
        s.saco = saco
        s.chao0 = s.v[:, 1].min()
        s.ciclo = None

    def _pano(s, v, W, quais, cint, bainha, h, altura, k):
        """Casaco que cai do peito até à bainha: estica entre o peito e a anca e daí para baixo desce a direito, como um pano pesado."""
        braco = sum(W[:, OSSOS.index(o + l)] for o in ('ombro', 'braco', 'antebraco', 'mao') for l in 'LR')
        q = quais[braco[quais] < 0.25]
        p, NT, NY = v[q], 40, 18
        cima = h['bracoL'][1] - 0.095 * altura
        ys, th = np.linspace(cima, bainha, NY), np.linspace(0, 2 * np.pi, NT, endpoint=False)
        dirs = np.stack([np.cos(th), np.sin(th)], 1)
        cz = p[np.abs(p[:, 1] - cint) < 0.03 * altura][:, 2].mean()
        R = np.zeros((NY, NT))
        lados = np.linspace(0, 2 * np.pi, 180, endpoint=False)
        U = np.stack([np.cos(lados), np.sin(lados)], 1)
        for i, y in enumerate(ys):
            c = p[np.abs(p[:, 1] - y) < 0.022 * altura][:, [0, 2]] - (0, cz)
            apoio = (c @ U.T).max(0)                     # contorno sem reentrâncias
            cs = dirs @ U.T
            R[i] = np.where(cs > 0.05, apoio[None] / np.maximum(cs, 0.05), 9).min(1)
        # ao alto: nunca entra na cintura mais do que a linha entre o peito e a anca, e abaixo da anca não volta a fechar
        E = R.copy()
        for i in range(NY):
            for a in range(i + 1):
                for b in range(i, NY):
                    f = 0 if a == b else (i - a) / (b - a)
                    E[i] = np.maximum(E[i], (R[a] * (1 - f) + R[b] * f))
            E[i] = np.maximum(E[i], R[:i + 1].max(0))
        E = 0.35 * R + 0.65 * E if bainha > cint - 0.12 * altura else 0.2 * R + 0.8 * E
        for _ in range(2):
            E = (np.roll(E, 1, 1) + 2 * E + np.roll(E, -1, 1)) / 4
        u = np.linspace(0, 1, NY)[:, None]
        E = E + (0.024 + 0.022 * u) * k + 0.006 * k * u ** 2 * np.sin(5 * th + 0.7)[None]
        P3 = np.stack([E * np.cos(th), np.repeat(ys[:, None], NT, 1), cz + E * np.sin(th)], -1)
        n = NY * NT
        fs = [[i * NT + j, i * NT + (j + 1) % NT, (i + 1) * NT + (j + 1) % NT, (i + 1) * NT + j] for i in range(NY - 1) for j in range(NT)]
        w = np.zeros((n, len(OSSOS)))
        B = lambda o: OSSOS.index(o)
        for i, y in enumerate(ys):
            m = p[np.abs(p[:, 1] - max(y, cint)) < 0.03 * altura]
            med = W[q][np.abs(p[:, 1] - max(y, cint)) < 0.03 * altura].mean(0)
            med[B('coxaL')] = med[B('coxaR')] = 0
            med = med / max(med.sum(), 1e-9)
            d = np.clip((cint - y) / (0.16 * altura), 0, 1) * 0.96
            for j in range(NT):
                x = np.clip(P3[i, j, 0] / (0.09 * k) * 0.5 + 0.5, 0, 1)
                x = x * x * (3 - 2 * x)
                x = 0.5 + (x - 0.5) * 0.96
                esq = h['coxaL'][0] > 0
                w[i * NT + j] = med * (1 - d)
                w[i * NT + j, B('coxaL')] += d * (x if esq else 1 - x)
                w[i * NT + j, B('coxaR')] += d * (1 - x if esq else x)
        return P3.reshape(-1, 3), fs, w

    def _fk(s, r):
        """r: rotação local por osso. Devolve (R, t) por osso, com a bacia no sítio."""
        out = {}
        for o in OSSOS:
            R, j = r.get(o, np.eye(3)), s.j[o]
            if PAI[o]:
                Rp, tp = out[PAI[o]]
                out[o] = (Rp @ R, Rp @ j + tp - Rp @ R @ j)
            else:
                out[o] = (R, j - R @ j)
        return out

    def angulos(s, andar=None, passo=1.0, bracos=1.0, extra=None):
        """andar: fase do ciclo (0 a 1) ou None parado. passo: amplitude. extra: rotações a somar, por osso."""
        if s.estilo is not None and andar is not None:
            return s._angulos_medidos(andar, passo, bracos, extra)
        r = {}
        for l, sinal, d in (('L', 1, 0.0), ('R', -1, 0.5)):
            u = (andar or 0) + d
            a, jo, to = (ANCA(u) * passo, JOELHO(u) * (0.35 + 0.65 * passo), TORNOZELO(u) * passo) if andar is not None else (0, 2, 0)
            junta = _roda('z', -5.0 * sinal)             # os pés aproximam-se: o modelo está de pernas abertas
            r['coxa' + l] = _roda('x', -a) @ junta
            r['perna' + l] = _roda('x', jo)
            r['pe' + l] = _roda('z', 4.0 * sinal) @ _roda('x', -to)
            # o braço vai com a perna do outro lado
            b = -math.cos(2 * math.pi * (u - 0.03)) * 21 * passo * bracos if andar is not None else 0
            r['braco' + l] = _roda('x', -b) @ _roda('z', -34.0 * sinal)
            r['antebraco' + l] = _roda('x', 12 - max(b, 0) * 1.1) @ _roda('z', -4.0 * sinal)
            r['mao' + l] = _roda('z', -8.0 * sinal)
        if andar is not None:
            c = math.cos(2 * math.pi * (andar - 0.03))
            r['bacia'] = _roda('y', -4.5 * c * passo) @ _roda('x', 1.5)
            r['peito'] = _roda('y', 9.0 * c * passo) @ _roda('x', 2.0)
            r['cabeca'] = _roda('y', -4.5 * c * passo) @ _roda('x', -2.0)
        for o, q in (extra or {}).items():
            R = np.eye(3)
            for eixo, g in q:
                R = _roda(eixo, g) @ R
            r[o] = R @ r.get(o, np.eye(3))
        return r

    def _angulos_medidos(s, andar, passo, bracos, extra):
        E, r = s.estilo, {}
        parado = andar is None
        for l, sinal, d in (('L', 1, 0.0), ('R', -1, 0.5)):
            u = (andar or 0) + d
            n_, teta, fora = s.repouso[l]
            if parado:
                a, jo, to, om, ab, co = 2.0, 4.0, 0.0, 0.0, 6.0, 22.0
            else:
                a, jo, to = E.anca(u) * passo, E.joelho(u) * (0.4 + 0.6 * passo), -E.tornozelo(u) * passo
                om, ab, co = E.ombro(u) * bracos, max(E.abducao(u), 3.0), E.cotovelo(u)
            junta = _roda('z', -5.0 * sinal)
            r['coxa' + l] = _roda('x', -a) @ junta
            r['perna' + l] = _roda('x', jo)
            r['pe' + l] = _roda('z', 4.0 * sinal) @ _roda('x', -to)
            r['braco' + l] = _roda('x', -om) @ _roda('z', -(fora - ab) * sinal)
            r['antebraco' + l] = rodrigues(n_, teta - co)
            r['mao' + l] = _roda('z', -8.0 * sinal)
        if not parado:
            u = andar
            ti, tl, tr = E.tronco_incl(u), E.tronco_lat(u), E.tronco_rot(u) - E.bacia_rot(u)
            r['bacia'] = _roda('y', -E.bacia_rot(u)) @ _roda('z', E.bacia_obl(u)) @ _roda('x', E.bacia_incl(u) + 3.0)
            r['tronco'] = _roda('y', -0.5 * tr) @ _roda('z', -0.5 * tl) @ _roda('x', 0.5 * ti)
            r['peito'] = _roda('y', -0.5 * tr) @ _roda('z', -0.5 * tl) @ _roda('x', 0.5 * ti)
            r['cabeca'] = _roda('y', 0.7 * tr) @ _roda('z', 0.6 * tl) @ _roda('x', E.cabeca_incl(u) - ti - 1.0)
        else:
            r['bacia'] = _roda('x', 2.0); r['peito'] = _roda('x', 1.0); r['cabeca'] = _roda('x', -2.0)
        for o, q in (extra or {}).items():
            R = np.eye(3)
            for eixo, g in q:
                R = _roda(eixo, g) @ R
            r[o] = R @ r.get(o, np.eye(3))
        return r

    def pose(s, andar=None, passo=1.0, bracos=1.0, extra=None, altura_chao=True):
        T = s._fk(s.angulos(andar, passo, bracos, extra))
        R = np.stack([T[o][0] for o in OSSOS])
        t = np.stack([T[o][1] for o in OSSOS])
        x = np.einsum('ij,jkl,il->ik', s.W, R, s.v) + s.W @ t
        s.T = T
        if altura_chao:
            x[:, 1] -= min(x[s.pes['L'], 1].min(), x[s.pes['R'], 1].min())
        c = T['bacia'][0] @ s.j['bacia'] + T['bacia'][1]
        x[:, 0] -= c[0]
        x[:, 2] -= c[2]
        if s.estilo is not None and andar is not None:
            x[:, 0] += s.estilo.lateral(andar) * s.perna
        s.desl = np.array((c[0], 0, c[2]))
        return x

    def passada(s, passo=1.0):
        """Avanço da bacia ao longo do ciclo, com o pé de apoio parado no chão: função da fase (em metros) e comprimento de um ciclo."""
        n = 240
        z = {l: [] for l in 'LR'}
        for i in range(n + 1):
            x = s.pose(i / n, passo)
            for l in 'LR':
                p = x[s.pes[l]]
                z[l].append((p[:, 2].mean(), p[:, 1].min()))
        z = {l: np.array(q) for l, q in z.items()}
        d = np.zeros(n + 1)
        for i in range(n):
            pesos = [math.exp(-max(z[l][i, 1] + z[l][i + 1, 1], 0) / 2 / 0.006) for l in 'LR']
            passos = [z[l][i, 0] - z[l][i + 1, 0] for l in 'LR']
            d[i + 1] = d[i] + sum(p * q for p, q in zip(pesos, passos)) / max(sum(pesos), 1e-9)
        # metade medida, metade constante: sem solavancos
        ciclo = d[-1]
        liso = np.linspace(0, ciclo, n + 1)
        s.ciclo = ciclo
        s._av = 0.75 * d + 0.25 * liso
        return ciclo

    def fase(s, dist, passo=1.0):
        """Fase do ciclo ao fim de dist metros."""
        if s.ciclo is None:
            s.passada(passo)
        k = math.floor(dist / s.ciclo)
        return k + float(np.interp(dist - k * s.ciclo, s._av, np.linspace(0, 1, len(s._av))))
