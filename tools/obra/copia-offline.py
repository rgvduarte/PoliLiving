# Cópia que abre sem internet: python3 -I copia-offline.py <saida.zip> [pasta da página]
# Pára se faltar algum ficheiro que a página pede, ou se houver uma ligação para fora que não esteja prevista. Os ficheiros a mais da pasta media não entram.
import base64, json, pathlib, re, sys, zipfile
P = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path(__file__).resolve().parents[2] / 'docs/obra-pombal-7f3k'; R = P.resolve().parent; T = 'PoliLiving-obra/'
CAPITULOS = 26
SITE = 'https://poli.living/'
PLATAFORMA = SITE + 'plataforma.html?perfil=administrador#edificio'
# O que se pode abrir com internet: as entidades parceiras e a plataforma
PREVISTAS = {'https://poliune.pt', 'https://arqinside.pt', 'https://buildity.pt', 'https://www.ulo.pt', 'https://www.vigobloco.pt', 'https://baupanel.pt', 'https://www.cm-pombal.pt', PLATAFORMA}
s = (P / 'index.html').read_text(encoding='utf-8')
D = json.loads(re.search(r'id="dados">(.*?)</script>', s, re.S).group(1)); dados = D['capitulos']; falta = []

# As imagens e os filmes dos capítulos, e as imagens que só aparecem num ponto
FIM = {'img': '.webp', 'clip': '.mp4', 'imgM': '-m.webp', 'clipM': '-m.mp4', 'vida': '-vida.mp4', 'vidaM': '-vida-m.mp4', 'imgG': '-g.webp', 'imgMG': '-m-g.webp'}
media = sorted({(c['id'] if k.startswith('clip') else c.get('imagemDe', c['id'])) + FIM[k] for c in dados + list(D.get('soltas', {}).values()) for k in FIM if c.get(k)})
falta += [c['id'] + ': sem imagem' for c in dados if not c.get('img') and not c.get('semImagem')]
# Os desenhos (plantas, parceiros, prazo) e o PDF das plantas, com o caminho que a página usa, sem a marca de versão
limpo = lambda u: u.split('?')[0]
for c in dados:
    if c.get('peca') and not all(D['pecas'].get(c['peca'], [''])): falta.append(c['id'] + ': faltam ficheiros do desenho')
pecas = sorted({limpo(u) for l in D['pecas'].values() for u in l if u} | {limpo(c['ligacao']['href']) for c in dados if c.get('ligacao') and not re.match(r'\.\./|https:', c['ligacao']['href'])})
falta += [f for f in ['media/' + m for m in media] + pecas if not (P / f).is_file()]
if falta or len(dados) != CAPITULOS: sys.exit('Cópia não feita. ' + str(len(dados)) + ' capítulos, em vez de ' + str(CAPITULOS) + '. Falta: ' + (', '.join(falta) or 'nada'))

letras = sorted(set(re.findall(r'\.\./fonts/([\w.-]+)', s)))
# As letras vão dentro da página: aberta do disco, o navegador pode recusar-se a lê-las à parte
s = re.sub(r'\s*<link rel="preload"[^>]*fonts/[^>]*>', '', s)
for f in letras: s = s.replace('../fonts/' + f, 'data:font/woff2;base64,' + base64.b64encode((R / 'fonts' / f).read_bytes()).decode())
s = re.sub(r'\s*<meta property="og:[^>]*>|\s*<link rel="canonical"[^>]*>', '', s)
s = s.replace('"href":"../plataforma.html', '"href":"' + SITE + 'plataforma.html')
pastas = sorted({f.split('/')[0] for f in pecas} | {'media'})
for q in pastas:
    s, n = re.subn(r'(["\'(`])' + q + '/', r'\1ficheiros/' + q + '/', s)
    assert n, 'a página não pede a pasta ' + q
textos = {f: (P / f).read_text(encoding='utf-8') for f in pecas if f.endswith(('.js', '.css'))}
fora = re.search(r'\.\./[\w.-]', s) or next((m for t in textos.values() for m in [re.search(r'(?:url\(|import|src=|fetch\()\s*["\']?(?:\.\./|https?:|//)', t)] if m), None)
assert not fora, 'há um caminho para fora da pasta: ' + fora.group(0)
# Fora daqui só as ligações previstas. O endereço da própria página serve ao código para as completar
ligacoes = {u.rstrip('/') for t in [s] + list(textos.values()) for u in re.findall(r'(?:https?:)?//[\w-]+(?:\.[\w-]+)+[^"\'\s)<>\\]*', t)} - {'http://www.w3.org/2000/svg', SITE + P.name}
assert ligacoes == PREVISTAS, 'ligações por prever: ' + str(sorted(ligacoes - PREVISTAS)) + ', em falta: ' + str(sorted(PREVISTAS - ligacoes))
assert not re.search(r'<(?:script|img|link|iframe|video|source)[^>]*(?:src|href)="(?:https?:)?//', s), 'a página pede um ficheiro à internet'

with zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_STORED) as z:
    z.writestr(T + 'Abrir apresentacao.html', s)
    for f in ['media/' + m for m in media] + pecas: z.write(P / f, T + 'ficheiros/' + f)
with zipfile.ZipFile(sys.argv[1]) as z:
    assert z.testzip() is None
    print(len(dados), 'capítulos,', len(media), 'ficheiros de media,', len(pecas), 'dos desenhos,', len(letras), 'letras,', len(ligacoes), 'ligações para fora,', round(pathlib.Path(sys.argv[1]).stat().st_size / 1e6, 1), 'MB')
