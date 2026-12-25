#!/usr/bin/env python3
"""O filme do capítulo "plataforma": do edifício pronto ao ecrã da plataforma, por uma janela.

  python filme-plataforma.py [--forma baixo|alto] [--capa imagem] [--janela x,y] [--lado l] [--saida pasta] [--crf n]
  python filme-plataforma.py --ver-janela                 amplia a zona da janela, com o quadrado desenhado, para acertar a mira
  python filme-plataforma.py --instantes 12               só a folha de contacto, sem gravar o filme

Lê filme-plataforma.json (imagem de partida, janela e lado do quadrado, em frações da imagem) e os mestres de capturar-plataforma.js:
  mestre/antes-g.png       o ecrã antes do alerta           mestre/plataforma-g.png   o ecrã do capítulo a 2880
  media/plataforma.webp    a última imagem, píxel a píxel   (ao alto: antes-m.png, plataforma-m.png e plataforma-m.webp)
Quando a imagem da capa mudar: correr --ver-janela, acertar "janela" e "lado" no JSON e correr outra vez.

Tudo é recorte e escala: sem sombras, sem gradientes, sem transparências que não sejam o alerta a acender.
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
LARANJA = (0xCD, 0x50, 0x0E)
FPS, TOTAL = 24, 96                   # 4 s
# Tempos, em imagens: [começo, fim]
CAMARA = (0, 69)                      # aproxima-se; quando acaba já está tapada pelo ecrã
NASCE = (20, 30)                      # o quadrado laranja, do centro da janela até ao tamanho dela
ABRE = (30, 68)                       # o quadrado abre-se até às bordas do quadro
FIO = 22                              # px a 1920: a moldura laranja em que o quadrado se torna enquanto abre; some ao chegar às bordas
ACENDE = [(75, 81), (77, 83), (79, 85)]   # o alerta da 2.1: no modelo, na lista e nos textos
APROXIMA = 2.5                        # quanto a câmara se aproxima
OBTURADOR, BEIRA, AMOSTRAS = .24, .08, 4   # arrasto curto na câmara e quase nenhum nas beiras; o ecrã nunca se arrasta, para o texto ficar nítido
RECUO = .45                           # o ecrã chega um pouco afastado e assenta: escala = abertura elevada a isto (0 = parado)


def curva(x1, y1, x2, y2):
    """cubic-bezier do CSS"""
    def b(t, p, q): return 3 * (1 - t) ** 2 * t * p + 3 * (1 - t) * t * t * q + t ** 3
    def f(x):
        x = min(1., max(0., x)); lo, hi = 0., 1.
        for _ in range(40):
            m = (lo + hi) / 2
            if b(m, x1, x2) < x: lo = m
            else: hi = m
        return b((lo + hi) / 2, y1, y2)
    return f


PASSA, POUSA, ABRIR = curva(.45, 0, .3, 1), curva(.16, 1, .3, 1), curva(.6, 0, .18, 1)
def entre(t, ab, c): return c((t - ab[0]) / (ab[1] - ab[0]))
def mis(a, b, k): return a + (b - a) * k


class Filme:
    def __init__(s, forma, cfg, a):
        c = cfg[forma]; s.f = forma
        s.W, s.H = (1920, 1080) if forma == 'baixo' else (1080, 1350)
        s.k = 'g' if forma == 'baixo' else 'm'
        cam = a.capa or (c.get('capa') or cfg['capa']); cam = cam if os.path.isabs(cam) else os.path.join(AQUI, cam)
        s.capa = Image.open(cam).convert('RGB'); s.cw, s.ch = s.capa.size
        jan = [float(v) for v in a.janela.split(',')] if a.janela else c['janela']
        s.jx, s.jy = jan[0] * s.cw, jan[1] * s.ch
        s.lado = (a.lado or c['lado']) * s.cw
        # O enquadramento de partida: a imagem a cobrir o quadro, centrada onde o JSON diz
        asp = s.W / s.H; w = min(s.cw, s.ch * asp); h = w / asp; r = c.get('recorte', [.5, .5])
        s.x0 = min(max(r[0] * s.cw - w / 2, 0), s.cw - w); s.y0 = min(max(r[1] * s.ch - h / 2, 0), s.ch - h); s.w0 = w; s.h0 = h
        final = 'plataforma.webp' if forma == 'baixo' else 'plataforma-m.webp'
        s.final = Image.open(os.path.join(a.media, final)).convert('RGB')
        assert s.final.size == (s.W, s.H), final
        s.antes = Image.open(os.path.join(a.mestre, f'antes-{s.k}.png')).convert('RGB').resize((s.W, s.H), Image.LANCZOS)
        s.gA = Image.open(os.path.join(a.mestre, f'antes-{s.k}.png')).convert('RGB')
        s.F, s.A = np.asarray(s.final, np.float32), np.asarray(s.antes, np.float32)
        s.zonas()

    def zonas(s):
        """As partes do ecrã que mudam com o alerta: o modelo 3D, a linha da lista e o resto"""
        R = {'baixo': [(.545, .22, .96, .665), (.24, .71, .545, .80)], 'alto': [(0, .37, 1, .80)]}[s.f]
        m = [np.zeros((s.H, s.W, 1), np.float32) for _ in range(3)]; m[2][:] = 1
        for i, (x0, y0, x1, y1) in enumerate(R):
            f = (slice(int(y0 * s.H), int(y1 * s.H)), slice(int(x0 * s.W), int(x1 * s.W))); m[i][f] = 1; m[2][f] = 0
        s.m = m

    def camara(s, t):
        """A vista da câmara no instante t: imagem recortada e onde fica a janela no quadro"""
        k = entre(t, CAMARA, PASSA); z = math.exp(math.log(APROXIMA) * k); w, h = s.w0 / z, s.h0 / z
        a0, b0 = (s.jx - s.x0) / s.w0, (s.jy - s.y0) / s.h0
        a, b = mis(a0, .5, k), mis(b0, .5, k)
        x, y = min(max(s.jx - a * w, 0), s.cw - w), min(max(s.jy - b * h, 0), s.ch - h)
        return (x, y, w, h), ((s.jx - x) / w * s.W, (s.jy - y) / h * s.H), s.lado / w * s.W

    def fundo(s, c):
        x, y, w, h = c
        return np.asarray(s.capa.resize((s.W, s.H), Image.LANCZOS, box=(x, y, x + w, y + h)), np.float32)

    def cobre(s, r):
        """Máscara de um retângulo com beiras em frações de píxel"""
        x0, y0, x1, y1 = r
        def eixo(a, b, n):
            if b <= a: return np.zeros(n, np.float32)
            i = np.arange(n, dtype=np.float32); return np.clip(np.minimum(i + 1, b) - np.maximum(i, a), 0, 1)
        return eixo(y0, y1, s.H)[:, None, None] * eixo(x0, x1, s.W)[None, :, None]

    def abertura(s, t):
        """O retângulo laranja e o recorte por dentro dele, no instante t"""
        _, c, lado = s.camara(t); q = lado * entre(t, NASCE, POUSA); m = q / 2; k = entre(t, ABRE, ABRIR)
        r = (mis(c[0] - m, 0, k), mis(c[1] - m, 0, k), mis(c[0] + m, s.W, k), mis(c[1] + m, s.H, k))
        j = min(1, k / .10); j = j * j * (3 - 2 * j)
        fio = mis(m, FIO * s.W / 1920, j) * (1 - k ** 5)
        return r, (r[0] + fio, r[1] + fio, r[2] - fio, r[3] - fio), k

    def ecra(s, t):
        if t >= ACENDE[-1][1]: return s.F
        if t <= ACENDE[0][0]: return s.A
        img = 0
        for m, ab in zip(s.m, ACENDE):
            k = entre(t, ab, PASSA); img = img + m * mis(s.A, s.F, k)
        return img

    def longe(s, t):
        """O ecrã a chegar: um pouco afastado, com o centro no centro da abertura. Só se desenha o que a abertura mostra, com folga"""
        _, d, k = s.abertura(t)
        if k >= .9999: return s.ecra(t)
        g, cx, cy, e = s.gA, (d[0] + d[2]) / 2, (d[1] + d[3]) / 2, max((d[2] - d[0]) / s.W, 1e-3) ** RECUO
        px, py = cx - e * s.W / 2, cy - e * s.H / 2                      # canto do ecrã afastado, no quadro
        x0, y0 = max(0, math.ceil(max(d[0] - 40, px))), max(0, math.ceil(max(d[1] - 40, py)))
        x1, y1 = min(s.W, math.floor(min(d[2] + 40, px + e * s.W))), min(s.H, math.floor(min(d[3] + 40, py + e * s.H)))
        q = np.broadcast_to(np.array(LARANJA, np.float32), (s.H, s.W, 3)).copy()
        z = g.width / (e * s.W)
        q[y0:y1, x0:x1] = np.asarray(g.resize((x1 - x0, y1 - y0), Image.LANCZOS, box=((x0 - px) * z, (y0 - py) * z, (x1 - px) * z, (y1 - py) * z)), np.float32)
        return q

    def imagem(s, i):
        if i >= ACENDE[-1][1]: return np.asarray(s.final)
        if i >= ABRE[1]: v = s.ecra(float(i))
        else:
            def media(f, n, ob): return sum(f(i + ob * ((m + .5) / n - .5)) for m in range(n)) / n if i > 0 else f(0.)
            v = media(lambda t: s.fundo(s.camara(t)[0]), AMOSTRAS, OBTURADOR)
            if i > NASCE[0]:
                m = media(lambda t: s.cobre(s.abertura(t)[0]), AMOSTRAS, BEIRA); v = v * (1 - m) + np.array(LARANJA, np.float32) * m
            if i > ABRE[0]:
                m = media(lambda t: s.cobre(s.abertura(t)[1]), AMOSTRAS, BEIRA); v = v * (1 - m) + s.longe(float(i)) * m
        return np.clip(v + .5, 0, 255).astype(np.uint8)


def folha(q, n, destino, larg=640, ids=None):
    ids = ids or [round(i * (TOTAL - 1) / (n - 1)) for i in range(n)]; n = len(ids); col = 4 if n <= 12 else 6
    ims = [Image.fromarray(q(i)) for i in ids]; h = round(larg * ims[0].height / ims[0].width); lin = -(-n // col)
    W = Image.new('RGB', (col * (larg + 10) - 10, lin * (h + 10) - 10), (150, 160, 170))
    for k, im in enumerate(ims): W.paste(im.resize((larg, h), Image.LANCZOS), ((k % col) * (larg + 10), (k // col) * (h + 10)))
    W.save(destino); print('folha', destino, ids)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--forma', choices=['baixo', 'alto'], default='baixo'); p.add_argument('--config', default=os.path.join(AQUI, 'filme-plataforma.json'))
    p.add_argument('--capa'); p.add_argument('--janela'); p.add_argument('--lado', type=float)
    p.add_argument('--media', default=os.path.join(AQUI, 'media')); p.add_argument('--mestre', default=os.path.join(AQUI, 'mestre'))
    p.add_argument('--saida', default=os.path.join(AQUI, 'media')); p.add_argument('--crf', default='18')
    p.add_argument('--ver-janela', action='store_true'); p.add_argument('--instantes', type=int); p.add_argument('--folha')
    p.add_argument('--so', help='imagens soltas, por número, em prova/'); p.add_argument('--de', help='folha de contacto de a,b,c,...'); a = p.parse_args()
    f = Filme(a.forma, json.load(open(a.config)), a)
    nome = 'plataforma' if a.forma == 'baixo' else 'plataforma-m'
    if a.ver_janela:
        r = f.lado * 5; im = f.capa.crop([int(v) for v in (f.jx - r * 1.6, f.jy - r, f.jx + r * 1.6, f.jy + r)]); z = 1600 / im.width
        im = im.resize((1600, round(im.height * z)), Image.LANCZOS); m = f.lado * z / 2; c = (800, im.height / 2)
        ImageDraw.Draw(im).rectangle((c[0] - m, c[1] - m, c[0] + m, c[1] + m), outline=LARANJA, width=3)
        d = os.path.join(AQUI, f'janela-{a.forma}.png'); im.save(d); print(d); return
    if a.instantes or a.de: folha(f.imagem, a.instantes or 0, a.folha or os.path.join(AQUI, f'contacto-{a.forma}.png'), 640 if a.forma == 'baixo' else 400, [int(v) for v in a.de.split(',')] if a.de else None); return
    if a.so:
        for i in map(int, a.so.split(',')): Image.fromarray(f.imagem(i)).save(os.path.join(AQUI, 'prova', f'{nome}-{i:03d}.png'))
        return
    destino = os.path.join(a.saida, nome + '.mp4')
    provisorio = os.path.join(a.saida, '.' + nome + '.mp4')             # só passa a ter o nome certo quando está inteiro
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{f.W}x{f.H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', a.crf, '-threads', '2',
        '-x264-params', 'keyint=24:colorprim=bt709:transfer=bt709:colormatrix=bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
        '-movflags', '+faststart', provisorio], stdin=subprocess.PIPE)
    ult = None
    for i in range(TOTAL): ult = f.imagem(i); ff.stdin.write(ult.tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    os.replace(provisorio, destino)
    assert np.array_equal(ult, np.asarray(f.final)), 'a última imagem não é a do capítulo'
    print(f'{destino} {TOTAL / FPS:.2f} s, {os.path.getsize(destino) / 1e6:.2f} MB; última imagem igual a {nome}.webp antes da compressão')


if __name__ == '__main__': main()
