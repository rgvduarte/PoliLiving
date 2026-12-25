"""gravar-webp.py <png> <destino.webp> <LxA> [<destino.webp> <LxA> ...]: um PNG para um ou mais WebP, com texto nítido."""
import os, sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
for nome, med in zip(sys.argv[2::2], sys.argv[3::2]):
    w, h = map(int, med.split('x'))
    q = im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)
    q.save(nome, 'WEBP', lossless=True, quality=100, method=6)
    print(f'  {os.path.basename(nome)} {w}x{h} {os.path.getsize(nome) // 1024} KB')
