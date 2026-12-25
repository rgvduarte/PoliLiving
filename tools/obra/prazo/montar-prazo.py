#!/usr/bin/env python3
"""O filme do prazo: o edifício a crescer de seguida, das fundações à rede. Chamado por montar-prazo.sh.

    montar-prazo.py <imagens compostas> <saída.mp4> [--res 1920x1080] [--crf 19] [--mapa ficheiro.json] [--folha folha.png] [--quadros pasta]

Lê <imagens>/<capítulo>/NNNN.png, já compostas por montagem.py --compor: cada capítulo começa na imagem final do anterior, por isso a luz
não salta entre capítulos.

O QUE FAZ
    Os seis capítulos duram 39 s; aqui passam em pouco mais de 6. A essa velocidade a grua e as peças penduradas saltavam de um lado para
    o outro. Por isso, enquanto a obra sobe, tiram-se a grua, a peça que ela leva e a sombra dessa peça: nesses pixéis fica o que lá está
    antes ou depois de elas passarem. Onde elas estão sabe-se por mascaras-prazo.json, calculado a partir da própria cena. Não há cruzamento de imagens
    nem mistura no tempo: cada quadro é uma só imagem traçada.
    A grua vê-se em três momentos: chega e ergue a lança em terreno, fica parada enquanto a obra sobe, e faz a última elevação, a da
    rede de cima, já com as imagens tal como foram traçadas. Daí até ao fim a câmara aproxima-se ao ritmo do capítulo varandas.
    Dentro de cada capítulo, as imagens escolhem-se para que mude sempre o mesmo de uma para a outra, sem paragens entre peças.

O QUE SE AJUSTA (constantes a seguir)
    ENTRA, LANCA, PEGA, VAI e CAMARA são segundos de cada capítulo, em montagem.py: se o calendário de lá mudar, rever. O programa pára se
    as durações já não forem estas. CONTA diz quantas imagens leva cada capítulo no filme; MESES, em que mês do diagrama ele acaba.
"""
import argparse, base64, json, os, subprocess, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

IPS = 24
DUR = {'terreno': 4.2, 'nucleo': 6.1, 'paredes': 7.9, 'lajes': 7.5, 'fachada': 5.8, 'varandas': 7.2}
FUNDE = 8                 # imagens a mais no fim de cada capítulo, em que ele passa para a sua imagem final
ENTRA = 0.70              # terreno: já não há nada da capa
LANCA = 3.50              # terreno: a lança está quase na posição em que descansa nos capítulos seguintes
PEGA = 3.75               # varandas: a grua levanta a última banda da rede; daqui em diante as imagens são as do capítulo
VAI = (0.21, 0.25, 0.29)  # varandas: instantes em que a grua sai do descanso para ir buscar a carga
CAMARA = 5.45             # varandas: a câmara começa a aproximar-se
# Imagens que cada troço ocupa no filme. Do fim da rede para a frente é uma imagem por cada imagem traçada: um movimento de câmara não se salta
CONTA = {'terreno': 28, 'nucleo': 13, 'paredes': 16, 'lajes': 18, 'fachada': 15, 'varandas': 8}
PASSO_REDE = 3
DUVIDA = 0.0004           # parte da imagem que pode ficar por saber, atrás da peça suspensa, para a imagem ainda servir
# Onde a obra está no diagrama. (troço, mês em que acaba); o resto sai das contas
MESES = {'terreno': 2.0, 'nucleo': 2.4, 'paredes': 2.9, 'lajes': 3.5, 'fachada': 4.15, 'rede': 5.0}
FIM_MES = 6.6             # onde o cursor vai quando o filme acaba; a página leva-o depois até ao mês 8


def diz(*a):
    print(*a, file=sys.stderr, flush=True)


def tracada(img, cap, i):
    """A imagem traçada que está na imagem composta i: é a própria, menos nas provas, que saltam imagens."""
    if cap not in tracada.ha:
        tracada.ha[cap] = sorted(int(f[:4]) for f in os.listdir(os.path.join(img, cap, 'bruto')) if len(f) == 8 and f[:4].isdigit())
    return max(k for k in tracada.ha[cap] if k <= i)


tracada.ha = {}


def quadro(img, cap, i, res):
    n = int(round(DUR[cap] * IPS)) + 1 + FUNDE
    with Image.open(os.path.join(img, cap, '%04d.png' % min(i, n - 1))) as im:
        im = im.convert('RGB')
        return np.asarray(im if im.size == res else im.resize(res, Image.LANCZOS))


def difere(a, b, k):
    """Onde duas imagens diferem mais de k em algum dos três canais."""
    d = np.maximum(a, b) - np.minimum(a, b)
    return (d[..., 0] > k) | (d[..., 1] > k) | (d[..., 2] > k)


def limpa(seq, figuras, pousos, contorno, nome):
    """Tira a grua, a peça que ela leva e a sombra dela, no próprio sítio da memória: nesses pixéis fica o que lá estava antes de elas
    passarem ou, onde a peça já pousou e só os cabos ainda a tapam, o que lá fica depois de eles saírem. Devolve quanto muda em cada
    imagem e quanto nela é passageiro."""
    n, h, w = seq.shape[:3]
    def pinta(fs, folga):
        im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
        for f in fs:
            p = [(f[j] * w, f[j + 1] * h) for j in range(0, len(f), 2)]
            if len(p) > 1:
                (d.polygon if len(p) > 2 else d.line)(p, fill=255)
                d.line(p + p[:1], fill=255, width=2 * folga, joint='curve')
        return np.asarray(im) > 0
    predio = pinta([contorno['predio']], 1)
    lx, ly = contorno['grelha']
    tapa = []
    for f in figuras:
        m = pinta(f['o'], w // 240)
        if f['s']:                                                  # a sombra tem o bordo macio: alarga-se um pouco
            b = np.unpackbits(np.frombuffer(zlib.decompress(base64.b64decode(f['s'])), np.uint8))[:lx * ly].reshape(ly, lx) * 255
            b = Image.fromarray(b.astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).resize((w, h), Image.BICUBIC)
            m |= np.asarray(b) > 70
        tapa.append(np.packbits(m))
    duvida = np.zeros(n)
    sitio = [np.packbits(pinta(cs, 1)) for _, cs in pousos]
    abre = lambda b: np.unpackbits(b)[:h * w].reshape(h, w).astype(bool)
    for k, (l, _) in enumerate(pousos):                             # a peça chegou ao sítio na imagem l, mas há cabos ou outra peça à frente
        falta, j, q = abre(tapa[l] & sitio[k]), l, k + 1
        while falta.any() and j < n - 1:
            j += 1
            while q < len(pousos) and pousos[q][0] <= j:            # entretanto chegou outra ao mesmo sítio: não se sabe o que lá esteve
                if pousos[q][0] > l + 3:                            # três imagens de avanço não se notam
                    perde = falta & abre(sitio[q])
                    duvida[l:j] += (perde & predio).mean()
                    falta &= ~perde
                q += 1
            ha = falta & ~abre(tapa[j])
            if ha.any():
                for i in range(l, j):
                    seq[i][ha] = seq[j][ha]
                    tapa[i] = tapa[i] & ~np.packbits(ha)
                falta &= ~ha
    tarde, atraso = np.zeros((h, w), bool), []                      # onde já pousou uma peça que ainda não se viu sem nada à frente
    for i in range(n):
        m = abre(tapa[i])
        if i:
            seq[i][m] = seq[i - 1][m]
        for k, (l, _) in enumerate(pousos):
            if max(l - 3, 0) == i:                                   # vê-se a descer três imagens antes de pousar
                tarde |= abre(sitio[k])
        tarde &= m
        atraso.append(np.packbits(tarde))
    # onde o que estava antes e o que fica depois não são iguais, não se sabe o que está por trás: a peça que falta já lá devia estar, ou
    # nada chegou ali entretanto que explique a diferença
    depois, vem = seq[-1].copy(), np.zeros((h, w), bool)
    for i in range(n - 1, 0, -1):
        for k, (l, _) in enumerate(pousos):
            if l == i + 1:
                vem |= abre(sitio[k])
        m = abre(tapa[i])
        duvida[i] += (m & predio & (~vem | abre(atraso[i])) & difere(seq[i], depois, 24)).mean()
        depois[~m] = seq[i][~m]
        vem &= m
    # quanto muda de vez em cada imagem, e quanto nela é só passagem: peças a meio da descida, sombra da peça nas paredes
    ys, xs = np.nonzero(predio)
    z = (slice(max(ys.min() - 8, 0), ys.max() + 8, 2), slice(max(xs.min() - 8, 0), xs.max() + w // 10, 2))
    ativ, passa = np.zeros(n), np.zeros(n)
    for i in range(1, n):
        ativ[i] = difere(seq[i][z], seq[i - 1][z], 14).mean()
        for k in (5, 10):
            passa[i] += (difere(seq[i][z], seq[max(i - k, 0)][z], 14) & difere(seq[i][z], seq[min(i + k, n - 1)][z], 14)).mean()
    diz('%-9s limpo' % nome)
    return ativ, passa, duvida


def ritmo(ativ, passa, duvida, quantas, mistura=0.85, folga=3):
    """Que imagens do capítulo entram no filme. Primeiro saem as que têm sítios por saber (DUVIDA). Nas outras, o que muda reparte-se por
    igual e, à volta de cada instante, escolhe-se a mais limpa."""
    n = len(ativ)
    serve = [i for i in range(n) if duvida[i] <= DUVIDA]
    a = np.add.reduceat(ativ, serve) if len(serve) > 1 else ativ       # o que muda numa falha conta para a imagem que vem depois dela
    a = np.roll(a, 1); a[0] = 0
    g = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2); g /= g.sum()
    a = np.convolve(np.pad(a, 9, 'edge'), g, 'valid')
    c = mistura * np.cumsum(a) / max(a.sum(), 1e-9) + (1 - mistura) * np.linspace(0, 1, len(serve))
    c = (c - c[0]) / (c[-1] - c[0])
    ts, r = np.interp(np.arange(1, quantas + 1) / quantas, c, np.arange(len(serve))), [0]
    for k, t in enumerate(ts[:-1]):
        fim = len(serve) - (quantas - 1 - k)                           # deixa imagens para as que faltam
        q = [i for i in range(int(round(t)) - folga, int(round(t)) + folga + 1) if r[-1] < i < fim] or [min(r[-1] + 1, fim - 1)]
        r.append(min(q, key=lambda i: passa[serve[i]] + 4 * duvida[serve[i]] + 0.0006 * abs(i - t)))
    return [serve[i] for i in r[1:]] + [n - 1]


def zona_grua(res):
    """A parte da imagem onde a grua descansa e a obra nunca chega."""
    w, h = res
    im = Image.new('L', res)
    ImageDraw.Draw(im).polygon([(x * w, y * h) for x, y in ((.7125, 0), (.7125, .60), (.785, .83), (1, .92), (1, 0))], fill=255)
    return (np.asarray(im.filter(ImageFilter.GaussianBlur(w / 320))).astype('f') / 255)[..., None]


def quadros(img, res, marcas, masc):
    """Os quadros do filme, por ordem. marcas recebe (troço, número do último quadro)."""
    Z = zona_grua(res)
    descanso = quadro(img, 'varandas', 0, res)
    def com(fundo, grua):
        return np.round(fundo * (1 - Z) + grua * Z).astype(np.uint8)
    k = 0
    # terreno: tudo se vê como foi traçado; só a grua é que pára na posição de descanso, a dos capítulos seguintes
    cap = 'terreno'; q = CONTA[cap]; n = int(round(DUR[cap] * IPS)) + 1
    a, b, lanca = ENTRA * IPS, n - 1 + FUNDE - 1, int(round(LANCA * IPS))
    for i in range(q + 1):
        t = a + (b - a) * i / q
        g = quadro(img, cap, int(round(t)), res)
        if t > lanca + 1:
            g = com(g, descanso)
        yield g; k += 1
    marcas.append((cap, k - 1))
    # núcleo, paredes, lajes e fachada: só o que fica de pé
    for cap in ('nucleo', 'paredes', 'lajes', 'fachada', 'varandas'):
        n = int(round(DUR[cap] * IPS)) + 1 + FUNDE
        if cap == 'varandas':
            n = int(round(PEGA * IPS)) + 1
        seq = np.empty((n, res[1], res[0], 3), np.uint8)
        for i in range(n):
            seq[i] = quadro(img, cap, i, res)
        vai = [seq[int(round(v * IPS))].copy() for v in VAI] if cap == 'varandas' else []
        tr = [tracada(img, cap, i) for i in range(n)]
        pousos = [(next(i for i in range(n) if tr[i] >= l), cs) for l, cs in masc['pousos'][cap] if tr[-1] >= l]
        ts = ritmo(*limpa(seq, [masc['capitulos'][cap][k_] for k_ in tr], pousos, masc, cap), CONTA[cap])
        diz('          ', ts)
        for i, t in enumerate(ts):
            g = com(seq[t], descanso)
            falta = len(ts) - 1 - i
            if cap == 'varandas' and falta < len(VAI):
                g = com(g, vai[-1 - falta])
            yield g; k += 1
        del seq
        if cap != 'varandas':
            marcas.append((cap, k - 1))
    # a última elevação, a rede de cima e a aproximação da câmara
    n = int(round(DUR['varandas'] * IPS)) + 1
    i0, i1 = int(round(PEGA * IPS)), int(CAMARA * IPS)
    for i in range(i0 + (i1 - i0) % PASSO_REDE + PASSO_REDE, i1 + 1, PASSO_REDE):
        yield quadro(img, 'varandas', i, res); k += 1
    marcas.append(('rede', k - 1))
    for i in list(range(i1 + 1, n)) + list(range(n + 1, n + FUNDE, 2)):
        yield quadro(img, 'varandas', i, res); k += 1
    marcas.append(('fim', k - 1))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('imagens'); a.add_argument('saida')
    a.add_argument('--res', default='1920x1080'); a.add_argument('--crf', default='19')
    a.add_argument('--mapa'); a.add_argument('--folha'); a.add_argument('--quadros'); a.add_argument('--mascaras', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mascaras-prazo.json'))
    a = a.parse_args()
    res = tuple(map(int, a.res.split('x')))
    masc = json.load(open(a.mascaras))
    for c, d in DUR.items():
        if abs(masc['duracoes'][c] - d) > 1e-6:
            sys.exit('ERRO montar-prazo: %s dura agora %s s e aqui conta-se com %s; rever os instantes no topo de montar-prazo.py' % (c, masc['duracoes'][c], d))
    cor = '-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv'.split()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', a.res, '-framerate', str(IPS), '-i', 'pipe:0',
                           '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', a.crf, '-bf', '2',
                           *cor, '-movflags', '+faststart', '-an', '-g', str(IPS), a.saida], stdin=subprocess.PIPE)
    marcas, minis, k = [], [], 0
    if a.quadros:
        os.makedirs(a.quadros, exist_ok=True)
    for g in quadros(a.imagens, res, marcas, masc):
        ff.stdin.write(g.tobytes())
        if a.quadros:
            Image.fromarray(g).save(os.path.join(a.quadros, '%04d.png' % k), compress_level=1)
        if a.folha:
            minis.append(Image.fromarray(g).resize((320, 180), Image.LANCZOS))
        k += 1
    ff.stdin.close()
    if ff.wait():
        sys.exit('ERRO montar-prazo: o ffmpeg falhou')
    # tempo do filme (0 a 1) e mês do diagrama
    ult = k - 1
    mapa = [[0, 0]] + [[round(q / ult, 4), MESES[c]] for c, q in marcas if c in MESES] + [[1, FIM_MES]]
    dados = {'imagens': k, 'ips': IPS, 'segundos': round(k / IPS, 3), 'marcas': mapa}
    diz(json.dumps(dados, ensure_ascii=False)); diz('troços', marcas)
    if a.mapa:
        json.dump(dados, open(a.mapa, 'w', encoding='utf8'), ensure_ascii=False)
    if a.folha:
        c = 10; S = Image.new('RGB', (c * 320, (k + c - 1) // c * 180))
        for i, m in enumerate(minis):
            ImageDraw.Draw(m).text((4, 4), str(i), fill=(255, 70, 0)); S.paste(m, (i % c * 320, i // c * 180))
        S.save(a.folha)


if __name__ == '__main__':
    main()
