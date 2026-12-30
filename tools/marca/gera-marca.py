#!/usr/bin/env python3
"""Gera o logótipo PoliLiving (marca W1, 30 dez 2026) em SVG, com o wordmark em contornos da Aileron.

Marca: quadrado cheio laranja (lado 78) e, deslocado 22 para cima e para a direita, um quadrado em contorno (lado 78, traço 8),
numa caixa de 100 x 100. O bloco é o edifício; o contorno é a leitura que a plataforma faz dele.

Saída em handoff/design-system/assets/Logos/poliliving/. Correr: python3 tools/marca/gera-marca.py
"""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

RAIZ = os.path.join(os.path.dirname(__file__), '..', '..')
FONTES = os.path.join(RAIZ, 'docs', 'fonts')
SAIDA = os.path.join(RAIZ, 'handoff', 'design-system', 'assets', 'Logos', 'poliliving')
LARANJA, TINTA, BRANCO = '#cd500e', '#141414', '#ffffff'
S, D, E = 78, 22, 8           # lado, deslocamento, traço (caixa 100): W1, escolha do cliente de 30 dez 2026


def marca(cheio, contorno):
    """Caminhos da marca numa caixa 100 x 100, origem no canto superior esquerdo."""
    return (f'<rect x="0" y="{D}" width="{S}" height="{S}" fill="{cheio}"/>'
            f'<path fill="{contorno}" fill-rule="evenodd" d="M{D} 0h{S}v{S}H{D}zM{D + E} {E}v{S - 2 * E}h{S - 2 * E}V{E}z"/>')


def svg(largura, altura, corpo, fundo=None):
    f = f'<rect width="{largura}" height="{altura}" fill="{fundo}"/>' if fundo else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" width="{largura}" height="{altura}">'
            f'{f}{corpo}</svg>\n')


def texto(fonte, palavra, tamanho, x, y, espaco=-0.01):
    """Contornos de uma palavra, em unidades do SVG, com a linha de base em y. Devolve (caminhos, avanço)."""
    f = TTFont(os.path.join(FONTES, fonte))
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
    k = tamanho / upm
    caminhos, avanco = [], 0.0
    for ch in palavra:
        g = gs[cmap[ord(ch)]]
        pen = SVGPathPen(gs)
        g.draw(TransformPen(pen, (k, 0, 0, -k, x + avanco, y)))
        d = pen.getCommands()
        if d:
            caminhos.append(d)
        avanco += g.width * k + espaco * tamanho
    return ''.join(caminhos), avanco


def logotipo(cheio, contorno, cor_texto):
    """Marca e wordmark: marca com a altura da caixa das maiúsculas, a 0,4 em do texto. Tamanho do texto 100."""
    T = 100
    lado = 66                      # altura da marca = .66 em (a caixa das maiúsculas da Aileron é .70 em)
    folga = 40
    k = lado / 100
    m = f'<g transform="translate(0 0) scale({k})">{marca(cheio, contorno)}</g>'
    x = lado + folga
    base = lado                    # linha de base na base da marca
    p1, a1 = texto('Aileron-700.woff2', 'Poli', T, x, base)
    p2, a2 = texto('Aileron-400.woff2', 'Living', T, x + a1, base)
    largura = x + a1 + a2 - 0.01 * T
    desc = 0.22 * T                # descendente do g
    topo = 8                       # o ponto dos i sobe 7,5 acima da altura das maiúsculas: a caixa começa acima da marca
    corpo = (f'<g transform="translate(0 {topo})">' + m +
             f'<path fill="{cor_texto}" d="{p1}"/><path fill="{cor_texto}" d="{p2}"/></g>')
    return svg(round(largura, 1), round(topo + lado + desc, 1), corpo), round(largura, 1)


def main():
    os.makedirs(SAIDA, exist_ok=True)
    variantes = {
        'cor': (LARANJA, TINTA, TINTA),            # sobre fundo claro
        'cor-escuro': (LARANJA, BRANCO, BRANCO),   # sobre fundo escuro
        'preto': (TINTA, TINTA, TINTA),
        'branco': (BRANCO, BRANCO, BRANCO),
    }
    for nome, (cheio, contorno, cor_texto) in variantes.items():
        open(os.path.join(SAIDA, f'marca-{nome}.svg'), 'w').write(svg(100, 100, marca(cheio, contorno)))
        s, larg = logotipo(cheio, contorno, cor_texto)
        open(os.path.join(SAIDA, f'logotipo-{nome}.svg'), 'w').write(s)
    # favicon e ícones: a marca com folga de 6 % numa caixa quadrada
    folga = '<g transform="translate(6 6) scale(.88)">'
    open(os.path.join(SAIDA, 'favicon.svg'), 'w').write(svg(100, 100, folga + marca(LARANJA, TINTA) + '</g>'))
    open(os.path.join(SAIDA, 'icone-app.svg'), 'w').write(svg(100, 100, '<g transform="translate(20 20) scale(.6)">' + marca(LARANJA, BRANCO) + '</g>', fundo=TINTA))
    print('escrito em', os.path.relpath(SAIDA, RAIZ), 'largura do logótipo', larg)


if __name__ == '__main__':
    main()
