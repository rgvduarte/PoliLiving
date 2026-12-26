"""Extrai de um BVH da CMU as curvas de um ciclo de marcha (fase 0 = calcanhar esquerdo pousa), em graus, no referencial do corpo.
Uso: marcha.py saida.json ficheiros.bvh..."""
import sys, json, math, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__file__)); import bvh

def unit(v): return v / (np.linalg.norm(v) + 1e-12)
def ang(u, v): return math.degrees(math.acos(np.clip(np.dot(unit(u), unit(v)), -1, 1)))
def sag(v, fwd, lat):
    """ângulo no plano sagital (positivo para a frente) de um vetor que aponta para baixo; e ângulo lateral"""
    up = np.array((0, 1, 0))
    return math.degrees(math.atan2(np.dot(v, fwd), -np.dot(v, up))), math.degrees(math.atan2(np.dot(v, lat), -np.dot(v, up)))

def analisa(caminho):
    J, M, dt = bvh.ler(caminho)
    n = len(M)
    P = [bvh.posicoes(J, M[i])[0] for i in range(n)]
    T = P[0]                                              # T-pose
    perna = np.linalg.norm(T['LeftUpLeg'] - T['LeftFoot'])
    altura = (T['Head_fim'][1] - min(T['LeftToeBase_fim'][1], T['LeftFoot'][1]))
    def corpo(p):
        lat = unit((p['LeftUpLeg'] - p['RightUpLeg']) * np.array((1, 0, 1)))
        fwd = unit(np.cross(lat, np.array((0, 1, 0))))
        return fwd, lat
    # direção de marcha global: deslocamento das ancas do fim para o princípio
    H = np.array([p['Hips'] for p in P]); m2 = max(int(0.4 / dt), 1)
    DM = np.array([unit((H[min(i + m2, n - 1)] - H[max(i - m2, 1)]) * np.array((1, 0, 1))) for i in range(n)])
    dmar = DM[n // 2]
    # orientação dos pés: apoio quando a velocidade do pé é baixa
    pe = {l: np.array([np.dot(P[i][l + 'Foot'] - P[i]['Hips'], DM[i]) for i in range(n)]) for l in ('Left', 'Right')}
    def toques(l):
        y = pe[l]; m = int(0.3 / dt); t = []
        for i in range(m, n - m):
            if y[i] >= y[i - m:i + m + 1].max() and y[i] > 0.15 * perna and (not t or i - t[-1] > 2 * m): t.append(i)
        return t
    hs = toques('Left'); hsR = toques('Right')
    ciclos = [(a, b) for a, b in zip(hs[:-1], hs[1:]) if 0.6 / dt < b - a < 1.8 / dt]
    if len(ciclos) < 1: return None
    K = 100; curvas = {}; esc = {}
    p0 = P[0]; fwd0, lat0 = corpo(p0); pv0 = unit(p0['LowerBack'] - p0['Hips']); tr0 = unit(p0['Neck'] - p0['Hips']); cb0 = unit(p0['Head_fim'] - p0['Neck1'])
    def jt(l):
        coxa = p0[l + 'Leg'] - p0[l + 'UpLeg']; perna_ = p0[l + 'Foot'] - p0[l + 'Leg']; pe_ = p0[l + 'ToeBase'] - p0[l + 'Foot']
        return 180 - ang(-coxa, perna_), ang(perna_, pe_) - 90
    refL, refR = jt('Left'), jt('Right')
    ref = dict(bacia=math.degrees(math.atan2(np.dot(pv0, fwd0), pv0[1])), tronco=math.degrees(math.atan2(np.dot(tr0, fwd0), tr0[1])), cabeca=math.degrees(math.atan2(np.dot(cb0, fwd0), cb0[1])))
    nomes = ['anca', 'joelho', 'tornozelo', 'ancaR', 'joelhoR', 'tornozeloR', 'bacia_incl', 'bacia_obl', 'bacia_rot', 'tronco_incl', 'tronco_lat', 'tronco_rot', 'ombro', 'ombro_abd', 'cotovelo', 'ombroR', 'ombro_abdR', 'cotoveloR', 'cabeca_incl', 'cabeca_lat', 'alt', 'lateral', 'ancaL_lat', 'ancaR_lat']
    for nm in nomes: curvas[nm] = []
    vels, cad, passadas, pesq = [], [], [], []
    for a, b in ciclos:
        linhas = {nm: [] for nm in nomes}
        for i in range(a, b + 1):
            p = P[i]; fwd, lat = corpo(p); dmar = DM[i]
            up = np.array((0, 1, 0))
            tr = unit(p['Neck'] - p['Hips'])
            def membro(l, s):
                coxa = p[l + 'Leg'] - p[l + 'UpLeg']; perna_ = p[l + 'Foot'] - p[l + 'Leg']; pe_ = p[l + 'ToeBase'] - p[l + 'Foot']
                hf, hl = sag(coxa, fwd, lat)
                return hf, 180 - ang(-coxa, perna_), ang(perna_, pe_) - 90, hl * s
            hf, kf, af, hl = membro('Left', 1); hfR, kfR, afR, hlR = membro('Right', -1)
            kf, af, kfR, afR = kf - refL[0], af - refL[1], kfR - refR[0], afR - refR[1]
            linhas['anca'].append(hf); linhas['joelho'].append(kf); linhas['tornozelo'].append(af)
            linhas['ancaR'].append(hfR); linhas['joelhoR'].append(kfR); linhas['tornozeloR'].append(afR)
            linhas['ancaL_lat'].append(hl); linhas['ancaR_lat'].append(hlR)
            # bacia: eixo lateral das ancas
            hl_ = p['LeftUpLeg'] - p['RightUpLeg']
            linhas['bacia_obl'].append(math.degrees(math.atan2(hl_[1], np.linalg.norm(hl_ * np.array((1, 0, 1))))))
            linhas['bacia_rot'].append(math.degrees(math.atan2(np.dot(lat, dmar), np.dot(lat, np.cross(up, dmar)))) )
            pv = unit(p['LowerBack'] - p['Hips']); linhas['bacia_incl'].append(math.degrees(math.atan2(np.dot(pv, fwd), pv[1])) - ref['bacia'])
            ti, tl = math.degrees(math.atan2(np.dot(tr, fwd), tr[1])), math.degrees(math.atan2(np.dot(tr, lat), tr[1]))
            linhas['tronco_incl'].append(ti - ref['tronco']); linhas['tronco_lat'].append(tl)
            om = p['LeftArm'] - p['RightArm']; linhas['tronco_rot'].append(math.degrees(math.atan2(np.dot(unit(om), fwd), np.dot(unit(om), lat))))
            for l, suf, s in (('Left', '', 1), ('Right', 'R', -1)):
                br = p[l + 'ForeArm'] - p[l + 'Arm']; an = p[l + 'Hand'] - p[l + 'ForeArm']
                sf, sl = sag(br, fwd, lat)
                linhas['ombro' + suf].append(sf); linhas['ombro_abd' + suf].append(sl * s); linhas['cotovelo' + suf].append(180 - ang(-br, an))
            cb = unit(p['Head_fim'] - p['Neck1']); linhas['cabeca_incl'].append(math.degrees(math.atan2(np.dot(cb, fwd), cb[1])) - ref['cabeca']); linhas['cabeca_lat'].append(math.degrees(math.atan2(np.dot(cb, lat), cb[1])))
            linhas['alt'].append(p['Hips'][1] / perna); linhas['lateral'].append(np.dot(p['Hips'], np.cross(up, dmar)) / perna)
        u = np.linspace(0, 1, b - a + 1)
        for nm in nomes:
            y = np.array(linhas[nm]); 
            if nm == 'lateral': y = y - y.mean()
            curvas[nm].append(np.interp(np.linspace(0, 1, K, endpoint=False), u, y))
        d = np.linalg.norm((P[b]['Hips'] - P[a]['Hips']) * np.array((1, 0, 1))) / perna
        passadas.append(d); vels.append(d / ((b - a) * dt)); cad.append(120 / ((b - a) * dt))
        r = [x for x in hsR if a < x < b]; pesq.append((r[0] - a) / (b - a) if r else 0.5)
    out = {nm: np.mean(curvas[nm], 0).round(2).tolist() for nm in nomes}
    for a_, b_ in (('anca', 'bacia_incl'), ('ancaR', 'bacia_incl')):
        out[a_ + '_rel'] = (np.array(out[a_]) - np.array(out[b_])).round(2).tolist()
    out['_desvio'] = {nm: float(np.mean(np.std(curvas[nm], 0))) for nm in ('anca', 'joelho', 'ombro', 'cotovelo')}
    out['_n'] = len(ciclos); out['_passada_pernas'] = float(np.mean(passadas)); out['_vel_pernas_s'] = float(np.mean(vels)); out['_cadencia'] = float(np.mean(cad))
    out['_fase_direita'] = float(np.mean(pesq)); out['_joelho_tpose'] = [float(refL[0]), float(refR[0])]; out['_tornozelo_tpose'] = [float(refL[1]), float(refR[1])]; out['_altura_pernas'] = float(altura / perna); out['_dt'] = dt
    return out

R = {}
for f in sys.argv[2:]:
    r = analisa(f)
    k = f.split('/')[-1].replace('.bvh', '')
    if r: R[k] = r; print(k, 'ciclos', r['_n'], 'cadência %.0f' % r['_cadencia'], 'passada %.2f pernas' % r['_passada_pernas'], 'vel %.2f pernas/s' % r['_vel_pernas_s'], 'fase dir %.2f' % r['_fase_direita'], 'anca %.0f..%.0f joelho %.0f..%.0f ombro %.0f..%.0f cotovelo %.0f..%.0f tronco %.1f bacia %.1f obl ±%.0f rot ±%.0f alt %.1f cm/perna' % (min(r['anca']), max(r['anca']), min(r['joelho']), max(r['joelho']), min(r['ombro']), max(r['ombro']), min(r['cotovelo']), max(r['cotovelo']), np.mean(r['tronco_incl']), np.mean(r['bacia_incl']), (max(r['bacia_obl']) - min(r['bacia_obl'])) / 2, (max(r['bacia_rot']) - min(r['bacia_rot'])) / 2, 100 * (max(r['alt']) - min(r['alt']))))
    else: print(k, 'sem ciclos')
json.dump(R, open(sys.argv[1], 'w'))
