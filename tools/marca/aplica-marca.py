#!/usr/bin/env python3
"""Aplica o logótipo PoliLiving (30 dez 2026) nas páginas, nos geradores e nos ícones.

- Troca a regra `.marca::before` (o antigo quadrado laranja) pela marca nova, embebida como SVG em data URI, em todos os
  ficheiros listados. O HTML das páginas não muda: só o CSS.
- Acrescenta ou substitui o favicon e o ícone de iPhone: `<link rel="icon" href="/favicon.svg">`, `.ico` e `apple-touch-icon`.
- Copia os ícones para a raiz de docs/.

Correr: python3 tools/marca/aplica-marca.py
"""
import os, re, shutil, urllib.parse

RAIZ = os.path.join(os.path.dirname(__file__), '..', '..')
LOGOS = os.path.join(RAIZ, 'handoff', 'design-system', 'assets', 'Logos', 'poliliving')
FICHEIROS = [
    'docs/index.html', 'docs/index-apresentacao.html', 'docs/landing.html', 'docs/plataforma.html',
    'docs/obra-pombal-7f3k/index.html', 'docs/obra-pombal-b-7f3k/index.html', 'docs/habitacao-acessivel-9q2v/index.html',
    'tools/obra/site/monta.py', 'tools/obra/folha-plantas.js', 'tools/obra/gerar-dossie.js',
    'tools/obra/gerar-acabamentos.js', 'tools/obra/gerar-equipamentos.js',
]
ICONES = {'favicon.svg': 'favicon.svg', 'favicon.ico': 'favicon.ico', 'icone-app-180.png': 'apple-touch-icon.png', 'icone-app-512.png': 'icone-512.png'}


def data_uri(nome):
    s = open(os.path.join(LOGOS, nome), encoding='utf-8').read().strip()
    s = re.sub(r'\s+width="[\d.]+" height="[\d.]+"', '', s, count=1)
    return 'data:image/svg+xml,' + urllib.parse.quote(s, safe="/:=,;'() ")


REGRA_ANTIGA = re.compile(r'\.marca::before\{content:"";display:inline-block;width:\.38em;height:\.38em;margin-right:\.35em;vertical-align:\.155em;background:[^}]*\}')
REGRA_NOVA = ('.marca::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;'
              'background:url("%s") no-repeat center/contain}' % data_uri('marca-cor.svg'))
# o logótipo da capa das apresentações (texto branco sobre o render) e o da plataforma (span .lg-sq)
FRENTE_ANTIGA = re.compile(r'\.frente \.logo::before\{content:"";display:inline-block;width:\.38em;height:\.38em;margin-right:\.35em;vertical-align:\.155em;background:[^}]*\}')
FRENTE_NOVA = ('.frente .logo::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;'
               'background:url("%s") no-repeat center/contain}' % data_uri('marca-cor-escuro.svg'))
LGSQ_ANTIGA = re.compile(r'\.lg-sq\{display:inline-block;width:\.38em;height:\.38em;margin:0 \.35em \.155em 0;background:var\(--orange\);vertical-align:baseline\}')
LGSQ_NOVA = ('.lg-sq{display:inline-block;width:.66em;height:.66em;margin:0 .4em 0 0;vertical-align:baseline;'
             'background:url("%s") no-repeat center/contain}' % data_uri('marca-cor.svg'))
LINKS = ('<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="32x32">'
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">')
LINK_ANTIGO = re.compile(r'<link rel="icon" href="data:image/svg\+xml,[^"]*">')
LINKS_NOVOS = re.compile(r'<link rel="icon" href="/favicon\.svg"[^>]*>(<link[^>]*>)*')


def main():
    for rel in FICHEIROS:
        p = os.path.join(RAIZ, rel)
        s = open(p, encoding='utf-8').read()
        n = len(REGRA_ANTIGA.findall(s)) + s.count(REGRA_NOVA)
        s = REGRA_ANTIGA.sub(lambda m: REGRA_NOVA, s)
        s = re.sub(re.escape('.marca::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;background:url("data:image/svg+xml,') + r'[^}]*\}', lambda m: REGRA_NOVA, s)
        n += len(FRENTE_ANTIGA.findall(s)) + len(LGSQ_ANTIGA.findall(s))
        s = FRENTE_ANTIGA.sub(lambda m: FRENTE_NOVA, s)
        s = re.sub(re.escape('.frente .logo::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;background:url("data:image/svg+xml,') + r'[^}]*\}', lambda m: FRENTE_NOVA, s)
        s = LGSQ_ANTIGA.sub(lambda m: LGSQ_NOVA, s)
        s = re.sub(re.escape('.lg-sq{display:inline-block;width:.66em;height:.66em;margin:0 .4em 0 0;vertical-align:baseline;background:url("data:image/svg+xml,') + r'[^}]*\}', lambda m: LGSQ_NOVA, s)
        f = 0
        if LINKS_NOVOS.search(s):
            s = LINKS_NOVOS.sub(LINKS, s, count=1); f = 1
        elif LINK_ANTIGO.search(s):
            s = LINK_ANTIGO.sub(LINKS, s, count=1); f = 1
        elif rel.endswith('.html') and '<link rel="icon"' not in s:
            s = s.replace('</title>', '</title>' + LINKS, 1); f = 1
        open(p, 'w', encoding='utf-8').write(s)
        print(f'{rel}: marca {n}, favicon {f}')
    for de, para in ICONES.items():
        shutil.copyfile(os.path.join(LOGOS, de), os.path.join(RAIZ, 'docs', para))
    print('ícones em docs/:', ', '.join(ICONES.values()))


if __name__ == '__main__':
    main()
