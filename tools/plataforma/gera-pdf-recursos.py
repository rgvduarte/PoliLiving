#!/usr/bin/env python3
"""Recursos do PDF gerado no navegador pela plataforma (docs/pdf.js).

Gera, sem dependências além de fontTools e brotli:
  docs/fonts/pdf/aileron-400.ttf e aileron-700.ttf   subconjuntos latinos das WOFF2 de docs/fonts (OFL)
  docs/fonts/pdf/dejavu-400.ttf e dejavu-700.ttf     subconjunto cirílico e latino da DejaVu Sans (relatórios em ucraniano)
  docs/pdf/logotipo.json                               o logótipo PoliLiving em operadores de caminho PDF, nas coordenadas do SVG

Correr na raiz do repositório: python3 tools/plataforma/gera-pdf-recursos.py
"""
import json, os, re, shutil
from fontTools.ttLib import TTFont
from fontTools import subset

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LATIM = 'U+0020-007E,U+00A0-017F,U+02C6,U+02DC,U+2013,U+2014,U+2018-201A,U+201C-201E,U+2022,U+2026,U+2030,U+202F,U+2080-2089,U+20AC,U+2122,U+00B2,U+00B3,U+00B9,U+00B0,U+2032,U+2033,U+2212'
CIRILICO = 'U+0400-045F,U+0490-0491,U+0020-007E,U+00A0,U+00B0,U+00B2,U+00B7,U+2013,U+2019,U+2030,U+202F,U+20AC,U+2212'


def subconjunto(origem, destino, unicodes):
    f = TTFont(origem)
    if f.flavor:                      # woff2 -> ttf
        f.flavor = None
    opt = subset.Options()
    opt.flavor = None
    opt.layout_features = ['kern', 'liga']
    opt.name_IDs = ['*']
    opt.notdef_outline = True
    opt.recalc_bounds = True
    opt.drop_tables += ['DSIG']
    s = subset.Subsetter(opt)
    s.populate(unicodes=subset.parse_unicodes(unicodes))
    s.subset(f)
    f.save(destino)
    print('%-34s %6.1f KB  %d glifos' % (os.path.relpath(destino, RAIZ), os.path.getsize(destino) / 1024, len(f.getGlyphOrder())))


def caminho_pdf(d):
    """Converte o atributo d de um <path> SVG (M L H V C Q Z, absolutos e relativos) em operadores PDF."""
    toks = re.findall(r'[MLHVCQZmlhvcqz]|-?\d*\.?\d+(?:e-?\d+)?', d)
    out, i, cx, cy, sx, sy, cmd = [], 0, 0.0, 0.0, 0.0, 0.0, None
    f = lambda v: ('%.3f' % v).rstrip('0').rstrip('.') or '0'
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in 'Zz':
                out.append('h'); cx, cy = sx, sy
                continue
        rel = cmd.islower(); c = cmd.upper()
        if c == 'M':
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            if rel: x += cx; y += cy
            out.append('%s %s m' % (f(x), f(y))); cx, cy, sx, sy = x, y, x, y; cmd = 'l' if rel else 'L'
        elif c == 'L':
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            if rel: x += cx; y += cy
            out.append('%s %s l' % (f(x), f(y))); cx, cy = x, y
        elif c == 'H':
            x = float(toks[i]); i += 1
            if rel: x += cx
            out.append('%s %s l' % (f(x), f(cy))); cx = x
        elif c == 'V':
            y = float(toks[i]); i += 1
            if rel: y += cy
            out.append('%s %s l' % (f(cx), f(y))); cy = y
        elif c == 'C':
            v = [float(toks[i + k]) for k in range(6)]; i += 6
            if rel: v = [v[0] + cx, v[1] + cy, v[2] + cx, v[3] + cy, v[4] + cx, v[5] + cy]
            out.append(' '.join(f(a) for a in v) + ' c'); cx, cy = v[4], v[5]
        elif c == 'Q':
            qx, qy, x, y = [float(toks[i + k]) for k in range(4)]; i += 4
            if rel: qx += cx; qy += cy; x += cx; y += cy
            c1x, c1y = cx + 2 / 3 * (qx - cx), cy + 2 / 3 * (qy - cy)
            c2x, c2y = x + 2 / 3 * (qx - x), y + 2 / 3 * (qy - y)
            out.append(' '.join(f(a) for a in (c1x, c1y, c2x, c2y, x, y)) + ' c'); cx, cy = x, y
        else:
            raise SystemExit('comando SVG não suportado: ' + cmd)
    return ' '.join(out)


def logotipo():
    svg = open(os.path.join(RAIZ, 'handoff/design-system/assets/Logos/poliliving/logotipo-cor.svg'), encoding='utf-8').read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    # transformações fixas do ficheiro: o grupo exterior translate(0 8); a marca dentro de scale(0.66)
    ty = float(re.search(r'<g transform="translate\(0 (\d+)\)">', svg).group(1))
    esc = float(re.search(r'scale\(([\d.]+)\)', svg).group(1))
    rgb = lambda h: '%.3f %.3f %.3f' % tuple(int(h[k:k + 2], 16) / 255 for k in (1, 3, 5))
    pecas = []
    r = re.search(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="(#[0-9a-f]{6})"', svg)
    x, y, w, h = [float(v) * esc for v in r.groups()[:4]]
    pecas.append('%s rg %.3f %.3f %.3f %.3f re f' % (rgb(r.group(5)), x, y + ty, w, h))
    for m in re.finditer(r'<path fill="(#[0-9a-f]{6})"( fill-rule="evenodd")? d="([^"]+)"', svg):
        cor, par, d = m.groups()
        marca = svg.find(m.group(0)) < svg.find('</g>')        # o primeiro caminho está dentro do grupo da marca
        s = esc if marca else 1.0
        pecas.append('q 1 0 0 1 0 %.3f cm %s %s rg %s f%s Q' % (ty, ('%.2f 0 0 %.2f 0 0 cm' % (s, s)) if marca else '1 0 0 1 0 0 cm', rgb(cor), caminho_pdf(d), '*' if par else ''))
    return dict(largura=vb[2], altura=vb[3], ops=' '.join(pecas))


if __name__ == '__main__':
    os.makedirs(os.path.join(RAIZ, 'docs/fonts/pdf'), exist_ok=True)
    os.makedirs(os.path.join(RAIZ, 'docs/pdf'), exist_ok=True)
    for peso in (400, 700):
        subconjunto(os.path.join(RAIZ, 'docs/fonts/Aileron-%d.woff2' % peso), os.path.join(RAIZ, 'docs/fonts/pdf/aileron-%d.ttf' % peso), LATIM)
    for peso, nome in ((400, 'DejaVuSans.ttf'), (700, 'DejaVuSans-Bold.ttf')):
        subconjunto('/usr/share/fonts/truetype/dejavu/' + nome, os.path.join(RAIZ, 'docs/fonts/pdf/dejavu-%d.ttf' % peso), CIRILICO)
    lic = '/usr/share/doc/fonts-dejavu-core/copyright'
    if os.path.exists(lic):
        shutil.copy(lic, os.path.join(RAIZ, 'docs/fonts/pdf/DEJAVU-LICENCA.txt'))
    json.dump(logotipo(), open(os.path.join(RAIZ, 'docs/pdf/logotipo.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('docs/pdf/logotipo.json', os.path.getsize(os.path.join(RAIZ, 'docs/pdf/logotipo.json')), 'bytes')
