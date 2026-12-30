#!/usr/bin/env python3
"""Marca d'água PoliLiving em imagens (webp, png, jpg) e vídeos (mp4), no lugar.

Regra (README dos logótipos, 30 dez 2026): logótipo completo a 62 % de opacidade, canto inferior direito, altura 2 % do lado menor
da imagem, margem 2,5 % do lado menor. Laranja e branco sobre fundos escuros; laranja e tinta sobre fundos claros (mede-se a luminância do canto). O laranja está sempre presente.

Os ficheiros originais ficam no histórico do git; nunca se grava um ficheiro já marcado (marca-se uma vez: regista em
<pasta>/.marca-agua.json o SHA1 do resultado, e salta os que ainda batem certo).

Uso: python3 tools/marca/marca-agua.py <pasta ou ficheiro>... [--forca]
"""
import hashlib, json, os, subprocess, sys, tempfile
from PIL import Image, ImageStat

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
LOGOS = os.path.join(RAIZ, 'handoff', 'design-system', 'assets', 'Logos', 'poliliving')
BRANCO = os.path.join(LOGOS, 'logotipo-cor-escuro-2400.png')   # laranja e branco, para fundos escuros
TINTA = os.path.join(LOGOS, 'logotipo-cor-2400.png')            # laranja e tinta, para fundos claros
OPACIDADE, ALTURA, MARGEM = .62, .022, .025
IMG, VID = ('.webp', '.png', '.jpg', '.jpeg'), ('.mp4', '.webm', '.mov')


def sha(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()


def medidas(w, h):
    m = min(w, h)
    return max(12, round(m * ALTURA)), max(8, round(m * MARGEM))


def escuro(img, w, h):
    """O canto onde a marca vai ficar é escuro? Mede a luminância média do retângulo da marca."""
    alt, mar = medidas(w, h)
    larg = round(alt * 5.72)                                   # proporção do logótipo: 549 x 96
    caixa = (max(0, w - mar - larg), max(0, h - mar - alt), w - mar, h - mar)
    return ImageStat.Stat(img.convert('L').crop(caixa)).mean[0] < 150


def logo(alt, claro):
    L = Image.open(BRANCO if claro else TINTA).convert('RGBA')
    L = L.resize((round(L.width * alt / L.height), alt), Image.LANCZOS)
    a = L.getchannel('A').point(lambda v: round(v * OPACIDADE))
    L.putalpha(a)
    return L


def imagem(p):
    im = Image.open(p)
    modo = im.mode
    im = im.convert('RGBA')
    w, h = im.size
    alt, mar = medidas(w, h)
    L = logo(alt, escuro(im, w, h))
    im.alpha_composite(L, (w - mar - L.width, h - mar - L.height))
    ext = os.path.splitext(p)[1].lower()
    saida = im.convert('RGB') if modo in ('RGB', 'L') or ext in ('.jpg', '.jpeg') else im
    if ext == '.webp':
        saida.save(p, 'WEBP', quality=88, method=6)
    elif ext in ('.jpg', '.jpeg'):
        saida.save(p, 'JPEG', quality=90, optimize=True)
    else:
        saida.save(p)


def video(p):
    info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,pix_fmt',
                           '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')
    w, h = int(info[0]), int(info[1])
    alt, mar = medidas(w, h)
    # luminância do canto no último fotograma
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'f.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.2', '-i', p, '-frames:v', '1', f], check=True)
        claro = escuro(Image.open(f).convert('RGBA'), w, h)
        lp = os.path.join(d, 'logo.png')
        logo(alt, claro).save(lp)
        saida = os.path.join(d, 'saida.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-i', lp, '-filter_complex',
                        f'[0:v][1:v]overlay=W-w-{mar}:H-h-{mar}:format=auto,format={info[2] or "yuv420p"}',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                        '-colorspace', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', '-an', saida], check=True)
        os.replace(saida, p)


def trata(p, registo, forca):
    nome = os.path.basename(p)
    if not forca and registo.get(nome) == sha(p):
        return 'já marcado'
    ext = os.path.splitext(p)[1].lower()
    if ext in IMG:
        imagem(p)
    elif ext in VID:
        video(p)
    else:
        return 'ignorado'
    registo[nome] = sha(p)
    return 'marcado'


def main(args):
    forca = '--forca' in args
    alvos = [a for a in args if not a.startswith('--')]
    for alvo in alvos:
        pasta = alvo if os.path.isdir(alvo) else os.path.dirname(alvo)
        reg_p = os.path.join(pasta, '.marca-agua.json')
        registo = json.load(open(reg_p)) if os.path.exists(reg_p) else {}
        fich = sorted(os.path.join(pasta, f) for f in os.listdir(pasta)) if os.path.isdir(alvo) else [alvo]
        n = 0
        for f in fich:
            if os.path.splitext(f)[1].lower() not in IMG + VID:
                continue
            r = trata(f, registo, forca)
            if r == 'marcado':
                n += 1
                print(os.path.relpath(f, RAIZ), flush=True)
            json.dump(registo, open(reg_p, 'w'), indent=0, sort_keys=True)
        print(f'{alvo}: {n} marcados', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])
