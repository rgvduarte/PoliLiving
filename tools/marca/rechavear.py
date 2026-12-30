#!/usr/bin/env python3
"""Atualiza as chaves de cache (?v=) dos capítulos das apresentações a partir do conteúdo dos ficheiros de media.

Cada capítulo tem chaves "img", "imgG", "imgM", "imgMG", "clip", "clipM", "vida", "vidaM", que são os 8 primeiros caracteres
do SHA1 do ficheiro (id.webp, id-g.webp, id-m.webp, id-m-g.webp, id.mp4, id-m.mp4, id-vida.mp4, id-vida-m.mp4).
A imagem de um capítulo pode vir de outro id ("imagem": ...), por isso a chave da imagem usa esse nome quando existe.

Uso: python3 tools/marca/rechavear.py docs/obra-pombal-7f3k/index.html [pasta de media]
"""
import hashlib, os, re, sys

SUFIXO = {'img': '.webp', 'imgG': '-g.webp', 'imgM': '-m.webp', 'imgMG': '-m-g.webp', 'clip': '.mp4', 'clipM': '-m.mp4', 'vida': '-vida.mp4', 'vidaM': '-vida-m.mp4'}


def main(pagina, media=None):
    base = os.path.dirname(pagina)
    media = media or (os.path.join(base, 'ficheiros', 'media') if os.path.isdir(os.path.join(base, 'ficheiros', 'media')) else os.path.join(base, 'media'))
    s = open(pagina, encoding='utf-8').read()
    cache, mudou = {}, 0

    def chave(nome):
        p = os.path.join(media, nome)
        if nome not in cache:
            cache[nome] = hashlib.sha1(open(p, 'rb').read()).hexdigest()[:8] if os.path.exists(p) else None
        return cache[nome]

    def troca(m):
        nonlocal mudou
        obj = m.group(0)
        cid = re.search(r'"id":"([a-z0-9-]+)"', obj).group(1)
        im = re.search(r'"imagem":"([a-z0-9-]+)"', obj)
        nome_img = im.group(1) if im else cid

        def k(mm):
            nonlocal mudou
            key, old = mm.group(1), mm.group(2)
            nome = (nome_img if key.startswith('img') else cid) + SUFIXO[key]
            h = chave(nome)
            if h and h != old:
                mudou += 1
                return f'"{key}":"{h}"'
            return mm.group(0)
        return re.sub(r'"(img|imgG|imgM|imgMG|clip|clipM|vida|vidaM)":"([0-9a-f]{8})"', k, obj)

    s2 = re.sub(r'\{"id":"[a-z0-9-]+"[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', troca, s)
    open(pagina, 'w', encoding='utf-8').write(s2)
    print(os.path.relpath(pagina), 'chaves mudadas:', mudou)


if __name__ == '__main__':
    main(*sys.argv[1:])
