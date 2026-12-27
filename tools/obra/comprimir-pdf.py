"""Imagens em JPEG com a largura ajustada ao tamanho a que cada uma está impressa (8 por página: 65 mm; 2 por página: 124 mm; 1: até 297 mm).
uso: comprime2.py in out qualidade factor   (factor 1 = 1100/1700/2600 px; 1.3 = 1400/2200/2880)"""
import sys
from pypdf import PdfWriter
from PIL import Image
src, dst, q, k = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
w = PdfWriter(clone_from=src); n = 0
for page in w.pages:
    fs = [f for f in page.images if f.indirect_reference is not None]
    larg = min(2880, round({8: 1100, 2: 1700}.get(len(fs), 2600) * k))
    for f in fs:
        obj = f.indirect_reference.get_object()
        if str(obj.get('/Filter')) in ('/DCTDecode', '/JPXDecode'): continue
        im = f.image
        if im.width * im.height < 150 * 150: continue
        if im.mode in ('RGBA', 'LA', 'P', 'PA'):
            im = im.convert('RGBA'); fundo = Image.new('RGB', im.size, (255, 255, 255)); fundo.paste(im, mask=im.split()[-1]); im = fundo
        im = im.convert('RGB')
        if im.width > larg: im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
        f.replace(im, quality=q); n += 1
w.write(dst); print('imagens trocadas', n)
