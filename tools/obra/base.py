"""Cena base do edifício PoliLiving para os clips e imagens da apresentação da obra.

CORRER
    <python com o módulo bpy 5.3> o_meu_script.py, com:
        import sys; sys.path.insert(0, '<repositório>/tools/obra')
        import base as B
        B.preparar('prova')
        ed = B.carregar_edificio()
        B.luz('tarde'); B.terreno()
        B.camara((19, -25, 1.3), (0, 0, 6.2), 28)
        B.gravar('/caminho/imagem.png')
    Provas prontas: python base.py --prova frente,canto,canto-esq,entrada,aereo,cobertura,betao,reboco,aluminio,vidro,laje,epoxi
        [--perfil prova] [--hora tarde] [--saida pasta] [--nome x] [--threads N] [--res LxA] [--amostras N] [--sem relva,arvores]
    Pasta de trabalho (geo.json e ativos descarregados): $POLI_OBRA ou tools/obra/.trabalho (fora do git).
    O que faltar é criado: geo.json por exportar-geometria.js (precisa de node) e os ativos CC0 pela rede.

EIXOS
    Projeto: x ao longo das fachadas, y para cima, z positivo para a frente da entrada. Blender: (x, -z, y).
    P(x, y, z) converte do projeto para Blender. A frente fica para -Y, a empena das casas T2 para +X.
    Terreno (passeio) a -0,37. Metros em tudo.

API
    preparar(perfil='prova', limpar=True, threads=None)
        Perfis (ver PERFIS): prova 640x360 a 16 amostras, media 1280x720 a 24, clip 1600x900 a 12, final 1920x1080 a 32,
        todos com amostragem adaptativa e remoção de ruído. threads=None usa 2 em 'prova' e 'media' e todos os núcleos em
        'clip' e 'final'. Devolve a cena: resolução e amostras podem mudar-se depois. Limpa a cena e a cache de materiais.
    carregar_edificio(interior=True, acabamentos=True) -> {grupo: {id: objeto}}
        Um objeto por caixa de geo.json, com o id original no nome e as propriedades id, grupo, papel, f, parte (e
        lado, fracao, indicativo quando existem). A origem de cada objeto é o centro da caixa do projeto.
        Grupos do projeto: estrutura, fachada, nucleo, interior, cobertura, pv, exterior.
        No piso 0 a fração 'T2-frente' é a casa mais pequena ao lado do átrio (um T1): o id diz só o quadrante.
        Grupos acrescentados: acabamento (teto-varanda-*, chao-varanda-*, paramento-varanda-*: peças finas que se
        escondem enquanto a obra está em tosco), fundacao (embasamento), luz (luz-*: pontos de luz interiores).
        As peças de pormenor (vidro, cortina, junta, consola) são filhas do objeto do projeto: movem-se com ele. Para esconder
        ou mostrar o conjunto usar mostrar(obj, sim, frame).
    peca(ed, id), pecas(ed, grupo=, papel=, f=, parte=, prefixo=) -> objeto, lista
    mostrar(obj, sim=True, frame=None)      esconde ou mostra o objeto e os filhos no render; com frame, grava o fotograma-chave
    materiais() -> {nome: material}         betao, betao_laje, junta, reboco, alu, rede, vedante, vidro, cortina,
                                            interior, epoxi, cobertura, pv, inox, luz, brita, passeio, asfalto, ...
    pintar(obj, nome_ou_material, slot=0)   troca o material só nesse objeto (as malhas são partilhadas)
    luz(hora='tarde', azimute=None, elevacao=None, exposicao=None)
        Horas: manha, tarde, fim_de_tarde, crepusculo. Céu real (HDRI) com o disco do sol cortado, mais uma luz de sol
        coerente com ele. azimute em graus, visto da fachada da entrada: 0 de frente, 90 do lado da empena T2, -90 da T1.
        O norte não está no projeto: a posição do sol é direção de arte, não simulação solar.
    terreno(relva=True, arvores=True, envolvente=True, rua=True, faixa=True) -> {nome: objeto}
        Faixa de brita, passeio, lancil, estrada, relva em geometria, arbustos, árvores, serra ao longe. Contexto neutro,
        não é o terreno real de Pombal.
    camara(pos, alvo, lente=35, vertical=None, foco=None, abertura=4) -> objeto câmara
        pos e alvo em coordenadas Blender. vertical=True mantém as prumadas direitas (desvio de objetiva, como em
        fotografia de arquitetura); por omissão liga-se quando a câmara está quase de nível.
    gravar(caminho) -> segundos             imagem PNG (ou JPG pela extensão)
    gravar_sequencia(pasta, ini, fim)       fotogramas PNG, com os dados persistentes ligados; salta os já feitos
    Peças reutilizáveis: caixa(...), Malha, textura(id), modelo(id, objetos).

TEMPO E MEMÓRIA (medido com 2 threads e a máquina partilhada; segundos de processador, dividir pelos núcleos livres)
    Cena pronta em 2 a 8 s, cerca de 720 objetos, 1,3 GB (pico de 2,2 GB com a remoção de ruído a 1920x1080).
    clip 1600x900 a 12 amostras: 140 s de processador, perto de 35 s com 4 núcleos livres. final 1920x1080 a 32
    amostras: cerca de 510 s nas vistas de frente e de canto e 620 s na de entrada, ou seja 130 a 160 s com 4 núcleos.
    Rede e vidro de perto são o que custa mais. Com a câmara parada num clip, use_border e use_crop_to_border na zona
    que muda poupam muito.

O QUE É DO PROJETO E O QUE NÃO É
    Do projeto: todas as medidas das caixas, consolas de 0,15 x 0,15 sob as lajes, empenas até -0,75, aro de 2 cm e folha
    de 8 cm nos vãos, à face da parede, duas águas a 3 % e caleiras. Caixa de acesso à cobertura pelas folhas 12, 13 e 16
    (ACESSO, corrige geo.json só nesta cena; a fila de painéis junto a ela recua PV_RECUO).
    Escolha de cena, não medida: malha da rede (quadrícula de 5 cm em barra de 5 x 15 mm), junta de 20 mm nas empenas,
    pingadeira, caixilho da porta, terreno, vegetação, cortinas, luzes, cor exata do betão, acabamento visível da
    cobertura, tampa da caixa de acesso (as folhas só desenham a gola de betão), cota da brita, casas com luz ao fim do dia e módulos dos painéis fotovoltaicos (indicativos).
    O projeto não desenha corrimão na rampa nem luminárias nas varandas: não estão na cena.
"""
import argparse, io, json, math, os, random, subprocess, sys, time, urllib.request, zipfile
import bpy
import numpy as np
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
OBRA = os.environ.get('POLI_OBRA') or os.path.join(AQUI, '.trabalho')
ATIVOS = os.path.join(OBRA, 'ativos')
GEO = os.path.join(OBRA, 'geo.json')

MALHA_PASSO, MALHA_FIO, MALHA_FUNDO = 0.05, 0.005, 0.015
JUNTA = 0.020
EMPENA_BASE = -0.75
CONSOLA = 0.15
TERRENO = -0.37
BRITA = 0.030                    # a brita fica 3 cm abaixo do passeio e encosta à face de baixo da laje

PERFIS = {
    'prova': dict(res=(640, 360), amostras=16, limiar=0.1, threads=2),
    'media': dict(res=(1280, 720), amostras=24, limiar=0.06, threads=2),
    'clip': dict(res=(1600, 900), amostras=12, limiar=0.1, threads=0),
    'final': dict(res=(1920, 1080), amostras=32, limiar=0.05, threads=0),
}

_mat, _geo = {}, None


def P(x, y, z):
    """Coordenadas do projeto (y para cima, z para a frente) em coordenadas Blender."""
    return (x, -z, y)


# ---------------------------------------------------------------- ficheiros

def _http(url):
    r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(r, timeout=300).read()


def _guardar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    tmp = '%s.%d.tmp' % (caminho, os.getpid())
    with open(tmp, 'wb') as f:
        f.write(dados)
    os.replace(tmp, caminho)


def textura(ident, res='1k'):
    """Caminhos {cor, altura, rugosidade} de uma textura CC0; descarrega se faltar."""
    pasta = os.path.join(ATIVOS, ident)
    alvo = {k: os.path.join(pasta, '%s_%s_%s.jpg' % (ident, k, res)) for k in ('cor', 'altura', 'rugosidade')}
    if all(os.path.exists(p) for p in alvo.values()):
        return alvo
    if ident[0].isupper():
        z = zipfile.ZipFile(io.BytesIO(_http('https://ambientcg.com/get?file=%s_%s-JPG.zip' % (ident, res.upper()))))
        for k, fim in (('cor', '_Color.jpg'), ('altura', '_Displacement.jpg'), ('rugosidade', '_Roughness.jpg')):
            _guardar(alvo[k], z.read([n for n in z.namelist() if n.endswith(fim)][0]))
    else:
        d = json.loads(_http('https://api.polyhaven.com/files/' + ident))
        for k, nome in (('cor', 'Diffuse'), ('altura', 'Displacement'), ('rugosidade', 'Rough')):
            _guardar(alvo[k], _http(d[nome][res]['jpg']['url']))
    return alvo


def _ceu(ident, res='4k'):
    p = os.path.join(ATIVOS, ident, '%s_%s.hdr' % (ident, res))
    if not os.path.exists(p):
        _guardar(p, _http(json.loads(_http('https://api.polyhaven.com/files/' + ident))['hdri'][res]['hdr']['url']))
    return p


def modelo(ident, nomes, res='1k'):
    """Objetos de um modelo CC0 (ficheiro .blend com as texturas ao lado), sem os ligar à cena."""
    pasta = os.path.join(ATIVOS, ident)
    blend = os.path.join(pasta, ident + '.blend')
    if not os.path.exists(blend):
        d = json.loads(_http('https://api.polyhaven.com/files/' + ident))['blend'][res]['blend']
        for rel, v in d.get('include', {}).items():
            _guardar(os.path.join(pasta, rel), _http(v['url']))
        _guardar(blend, _http(d['url']))
    with bpy.data.libraries.load(blend, link=False) as (_, para):
        para.objects = list(nomes)
    for o in para.objects:
        o.modifiers.clear()
        o.location = (0, 0, 0)
    return para.objects


# ---- mapas calculados uma vez a partir das texturas e guardados em ativos/gerados (muito mais rápidos do que ruído por nós)

def _campo(n, metros, menor, maior, expoente, semente):
    """Campo aleatório que se repete sem costura, com pormenor entre dois comprimentos (m), média 0 e desvio 1."""
    r = np.random.default_rng(semente)
    k = np.fft.fftfreq(n, metros / n)
    f = np.hypot(k[:, None], k[None, :])
    amp = np.where((f >= 1 / maior) & (f <= 1 / menor), np.maximum(f, 1e-9) ** -expoente, 0)
    c = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * amp).real
    return c / c.std()


def _cinzento(ident, n):
    """Textura em cinzento, reamostrada a n x n, com média 0 e desvio 1."""
    im = bpy.data.images.load(textura(ident)['cor'])
    im.scale(n, n)
    a = np.empty(n * n * 4, 'f')
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    g = a.reshape(n, n, 4)[:, :, :3].mean(2)
    return (g - g.mean()) / g.std()


def _discos(n, metros, quantos, r0, r1, semente):
    """Poros: máscara 0 a 1 com discos suaves de raio r0 a r1 (m)."""
    r = np.random.default_rng(semente)
    m, px = np.zeros((n, n)), metros / n
    for _ in range(quantos):
        q = r0 + (r1 - r0) * r.random() ** 3
        w = int(q / px) + 2
        cx, cy = r.uniform(0, n, 2)
        i, j = np.arange(int(cx) - w, int(cx) + w + 1), np.arange(int(cy) - w, int(cy) + w + 1)
        d = np.hypot((i[:, None] - cx) * r.uniform(0.7, 1), j[None, :] - cy) * px / q
        ix = np.ix_(i % n, j % n)
        m[ix] = np.maximum(m[ix], np.clip(1.6 * (1 - d), 0, 1))
    return m


def _mapa(nome):
    """Imagem EXR com R = fator de cor à volta de 1, G = relevo em milímetros, B = riscas verticais (desvio 1)."""
    p = os.path.join(ATIVOS, 'gerados', nome + '-v3.exr')
    if not os.path.exists(p):
        z = 0.0
        if nome == 'betao-macro':      # 4 m
            n = 1024
            cor = 1 + 0.028 * _cinzento('plastered_wall_04', n) + 0.040 * _campo(n, 4, 0.12, 4, 1.5, 1) + 0.016 * _campo(n, 4, 0.01, 0.1, 0.9, 2)
            alt, z = 0.45 * _campo(n, 4, 0.25, 2, 1.8, 3), _cinzento('Concrete042A', n)
        elif nome == 'betao-micro':    # 2,3 m: não é múltiplo do mapa largo, para os poros não se repetirem à vista
            n = 2048
            poros = _discos(n, 2.3, 800, 0.0012, 0.0056, 4)
            cor = (1 + 0.020 * _campo(n, 2.3, 0.003, 0.05, 0.8, 5)) * (1 - 0.50 * poros)
            alt = 0.035 * _campo(n, 2.3, 0.003, 0.02, 0.6, 6) - 1.3 * poros
        elif nome == 'reboco':         # 2 m
            n = 2048
            cor = 1 + 0.008 * _campo(n, 2, 0.05, 2, 1.4, 7) + 0.007 * _campo(n, 2, 0.003, 0.02, 0.4, 8)
            alt = 0.075 * _campo(n, 2, 0.0025, 0.010, 0.3, 9) + 0.25 * _campo(n, 2, 0.15, 1.0, 1.6, 10)
        elif nome == 'epoxi':          # 1 m
            n = 1024
            grao = _campo(n, 1, 0.0022, 0.006, 0.0, 11)
            cor = 1 + 0.012 * _campo(n, 1, 0.05, 1, 1.2, 12) + 0.030 * np.clip(grao, 0, 3)
            alt = 0.10 * np.clip(grao, -0.5, 3)
        elif nome == 'chao':           # 9 m: manchas largas para pavimentos e terreno
            n = 512
            cor, alt = 1 + 0.10 * _campo(n, 9, 0.2, 9, 1.35, 13).clip(-2, 2), 0.0
        a = np.ones((n, n, 4), 'f')
        a[:, :, 0], a[:, :, 1], a[:, :, 2] = cor, alt, z
        os.makedirs(os.path.dirname(p), exist_ok=True)
        im = bpy.data.images.new(nome, n, n, float_buffer=True, is_data=True)
        im.pixels.foreach_set(a.ravel())
        tmp = '%s.%d.exr' % (p, os.getpid())
        im.filepath_raw, im.file_format = tmp, 'OPEN_EXR'
        im.save()
        bpy.data.images.remove(im)
        os.replace(tmp, p)
    return p


def geometria():
    global _geo
    if _geo is None:
        if not os.path.exists(GEO) or 'dados' not in json.load(open(GEO, encoding='utf8')):
            subprocess.run(['node', os.path.join(AQUI, 'exportar-geometria.js'), GEO], check=True)
        _geo = json.load(open(GEO, encoding='utf8'))
    return _geo


# ---------------------------------------------------------------- cena

def preparar(perfil='prova', limpar=True, threads=None):
    p = PERFIS[perfil]
    if limpar:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _mat.clear()
        _cache.clear()
    s = bpy.context.scene
    r, c = s.render, s.cycles
    r.engine = 'CYCLES'
    c.device = 'CPU'
    r.resolution_x, r.resolution_y = p['res']
    r.resolution_percentage = 100
    r.fps = 30
    t = p['threads'] if threads is None else threads
    r.threads_mode = 'FIXED' if t else 'AUTO'
    if t:
        r.threads = t
    c.samples = p['amostras']
    c.use_adaptive_sampling = True
    c.adaptive_threshold = p['limiar']
    c.adaptive_min_samples = {'prova': 8, 'clip': 8}.get(perfil, 16)
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'FAST' if perfil in ('prova', 'clip') else 'ACCURATE'
    c.denoising_quality = 'BALANCED' if perfil in ('prova', 'clip') else 'HIGH'
    c.max_bounces = 7
    c.diffuse_bounces = 3
    c.glossy_bounces = 3
    c.transmission_bounces = 4
    c.transparent_max_bounces = 16
    c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    c.blur_glossy = 0.5
    c.use_light_tree = True
    c.pixel_filter_type = 'BLACKMAN_HARRIS'
    c.filter_width = 1.5
    r.use_persistent_data = False
    r.film_transparent = False
    v = s.view_settings
    v.view_transform = 'AgX'
    v.look = 'AgX - Medium High Contrast'
    r.image_settings.file_format = 'PNG'
    return s


def _colecao(nome):
    c = bpy.data.collections.get(nome)
    if c is None:
        c = bpy.data.collections.new(nome)
        bpy.context.scene.collection.children.link(c)
    return c


# ---------------------------------------------------------------- malhas

_cache = {}


class Malha:
    """Acumula caixas, tubos e perfis em eixos do projeto (x, y, z) e devolve uma malha Blender."""

    def __init__(self):
        self.v, self.f, self.m, self.s = [], [], [], []

    def _junta(self, v, f, m, suave=False):
        n = len(self.v)
        self.v += v
        self.f += [tuple(i + n for i in q) for q in f]
        self.m += [m] * len(f)
        self.s += [suave] * len(f)
        return self

    def caixa(self, x0, x1, y0, y1, z0, z1, b=0.0, m=0):
        """Caixa com chanfro b nas arestas; m é o número do material."""
        c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        h = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
        b = min(b, 0.45 * min(h) * 2)
        if b <= 0:
            v = [tuple(c[k] + s[k] * h[k] for k in range(3)) for s in _CANTOS]
            return self._junta(v, _FACES, m)
        v, idx = [], {}
        for s in _CANTOS:
            for e in range(3):
                idx[s, e] = len(v)
                v.append(tuple(c[k] + s[k] * (h[k] - (0 if k == e else b)) for k in range(3)))
        f = []
        for e in range(3):
            o = [k for k in range(3) if k != e]
            for sg in (-1, 1):
                q = []
                for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    s = [0, 0, 0]
                    s[e], s[o[0]], s[o[1]] = sg, a, d
                    q.append(idx[tuple(s), e])
                f.append(q)
            for a in (-1, 1):
                for d in (-1, 1):
                    s0, s1 = [0, 0, 0], [0, 0, 0]
                    s0[e], s1[e] = -1, 1
                    for s in (s0, s1):
                        s[o[0]], s[o[1]] = a, d
                    s0, s1 = tuple(s0), tuple(s1)
                    f.append([idx[s0, o[0]], idx[s1, o[0]], idx[s1, o[1]], idx[s0, o[1]]])
        for s in _CANTOS:
            f.append([idx[s, 0], idx[s, 1], idx[s, 2]])
        g = []
        for q in f:
            a, d, e = (np.array(v[q[k]]) for k in range(3))
            fora = np.mean([v[k] for k in q], axis=0) - c
            g.append(q if np.dot(np.cross(d - a, e - a), fora) > 0 else q[::-1])
        return self._junta(v, g, m)

    def tubo(self, a, b, r, n=6, m=0, tampas=False):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        v = [tuple(p + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w)) for p in (a, b) for k in range(n)]
        f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        self._junta(v, f, m, True)
        if tampas:
            self._junta(v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
        return self

    def perfil(self, pts, x0, x1, m=0):
        """Extrude ao longo de x um polígono (z, y)."""
        n = len(pts)
        area = sum(pts[k][0] * pts[(k + 1) % n][1] - pts[(k + 1) % n][0] * pts[k][1] for k in range(n))
        if area > 0:
            pts = pts[::-1]
        v = [(x, y, z) for x in (x0, x1) for z, y in pts]
        f = [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)]
        f = [q[::-1] for q in f]
        return self._junta(v, f + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)

    def plano(self, x0, x1, z0, z1, y, m=0):
        return self._junta([(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], [(0, 1, 2, 3)], m)

    def fazer(self, nome, slots=1, normais=False):
        me = bpy.data.meshes.new(nome)
        me.from_pydata([P(*v) for v in self.v], [], self.f)
        me.polygons.foreach_set('material_index', self.m)
        me.polygons.foreach_set('use_smooth', self.s)
        for _ in range(slots):
            me.materials.append(None)
        if normais:
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        me.update()
        return me


_CANTOS = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
_FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def _partilhada(chave, fazer):
    if chave not in _cache:
        _cache[chave] = fazer()
    return _cache[chave]


def _obj(nome, me, loc, mats, colecao, pai=None, rot=None, **props):
    """Objeto novo; materiais ligados ao objeto (não à malha, que pode ser partilhada)."""
    o = bpy.data.objects.new(nome, me)
    _colecao(colecao).objects.link(o)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    for k, m in enumerate(mats):
        o.material_slots[k].link = 'OBJECT'
        o.material_slots[k].material = materiais()[m] if isinstance(m, str) else m
    if pai is not None:
        o.parent = pai
    for k, v in props.items():
        if v is not None:
            o[k] = v
    return o


def caixa(nome, x, y, z, material, colecao='extra', chanfro=0.004, pai=None, **props):
    """Caixa solta em coordenadas do projeto ([min, max] em x, y e z). Com pai, x, y e z são relativos à origem dele."""
    d = [(q[1] - q[0]) / 2 for q in (x, y, z)]
    chave = ('caixa', chanfro) + tuple(round(v, 4) for v in d)
    me = _partilhada(chave, lambda: Malha().caixa(-d[0], d[0], -d[1], d[1], -d[2], d[2], chanfro).fazer(nome))
    return _obj(nome, me, P(*[(q[0] + q[1]) / 2 for q in (x, y, z)]), [material], colecao, pai, **props)


def _parede(lx, ly, lz, vaos):
    """Parede centrada na origem com vãos (a0, a1, y0, y1) no comprimento e altura, medidos do canto inferior."""
    comp, esp, troca = (lx, lz, False) if lx >= lz else (lz, lx, True)
    us = sorted({0.0, comp} | {round(q, 4) for v in vaos for q in v[:2]})
    ys = sorted({0.0, ly} | {round(q, 4) for v in vaos for q in v[2:]})
    livre = lambda i, j: 0 <= i < len(us) - 1 and 0 <= j < len(ys) - 1 and not any(
        v[0] - 1e-4 <= us[i] and us[i + 1] <= v[1] + 1e-4 and v[2] - 1e-4 <= ys[j] and ys[j + 1] <= v[3] + 1e-4 for v in vaos)
    m, h = Malha(), esp / 2

    def quad(*p):
        p = [(u - comp / 2, y - ly / 2, w) for u, y, w in p]
        m._junta([(w, y, u) if troca else (u, y, w) for u, y, w in p], [(0, 1, 2, 3)], 0)
    for i in range(len(us) - 1):
        for j in range(len(ys) - 1):
            if not livre(i, j):
                continue
            a, b, c, d = us[i], us[i + 1], ys[j], ys[j + 1]
            quad((a, c, h), (b, c, h), (b, d, h), (a, d, h))
            quad((b, c, -h), (a, c, -h), (a, d, -h), (b, d, -h))
            if not livre(i - 1, j):
                quad((a, c, -h), (a, c, h), (a, d, h), (a, d, -h))
            if not livre(i + 1, j):
                quad((b, c, h), (b, c, -h), (b, d, -h), (b, d, h))
            if not livre(i, j - 1):
                quad((a, c, -h), (b, c, -h), (b, c, h), (a, c, h))
            if not livre(i, j + 1):
                quad((a, d, h), (b, d, h), (b, d, -h), (a, d, -h))
    return m.fazer('parede', normais=True)


GUARDA = os.environ.get('POLI_GUARDA', 'barras')       # 'barras': perfis verticais (decisão do cliente de 30 dez 2026); 'malha': a rede anterior
BARRA, BARRA_VAO = 0.03, 0.11                           # perfil 30 x 30 mm; vão livre máximo entre perfis (guarda que uma criança não trepa nem atravessa)


def _barras(comp, alt, esp, montantes):
    """Painel de guarda em x (centrado): travessas em cima e em baixo, montantes à frente dos postes e perfis verticais de alumínio,
    30 x 30 mm, com vão livre até 11 cm. Sem elementos horizontais entre as travessas: não dá pé para trepar."""
    m, a, h, q = Malha(), comp / 2, alt / 2, 0.025
    m.caixa(-a, a, h - q, h, -esp / 2, esp / 2, 0.002, 1)
    m.caixa(-a, a, -h, -h + q, -esp / 2, esp / 2, 0.002, 1)
    for u in montantes:
        for lado in (-1, 1):
            c = u + lado * 0.0135
            if -a + 0.01 < c < a - 0.01:
                m.caixa(c - 0.0115, c + 0.0115, -h + q, h - q, -esp / 2, esp / 2, 0.002, 1)
    n = max(1, math.ceil((comp - BARRA) / (BARRA_VAO + BARRA)))
    r = BARRA / 2
    for k in range(1, n):
        u = -a + k * comp / n
        if any(abs(u - v) < 0.04 for v in montantes):
            continue
        m.caixa(u - r, u + r, -h + q, h - q, -esp / 2, esp / 2, 0.002, 1)
    return m


def _rede_malha(comp, alt, esp, montantes):
    """Painel de rede em x (centrado): travessas em cima e em baixo, montantes à frente dos postes, quadrícula de barra chata."""
    m, a, h, q = Malha(), comp / 2, alt / 2, 0.025
    m.caixa(-a, a, h - q, h, -esp / 2, esp / 2, 0.002, 1)
    m.caixa(-a, a, -h, -h + q, -esp / 2, esp / 2, 0.002, 1)
    for u in montantes:
        for lado in (-1, 1):
            c = u + lado * 0.0135
            if -a + 0.01 < c < a - 0.01:
                m.caixa(c - 0.0115, c + 0.0115, -h + q, h - q, -esp / 2, esp / 2, 0.002, 1)
    r, f = MALHA_FIO / 2, MALHA_FUNDO / 2
    n = int(round(comp / MALHA_PASSO))
    for k in range(n):
        u = -a + (k + 0.5) * comp / n
        m.caixa(u - r, u + r, -h + 0.01, h - 0.01, -f, f, 0.0008)
    n = int(round(alt / MALHA_PASSO))
    for k in range(n):
        y = -h + (k + 0.5) * alt / n
        m.caixa(-a + 0.002, a - 0.002, y - r, y + r, -f + 0.0005, f - 0.0005, 0.0008)
    return m


_rede = _barras if GUARDA == 'barras' else _rede_malha


def _vao(larg, alt, porta=False):
    """Caixilho e vidro duplo, centrados na caixa do projeto. Aro de 2 cm e folha de 8 cm à face da parede (folha 3)."""
    m, a, h = Malha(), larg / 2, alt / 2
    fora, dentro = -0.018, -0.068

    def aro(l0, l1, z0, z1, b, mt):
        m.caixa(-a + l0, -a + l1, -h + l0 * (not porta or l0 > 0.02), h - l0, z0, z1, b, mt)
        m.caixa(a - l1, a - l0, -h + l0 * (not porta or l0 > 0.02), h - l0, z0, z1, b, mt)
        m.caixa(-a + l1, a - l1, h - l1, h - l0, z0, z1, b, mt)
        m.caixa(-a + l1, a - l1, -h + l0, -h + l1, z0, z1, b, mt)
    aro(0, 0.020, dentro, fora, 0.0015, 0)
    aro(0.018, 0.026, dentro + 0.01, fora - 0.02, 0, 1)
    aro(0.0235, 0.100, dentro + 0.002, fora - 0.004, 0.002, 0)
    aro(0.099, 0.104, dentro + 0.008, fora - 0.012, 0, 1)
    aro(0.103, 0.113, -0.056, -0.041, 0, 0)
    m.caixa(-a, a, -h, -h + 0.012, dentro, 0.012, 0.002, 0)
    for z in (-0.040, -0.057):
        m._junta([(-a + 0.1, -h + 0.1, z), (a - 0.1, -h + 0.1, z), (a - 0.1, h - 0.1, z), (-a + 0.1, h - 0.1, z)], [(0, 1, 2, 3)], 2)
    if porta:
        for z0, z1 in ((fora - 0.004, 0.045), (dentro, dentro - 0.06)):
            x = a - 0.062
            m.tubo((x, -0.62, z1), (x, 0.58, z1), 0.014, 14, 3, True)
            for y in (-0.42, 0.38):
                m.tubo((x, y, z0), (x, y, z1), 0.009, 10, 3)
    else:
        x = a - 0.055
        m.caixa(x - 0.014, x + 0.014, -0.32, -0.18, dentro - 0.008, dentro, 0.002, 3)
        m.caixa(x - 0.10, x + 0.010, -0.258, -0.240, dentro - 0.05, dentro - 0.034, 0.004, 3)
        m.caixa(x - 0.008, x + 0.008, -0.257, -0.241, dentro - 0.04, dentro, 0, 3)
    return m.fazer('vao', 4)


def _cortina(x0, x1, y0, y1, semente):
    """Cortinado leve com pregas irregulares."""
    rnd = np.random.default_rng(semente)
    n = max(24, int((x1 - x0) / 0.012))
    t = np.linspace(0, 1, n)
    fase = np.cumsum(rnd.uniform(0.6, 1.4, n)) * 2 * math.pi * 0.012 / 0.105 * ((x1 - x0) / 0.012 / n)
    alturas = np.linspace(0, 1, 7)
    v, f = [], []
    onda2 = np.cumsum(rnd.normal(0, 0.05, n))
    for q in alturas:
        amp = 0.018 + 0.020 * (1 - q)
        for k in range(n):
            v.append((x0 + (x1 - x0) * t[k] + 0.008 * math.sin(fase[k] * 0.5) * (1 - q), y0 + (y1 - y0) * q,
                      amp * math.sin(fase[k] + 0.25 * math.sin(3 * q + onda2[k]))))
    for j in range(len(alturas) - 1):
        for k in range(n - 1):
            i = j * n + k
            f.append((i, i + 1, i + n + 1, i + n))
    return Malha()._junta(v, f, 0, True).fazer('cortina')


def _painel_pv(comp, larg, esp):
    """Mesa de painéis fotovoltaicos: 7 módulos com aro de alumínio (disposição indicativa)."""
    m, n = Malha(), 7
    passo = comp / n
    for k in range(n):
        a, b = -comp / 2 + k * passo + 0.008, -comp / 2 + (k + 1) * passo - 0.008
        for x0, x1, z0, z1 in ((a, a + 0.03, -larg / 2, larg / 2), (b - 0.03, b, -larg / 2, larg / 2),
                               (a + 0.03, b - 0.03, -larg / 2, -larg / 2 + 0.03), (a + 0.03, b - 0.03, larg / 2 - 0.03, larg / 2)):
            m.caixa(x0, x1, esp / 2 - 0.035, esp / 2, z0, z1, 0.0015, 1)
        m.plano(a + 0.03, b - 0.03, -larg / 2 + 0.03, larg / 2 - 0.03, esp / 2 - 0.003, 0)
        m.caixa(a + 0.03, b - 0.03, esp / 2 - 0.009, esp / 2 - 0.005, -larg / 2 + 0.03, larg / 2 - 0.03, 0, 2)
    for z in (-larg / 4, larg / 4):
        m.caixa(-comp / 2, comp / 2, -esp / 2 - 0.02, esp / 2 - 0.036, z - 0.02, z + 0.02, 0.002, 1)
    return m.fazer('pv', 3)


# ---------------------------------------------------------------- materiais

class _Nos:
    """Ajuda a escrever materiais por nós em poucas linhas."""

    def __init__(self, arvore):
        self.t = arvore

    def no(self, tipo, ent=None, **props):
        n = self.t.nodes.new(tipo)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (ent or {}).items():
            e = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, e)
            elif isinstance(v, (tuple, list)) and len(v) == 3 and e.type == 'RGBA':
                e.default_value = (*v, 1)
            else:
                e.default_value = v
        return n

    def conta(self, op, a, b=0.0, c=0.0):
        return self.no('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op).outputs[0]

    def faixa(self, v, a, b, c, d):
        return self.no('ShaderNodeMapRange', {'Value': v, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}).outputs[0]

    def ruido(self, co, escala, detalhe=3.0, rug=0.5):
        return self.no('ShaderNodeTexNoise', {'Vector': co, 'Scale': escala, 'Detail': detalhe, 'Roughness': rug}).outputs[0]

    def vezes(self, cor, f):
        """Cor (tuplo ou ligação) vezes fator."""
        if isinstance(cor, tuple):
            cor = self._rgb(cor)
        return self.no('ShaderNodeVectorMath', {0: cor, 'Scale': f}, operation='SCALE').outputs[0]

    def _rgb(self, c):
        n = self.t.nodes.new('ShaderNodeRGB')
        n.outputs[0].default_value = (*c, 1)
        return n.outputs[0]

    def mistura(self, f, a, b):
        n = self.no('ShaderNodeMix', data_type='RGBA')
        for k, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[k])
            else:
                n.inputs[k].default_value = (*v, 1) if isinstance(v, tuple) else v
        return n.outputs[2]

    def imagem(self, caminho, co, cor=False, caixa=True):
        im = bpy.data.images.load(caminho, check_existing=True)
        im.colorspace_settings.name = 'sRGB' if cor else 'Non-Color'
        n = self.no('ShaderNodeTexImage', {'Vector': co}, projection='BOX' if caixa else 'FLAT')
        n.image = im
        if caixa:
            n.projection_blend = 0.15
        return n.outputs[0]


def _novo(nome):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    n = _Nos(m.node_tree)
    return m, n, n.no('ShaderNodeOutputMaterial')


def _principal(n, saida, simples=None, longe=None, dist=(11.0, 16.0), **ent):
    """Liga um Principled à saída. Dois atalhos de tempo, sem efeito visível: com longe=cor, a partir de dist (m, à câmara)
    o relevo, que já é menor do que um píxel, deixa de se calcular; com simples=cor, os ressaltos difusos usam só essa cor."""
    b = n.no('ShaderNodeBsdfPrincipled', {k.replace('_', ' '): v for k, v in ent.items()})
    fim = b.outputs[0]
    if longe is not None:
        d = n.no('ShaderNodeBsdfDiffuse', {0: longe, 1: 0.6})
        fim = n.no('ShaderNodeMixShader', {0: n.faixa(n.no('ShaderNodeCameraData').outputs['View Distance'], *dist, 0, 1), 1: fim, 2: d.outputs[0]}).outputs[0]
    if simples:
        d = n.no('ShaderNodeBsdfDiffuse', {0: simples})
        fim = n.no('ShaderNodeMixShader', {0: n.no('ShaderNodeLightPath').outputs['Is Diffuse Ray'], 1: fim, 2: d.outputs[0]}).outputs[0]
    n.t.links.new(fim, saida.inputs[0])
    return b


def _estatistica(caminho):
    """Média e desvio do cinzento da textura, em valor linear do ficheiro (para usar só a variação)."""
    im = bpy.data.images.load(caminho, check_existing=True)
    a = np.empty(im.size[0] * im.size[1] * 4, 'f')
    im.pixels.foreach_get(a)
    g = a.reshape(-1, 4)[::7, :3].mean(1)
    return float(g.mean()), float(g.std()) + 1e-4


def _coordenadas(n):
    """Coordenadas em metros presas ao objeto, com deslocação diferente em cada peça."""
    r = n.no('ShaderNodeObjectInfo').outputs['Random']
    d = n.no('ShaderNodeCombineXYZ', {0: n.conta('MULTIPLY', r, 37.0), 1: n.conta('MULTIPLY', r, 71.0), 2: n.conta('MULTIPLY', r, 53.0)})
    co = n.no('ShaderNodeTexCoord').outputs['Object']
    return n.no('ShaderNodeVectorMath', {0: co, 1: d.outputs[0]}, operation='ADD').outputs[0], r


def _escala(n, co, s):
    v = s if isinstance(s, tuple) else (s, s, s)
    return n.no('ShaderNodeVectorMath', {0: co, 1: v}, operation='MULTIPLY').outputs[0]


def _variacao(n, ident, co, metros, forca, caixa=False):
    """Só a variação de claro e escuro de uma textura, à volta de 1."""
    cam = textura(ident)['cor']
    im = n.imagem(cam, _escala(n, co, tuple(1 / v for v in metros) if isinstance(metros, tuple) else 1 / metros), caixa=caixa)
    bw = n.no('ShaderNodeRGBToBW', {0: im}).outputs[0]
    im2 = bpy.data.images.load(cam, check_existing=True)
    med, dp = _estatistica(cam)
    return n.faixa(bw, med - 3 * dp, med + 3 * dp, 1 - forca, 1 + forca)


def _mapeado(n, nome, co, metros):
    """(fator de cor, relevo em metros, riscas) de um mapa gerado."""
    q = n.no('ShaderNodeSeparateColor', {0: n.imagem(_mapa(nome), _escala(n, co, 1 / metros))})
    return q.outputs[0], n.conta('MULTIPLY', q.outputs[1], 0.001), q.outputs[2]


def _relevo(n, alt, forca=1.0):
    return n.no('ShaderNodeBump', {'Height': alt, 'Strength': forca, 'Distance': 1.0}).outputs[0]


def _betao(nome, cor, peca=0.05, riscas=0.03, rug=0.82, forca=1.0):
    """Betão pré-fabricado liso: manchas largas, poros pequenos, riscas verticais leves e tom diferente por peça."""
    m, n, s = _novo(nome)
    co, r = _coordenadas(n)
    fa, ha, ri = _mapeado(n, 'betao-macro', co, 4.0)
    fb, hb, _ = _mapeado(n, 'betao-micro', co, 2.3)
    fa = n.conta('MULTIPLY', fa, n.faixa(r, 0, 1, 1 - peca, 1 + peca))
    if riscas:
        fa = n.conta('MULTIPLY', fa, n.conta('MULTIPLY_ADD', ri, riscas, 1.0))
    f = n.conta('MULTIPLY', fa, fb)
    _principal(n, s, cor, n.vezes(cor, fa), Base_Color=n.vezes(cor, f), Roughness=n.faixa(f, 0.8, 1.2, rug + 0.08, rug - 0.08), Normal=_relevo(n, n.conta('ADD', ha, hb), forca), Specular_IOR_Level=0.35)
    return m


def _tinta(nome, cor, forca=1.0, peca=0.012, rug=0.92, mapa='reboco', metros=2.0):
    """Reboco ou parede pintada mate: grão de talocha fino e ondulação quase invisível."""
    m, n, s = _novo(nome)
    co, r = _coordenadas(n)
    f, h, _ = _mapeado(n, mapa, co, metros)
    t = n.faixa(r, 0, 1, 1 - peca, 1 + peca)
    f = n.conta('MULTIPLY', f, t)
    _principal(n, s, cor, n.vezes(cor, t), Base_Color=n.vezes(cor, f), Roughness=rug, Normal=_relevo(n, h, forca), Specular_IOR_Level=0.25)
    return m


def _aluminio(nome, cor, rug):
    m, n, s = _novo(nome)
    r = n.no('ShaderNodeObjectInfo').outputs['Random']
    ru = n.faixa(r, 0, 1, rug - 0.03, rug + 0.03)
    _principal(n, s, Base_Color=n.vezes(cor, n.faixa(r, 0, 1, 0.965, 1.035)), Metallic=1.0, Roughness=ru)
    return m


def _simples(nome, cor, rug=0.6, metal=0.0, **k):
    m, n, s = _novo(nome)
    _principal(n, s, Base_Color=cor, Roughness=rug, Metallic=metal, **k)
    return m


def _vidro(nome):
    """Chapa de vidro fina: reflexo de Fresnel nas duas faces, ligeira cor e ondulação; deixa passar a luz do sol."""
    m, n, s = _novo(nome)
    co, r = _coordenadas(n)
    b = n.no('ShaderNodeBump', {'Height': n.ruido(co, 1.1, 0), 'Strength': 0.10, 'Distance': 0.01})
    # Fresnel pela aproximação de Schlick, igual dos dois lados: o nó Fresnel daria reflexão total por dentro e o sol não entrava
    ang = n.no('ShaderNodeVectorMath', {0: n.no('ShaderNodeNewGeometry').outputs['Incoming'], 1: b.outputs[0]}, operation='DOT_PRODUCT').outputs['Value']
    fr = n.conta('POWER', n.conta('SUBTRACT', 1.0, n.conta('MINIMUM', n.conta('ABSOLUTE', ang), 1.0)), 5.0)
    fr = n.conta('MINIMUM', n.conta('MULTIPLY_ADD', fr, 0.92, 0.08), 1.0)
    t = n.no('ShaderNodeBsdfTransparent', {0: (0.935, 0.952, 0.945)})
    g = n.no('ShaderNodeBsdfAnisotropic', {'Color': (0.96, 0.98, 0.98), 'Roughness': 0.0, 'Normal': b.outputs[0]})
    x = n.no('ShaderNodeMixShader', {0: fr, 1: t.outputs[0], 2: g.outputs[0]})
    n.t.links.new(x.outputs[0], s.inputs[0])
    return m


def _tecido(nome, cor):
    m, n, s = _novo(nome)
    d = n.no('ShaderNodeBsdfDiffuse', {0: cor})
    t = n.no('ShaderNodeBsdfTranslucent', {0: cor})
    v = n.no('ShaderNodeBsdfTransparent')
    a = n.no('ShaderNodeMixShader', {0: 0.45, 1: d.outputs[0], 2: t.outputs[0]})
    b = n.no('ShaderNodeMixShader', {0: 0.18, 1: a.outputs[0], 2: v.outputs[0]})
    n.t.links.new(b.outputs[0], s.inputs[0])
    return m


def _pv(nome):
    """Vidro escuro com a quadrícula das células (6 x 12 por módulo de 8/7 x 2 m)."""
    m, n, s = _novo(nome)
    co = n.no('ShaderNodeSeparateXYZ', {0: n.no('ShaderNodeTexCoord').outputs['Object']})
    passo = 8.0 / 7
    ux = n.conta('WRAP', n.conta('ADD', co.outputs[0], 4.0), passo, 0.0)
    cel, fio = (passo - 0.076) / 6, (2.0 - 0.06) / 12
    lx = n.conta('PINGPONG', n.conta('SUBTRACT', ux, 0.038), cel / 2)
    ly = n.conta('PINGPONG', n.conta('ADD', co.outputs[1], 0.97), fio / 2)
    linha = n.conta('MAXIMUM', n.conta('LESS_THAN', lx, 0.0022), n.conta('LESS_THAN', ly, 0.0022))
    barra = n.conta('LESS_THAN', n.conta('PINGPONG', n.conta('SUBTRACT', ux, 0.038), cel / 18), 0.0006)
    c = n.mistura(barra, (0.012, 0.014, 0.020), (0.022, 0.025, 0.032))
    c = n.mistura(linha, c, (0.034, 0.037, 0.046))
    _principal(n, s, Base_Color=c, Roughness=0.10, Specular_IOR_Level=0.35)
    return m


def _solo(nome, ident, metros, cor, forca=0.35, rug=0.9, relevo=0.6, dist=0.01, manchas=0.08):
    """Material de chão a partir da variação de uma textura, com cor própria."""
    m, n, s = _novo(nome)
    co = n.no('ShaderNodeTexCoord').outputs['Object']
    f = _variacao(n, ident, co, metros, forca)
    q = n.no('ShaderNodeSeparateColor', {0: n.imagem(_mapa('chao'), _escala(n, co, 1 / 9.0), caixa=False)}).outputs[0]
    f = n.conta('MULTIPLY', f, n.faixa(q, 0.8, 1.2, 1 - 2 * manchas, 1 + 2 * manchas))
    alt = n.imagem(textura(ident)['altura'], _escala(n, co, 1 / metros), caixa=False)
    b = n.no('ShaderNodeBump', {'Height': alt, 'Strength': relevo, 'Distance': dist})
    c = n.vezes(cor, f)
    _principal(n, s, cor, c, (26.0, 40.0), Base_Color=c, Roughness=rug, Normal=b.outputs[0], Specular_IOR_Level=0.3)
    return m


def _lajetas(nome, cor, comp=0.40, larg=0.20):
    """Passeio em lajetas de betão com junta fina."""
    m, n, s = _novo(nome)
    co = n.no('ShaderNodeTexCoord').outputs['Object']
    t = n.no('ShaderNodeTexBrick', {'Vector': co, 'Scale': 1.0, 'Mortar Size': 0.0028, 'Mortar Smooth': 0.3, 'Brick Width': comp, 'Row Height': larg,
                                    'Color1': (0.90, 0.90, 0.90), 'Color2': (1.10, 1.10, 1.10), 'Mortar': (0.45, 0.45, 0.45), 'Bias': 0.0}, offset=0.5)
    f = n.no('ShaderNodeRGBToBW', {0: t.outputs[0]}).outputs[0]
    f = n.conta('MULTIPLY', f, _variacao(n, 'Concrete047A', co, 1.7, 0.22))
    q = n.no('ShaderNodeSeparateColor', {0: n.imagem(_mapa('chao'), _escala(n, co, 1 / 9.0), caixa=False)}).outputs[0]
    f = n.conta('MULTIPLY', f, n.faixa(q, 0.8, 1.2, 0.88, 1.10))
    alt = n.conta('ADD', n.conta('MULTIPLY', t.outputs[1], -0.003), n.conta('MULTIPLY', n.imagem(textura('Concrete047A')['altura'], _escala(n, co, 1 / 1.7), caixa=False), 0.0025))
    b = n.no('ShaderNodeBump', {'Height': alt, 'Strength': 1.0, 'Distance': 1.0})
    c = n.vezes(cor, f)
    _principal(n, s, cor, c, (18.0, 28.0), Base_Color=c, Roughness=0.88, Normal=b.outputs[0], Specular_IOR_Level=0.3)
    return m


def _folha(nome, a, b):
    """Relva: cor por lâmina, com luz a atravessar."""
    m, n, s = _novo(nome)
    r = n.no('ShaderNodeNewGeometry').outputs['Random Per Island']
    q = n.no('ShaderNodeObjectInfo').outputs['Random']
    c = n.mistura(r, a, b)
    c = n.vezes(c, n.faixa(q, 0, 1, 0.82, 1.15))
    d = n.no('ShaderNodeBsdfDiffuse', {0: c})
    t = n.no('ShaderNodeBsdfTranslucent', {0: c})
    x = n.no('ShaderNodeMixShader', {0: 0.4, 1: d.outputs[0], 2: t.outputs[0]})
    n.t.links.new(x.outputs[0], s.inputs[0])
    return m


def _serra(nome):
    """Encosta distante com bruma: a cor vai para o tom do horizonte com a distância."""
    m, n, s = _novo(nome)
    co = n.no('ShaderNodeTexCoord').outputs['Object']
    c = n.mistura(n.faixa(n.ruido(co, 0.011, 6, 0.6), 0.42, 0.58, 0, 1), (0.040, 0.062, 0.022), (0.095, 0.100, 0.042))
    c = n.vezes(c, n.faixa(n.ruido(co, 0.12, 3, 0.7), 0.3, 0.7, 0.6, 1.35))
    copa = n.no('ShaderNodeTexVoronoi', {'Vector': co, 'Scale': 0.16}).outputs['Distance']
    mata = n.conta('MULTIPLY', n.faixa(copa, 0.35, 0.6, 1, 0), n.faixa(n.ruido(co, 0.006, 3), 0.47, 0.53, 0, 1))
    c = n.mistura(mata, c, (0.018, 0.030, 0.012))
    d = n.no('ShaderNodeBsdfDiffuse', {0: c})
    e = n.no('ShaderNodeEmission', {0: (0.55, 0.66, 0.82), 1: 0.45})
    e.name = 'bruma'
    dist = n.no('ShaderNodeCameraData').outputs['View Distance']
    # expoente 1,5: quase sem bruma até 200 m (vistas aéreas), cerca de 40 % a 1 km
    f = n.conta('SUBTRACT', 1.0, n.conta('EXPONENT', n.conta('MULTIPLY', n.conta('POWER', n.conta('MULTIPLY', dist, 1 / 1500.0), 1.5), -1.0)))
    x = n.no('ShaderNodeMixShader', {0: f, 1: d.outputs[0], 2: e.outputs[0]})
    n.t.links.new(x.outputs[0], s.inputs[0])
    return m


def _luz_int(nome):
    m, n, s = _novo(nome)
    e = n.no('ShaderNodeEmission', {0: (1.0, 0.72, 0.44), 1: 0.0})
    e.name = 'emissao'
    n.t.links.new(e.outputs[0], s.inputs[0])
    return m


def _planta(nome, ident, ficheiro, translucido=0.0, tom=(1, 1, 1)):
    """Casca ou folhagem de um modelo CC0 com um material leve: cor da textura e luz a atravessar a folha."""
    m, n, s = _novo(nome)
    pasta = os.path.join(ATIVOS, ident, 'textures')
    c = n.imagem(os.path.join(pasta, ficheiro), n.no('ShaderNodeTexCoord').outputs['UV'], True, False)
    # cada planta tem o seu tom, do mais seco e amarelado ao mais verde e escuro
    r = n.no('ShaderNodeObjectInfo').outputs['Random']
    v = n.no('ShaderNodeCombineXYZ', {0: n.faixa(r, 0, 1, 1.22, 0.72), 1: n.faixa(r, 0, 1, 1.12, 0.86), 2: n.faixa(r, 0, 1, 0.80, 0.98)}).outputs[0]
    c = n.no('ShaderNodeVectorMath', {0: n.no('ShaderNodeVectorMath', {0: c, 1: tom}, operation='MULTIPLY').outputs[0], 1: v}, operation='MULTIPLY').outputs[0]
    fim = n.no('ShaderNodeBsdfDiffuse', {0: c}).outputs[0]
    if translucido:
        t = n.no('ShaderNodeBsdfTranslucent', {0: n.no('ShaderNodeVectorMath', {0: c, 1: (1.15, 1.2, 0.6)}, operation='MULTIPLY').outputs[0]})
        fim = n.no('ShaderNodeMixShader', {0: translucido, 1: fim, 2: t.outputs[0]}).outputs[0]
    n.t.links.new(fim, s.inputs[0])
    return m


_RECEITAS = {
    'betao': lambda k: _betao(k, (0.236, 0.236, 0.232), peca=0.055, riscas=0.035),
    'betao_laje': lambda k: _betao(k, (0.285, 0.283, 0.275), peca=0.03, riscas=0.0),
    'betao_exterior': lambda k: _betao(k, (0.215, 0.212, 0.203), peca=0.03, riscas=0.0, rug=0.88, forca=1.6),
    'junta': lambda k: _simples(k, (0.030, 0.030, 0.030), 0.85),
    'reboco': lambda k: _tinta(k, (0.80, 0.79, 0.765)),
    'interior': lambda k: _simples(k, (0.70, 0.69, 0.67), 0.9),
    'alu': lambda k: _aluminio(k, (0.60, 0.61, 0.62), 0.38),
    'rede': lambda k: _aluminio(k, (0.57, 0.58, 0.59), 0.44),
    'inox': lambda k: _simples(k, (0.60, 0.59, 0.57), 0.28, 1.0),
    'vedante': lambda k: _simples(k, (0.018, 0.018, 0.018), 0.6),
    'vidro': _vidro,
    'cortina': lambda k: _tecido(k, (0.82, 0.80, 0.76)),
    'epoxi': lambda k: _tinta(k, (0.265, 0.268, 0.265), rug=0.58, mapa='epoxi', metros=1.0),
    'cobertura': lambda k: _solo(k, 'Asphalt031', 1.3, (0.30, 0.297, 0.285), 0.22, 0.95, 0.35, 0.004, 0.06),
    'pv': _pv,
    'pv_aro': lambda k: _simples(k, (0.030, 0.031, 0.034), 0.45, 0.6),
    'tampa': lambda k: _simples(k, (0.27, 0.275, 0.28), 0.62),
    'pv_costas': lambda k: _simples(k, (0.5, 0.5, 0.5), 0.6),
    'luz': _luz_int,
    'brita': lambda k: _solo(k, 'ganges_river_pebbles', 1.4, (0.20, 0.19, 0.175), 0.6, 0.85, 1.0, 0.03),
    'pedra': lambda k: _pedra(k, (0.30, 0.285, 0.265)),
    'passeio': lambda k: _lajetas(k, (0.225, 0.217, 0.205)),
    'lancil': lambda k: _betao(k, (0.255, 0.25, 0.24), peca=0.05, riscas=0.0, rug=0.9),
    'asfalto': lambda k: _solo(k, 'Asphalt031', 1.6, (0.070, 0.070, 0.072), 0.45, 0.88, 0.8, 0.006, 0.14),
    'marcacao': lambda k: _solo(k, 'Asphalt031', 1.6, (0.55, 0.55, 0.53), 0.25, 0.8, 0.5, 0.004),
    'relva': lambda k: _solo(k, 'Grass004', 1.4, (0.050, 0.066, 0.022), 0.5, 1.0, 0.8, 0.03, 0.2),
    'relva_folha': lambda k: _folha(k, (0.060, 0.105, 0.022), (0.135, 0.165, 0.050)),
    'prado': lambda k: _solo(k, 'Grass004', 3.1, (0.085, 0.092, 0.036), 0.4, 1.0, 0.6, 0.05, 0.35),
    'serra': _serra,
    'arvore_a_folha': lambda k: _planta(k, 'tree_small_02', 'tree_small_02_leaves_diff_1k.png', 0.40, (0.72, 0.74, 0.70)),
    'arvore_a_ramo': lambda k: _planta(k, 'tree_small_02', 'tree_small_02_diff_1k.jpg', 0, (0.8, 0.8, 0.8)),
    'arvore_b_folha': lambda k: _planta(k, 'island_tree_02', 'island_tree_02_leaves_diff_1k.png', 0.40, (0.80, 0.84, 0.75)),
    'arvore_b_ramo': lambda k: _planta(k, 'island_tree_02', 'island_tree_02_diff_1k.jpg'),
    'arbusto_folha': lambda k: _planta(k, 'searsia_lucida', 'searsia_lucida_diff_1k.jpg', 0.35),
    'arbusto_ramo': lambda k: _planta(k, 'searsia_lucida', 'searsia_lucida_diff_1k.jpg'),
}


def _pedra(nome, cor):
    m, n, s = _novo(nome)
    r = n.no('ShaderNodeNewGeometry').outputs['Random Per Island']
    d = n.no('ShaderNodeBsdfDiffuse', {0: n.vezes(cor, n.faixa(r, 0, 1, 0.55, 1.45))})
    n.t.links.new(d.outputs[0], s.inputs[0])
    return m


def materiais(*nomes):
    """Materiais do exterior, por nome. Cada um é criado só quando é preciso; sem argumentos devolve o dicionário vivo."""
    for k in nomes:
        _mat[k]
    return _mat


class _Mats(dict):
    def __missing__(self, k):
        self[k] = _RECEITAS[k](k)
        return self[k]


_mat = _Mats()


def pintar(obj, material, slot=0):
    s = obj.material_slots[slot]
    s.link = 'OBJECT'
    s.material = _mat[material] if isinstance(material, str) else material


# ---------------------------------------------------------------- edifício

def _telhado(z):
    """Cota do acabamento da cobertura: duas águas da cumeeira às caleiras."""
    n = geometria()['niveis']
    c = geometria()['dados']['cobertura']['caleiras'][0]
    a = abs(z)
    if a >= c[0]:
        return n['caleira'] - (0.13 if a <= c[1] else 0)
    return n['cumeeira'] - (n['cumeeira'] - n['caleira']) * a / c[0]


def _malha_projeto(k, d):
    """Malha, materiais e filhos de uma caixa do projeto. d: meias dimensões (x, y, z)."""
    g = geometria()
    D, N = g['dados'], g['niveis']
    i, papel, dims = k['id'], k['papel'], tuple(round(2 * v, 4) for v in d)
    cx, cy, cz = ((k[e][0] + k[e][1]) / 2 for e in 'xyz')
    if papel == 'rede':
        ao_longo_z = dims[2] > dims[0]
        comp = dims[2] if ao_longo_z else dims[0]
        meio = 0.0 if ao_longo_z else cx
        mont = [-comp / 2, comp / 2] if ao_longo_z else [p - meio for p in D['pilaretes']['x'] if k['x'][0] - 0.01 <= p <= k['x'][1] + 0.01]
        chave = ('rede', comp, dims[1], tuple(round(u, 3) for u in mont))
        return _partilhada(chave, lambda: _rede(comp, dims[1], min(dims[0], dims[2]), mont).fazer('rede', 2)), ['rede', 'alu'], (0, 0, math.pi / 2) if ao_longo_z else None
    if papel == 'janela':
        porta = i == 'porta-entrada'
        rot = None if cz > 0 else (0, 0, math.pi)
        return _partilhada(('vao', dims[0], dims[1]), lambda: _vao(dims[0], dims[1], porta)), ['alu', 'vedante', 'vidro', 'inox'], rot
    if papel == 'pv':
        return _partilhada('pv', lambda: _painel_pv(dims[0], dims[2], dims[1])), ['pv', 'pv_aro', 'pv_costas'], None
    if k['parte'] == 'empena':
        a = 0 if abs(k['z'][0] + D['pegada']['z']) < 1e-3 else JUNTA / 2
        b = 0 if abs(k['z'][1] - D['pegada']['z']) < 1e-3 else JUNTA / 2
        me = lambda: Malha().caixa(-d[0], d[0], EMPENA_BASE - cy, d[1], -d[2] + a, d[2] - b, 0.006).fazer('empena')
        return _partilhada(('empena', dims, a, b), me), ['betao'], None
    if k['parte'] == 'laje' and i.startswith('laje-'):
        z, h, c = d[2], d[1], 0.006
        p = [(z - c, -h), (z - 0.05, -h), (z - 0.05, -h + 0.012), (z - 0.064, -h + 0.012), (z - 0.064, -h)]
        p = p + [(-a, b) for a, b in p[::-1]] + [(-z, -h + c), (-z, h - c), (-z + c, h), (z - c, h), (z, h - c), (z, -h + c)]
        return _partilhada(('laje', dims), lambda: Malha().perfil(p, -d[0], d[0]).fazer('laje', normais=True)), ['betao_laje'], None
    if i == 'acabamento-cobertura':
        c0, c1 = D['cobertura']['caleiras'][0]
        fundo = N['caleira'] - 0.13
        m = [(D['pegada']['z'], k['y'][0]), (D['pegada']['z'], N['caleira']), (c1, N['caleira']), (c1, fundo), (c0, fundo), (c0, N['caleira'])]
        p = [(a, b - cy) for a, b in m + [(0, N['cumeeira'])] + [(-a, b) for a, b in m[::-1]]]
        return _partilhada('telhado', lambda: Malha().perfil(p, -d[0], d[0]).fazer('telhado', normais=True)), ['cobertura'], None
    if i.startswith('fachada-'):
        n, frente = k['f'], cz > 0
        vaos = [q for q in g['caixas'] if q['papel'] == 'janela' and q['f'] == n and (q['z'][0] > 0) == frente]
        furos = [(q['x'][0] - k['x'][0], q['x'][1] - k['x'][0], 0.0, q['y'][1] - k['y'][0]) for q in vaos]
        chave = ('parede', dims, tuple(sorted(tuple(round(v, 3) for v in f) for f in furos)))
        return _partilhada(chave, lambda: _parede(*dims, furos)), ['reboco'], None
    if k['grupo'] == 'nucleo':
        nu, furos = D['nucleo'], []
        if abs(cx + 3.0) < 0.01 and dims[2] > 2:
            furos = [(nu['elevador']['porta'][0] - k['z'][0], nu['elevador']['porta'][1] - k['z'][0], 0.0, 2.1)]
        elif abs(cx) < 0.01 and dims[2] > 2:
            furos = [(nu['escada']['porta'][0] - k['z'][0], nu['escada']['porta'][1] - k['z'][0], 0.0, 2.125)]
        elif abs(dims[0] - 2.8) < 0.01:
            furos = [(p['x'][0] - k['x'][0], p['x'][1] - k['x'][0], 0.0, 2.125) for p in nu['portas'] if p['z'] * cz > 0]
        return _partilhada(('nucleo', dims, tuple(furos)), lambda: _parede(*dims, furos)), ['betao'], None
    if i == 'nucleo-cobertura':
        def saida():
            """Gola de betão com tampa opaca, ligeiramente abaixo do bordo. O betão desce até à laje de cobertura."""
            m, e, b = Malha(), 0.15, N['cobTopo'] - cy
            m.caixa(-d[0], -d[0] + e, b, d[1], -d[2], d[2], 0.008).caixa(d[0] - e, d[0], b, d[1], -d[2], d[2], 0.008)
            m.caixa(-d[0] + e, d[0] - e, b, d[1], -d[2], -d[2] + e, 0.004).caixa(-d[0] + e, d[0] - e, b, d[1], d[2] - e, d[2], 0.004)
            m.caixa(-d[0] + e - 0.02, d[0] - e + 0.02, d[1] - 0.10, d[1] - 0.035, -d[2] + e - 0.02, d[2] - e + 0.02, 0.006, 1)
            m.tubo((-0.12, d[1] - 0.012, d[2] - e - 0.12), (0.12, d[1] - 0.012, d[2] - e - 0.12), 0.012, 8, 1, True)
            return m.fazer('saida', 2)
        return _partilhada('saida', saida), ['betao', 'tampa'], None
    if k['grupo'] == 'exterior':
        if i.startswith('rampa'):
            y = D['piso0']['rampa']['y']
            x = [D['piso0']['rampa']['p'][0][0], D['piso0']['rampa']['p'][1][0]]
            z0, z1 = k['z']

            def rampa():
                m = Malha()
                b = -0.75 - cy
                v = [(x[0] - cx, b), (x[1] - cx, b), (x[1] - cx, y[1] - cy), (x[0] - cx, y[0] - cy)]
                m._junta([(a, h, z) for z in (z0 - cz, z1 - cz) for a, h in v],
                         [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 0)
                return m.fazer('rampa', normais=True)
            return _partilhada('rampa', rampa), ['betao_exterior'], None
        return _partilhada(i, lambda: Malha().caixa(-d[0], d[0], -0.75 - cy, d[1], -d[2], d[2], 0.008).fazer(i)), ['betao_exterior'], None
    mat = {'painel': 'betao', 'laje': 'betao_laje', 'alu': 'alu', 'parede': 'interior'}[papel]
    b = 0.003 if papel == 'alu' else 0.0 if papel == 'parede' else 0.006
    me = lambda: Malha().caixa(-d[0], d[0], -d[1], d[1], -d[2], d[2], b).fazer(papel)
    return _partilhada((papel, b) + dims, me), [mat], None


# caixa de acesso à cobertura medida nas folhas 12 e 13: x -0,05 a 1,45; z -1,36 a 0,16; topo a 13,58
ACESSO = dict(x=[-0.05, 1.45], y=[13.15, 13.58], z=[-1.36, 0.16])
PV_RECUO = 0.5                   # a fila de painéis junto à caixa de acesso recua para não lhe tocar


def _acerto(k):
    """Correções das folhas 12, 13 e 16 à geometria mestre, só nesta cena."""
    if k['id'] == 'nucleo-cobertura':
        return {**k, **ACESSO}
    if k['id'].split('-apoio')[0] in ('pv-2', 'pv-6'):
        return {**k, 'z': [v - PV_RECUO for v in k['z']]}
    return k


def carregar_edificio(interior=True, acabamentos=True):
    """Cria o edifício a partir de geo.json. Ver o cabeçalho do módulo."""
    g = geometria()
    D, N = g['dados'], g['niveis']
    ed = {k: {} for k in ('estrutura', 'fachada', 'nucleo', 'interior', 'cobertura', 'pv', 'exterior', 'acabamento', 'fundacao', 'luz')}
    for k in g['caixas']:
        if k['grupo'] == 'interior' and not interior:
            continue
        k = _acerto(k)
        i, c = k['id'], [(k[e][0] + k[e][1]) / 2 for e in 'xyz']
        me, mats, rot = _malha_projeto(k, [(k[e][1] - k[e][0]) / 2 for e in 'xyz'])
        if k['grupo'] == 'pv':
            # geo.json assenta o fotovoltaico numa cobertura plana à cota das caleiras; aqui sobe com a pendente
            mesa = _acerto(g['caixas'][[q['id'] for q in g['caixas']].index('-'.join(i.split('-')[:2]))])
            zm = (mesa['z'][0] + mesa['z'][1]) / 2
            c[1] += max(_telhado(zm + 0.98), _telhado(zm - 0.98) - 0.25) - N['caleira']
            if k.get('rx'):
                rot = (k['rx'], 0, 0)
        o = _obj(i, me, P(*c), mats, k['grupo'], rot=rot, id=i, **{q: k.get(q) for q in ('grupo', 'papel', 'f', 'parte', 'lado', 'fracao', 'indicativo')})
        if '-apoio-' in i:
            # a perna desce até à pendente
            topo, base = k['y'][1] + c[1] - (k['y'][0] + k['y'][1]) / 2, _telhado(c[2])
            o.scale.z = (topo - base) / (k['y'][1] - k['y'][0])
            o.location.z = (topo + base) / 2
        ed[k['grupo']][i] = o
    _pormenores(ed, D, N)
    if acabamentos:
        _acabamentos(ed, D, N)
    _luzes(ed, D, N)
    bpy.context.view_layer.update()
    return ed


def _pormenores(ed, D, N):
    """Juntas das empenas, consolas das lajes, cortinas e embasamento: filhos das peças do projeto."""
    niveis = [N['pp'] * n - N['laje'] for n in range(4)] + [N['cobBase']]
    for i, o in ed['estrutura'].items():
        if o['parte'] == 'empena':
            cy, z0, z1 = o.location.z, *_limites_z(i)
            s = -o['lado']
            for q in niveis:
                x = sorted((s * 0.1, s * (0.1 + CONSOLA)))
                e = 0.02 if z0 < -8.7 or z1 > 8.7 else 0.01
                a, b = -(z1 - z0) / 2 + (0.0 if z0 < -8.7 else e), (z1 - z0) / 2 - (0.0 if z1 > 8.7 else e)
                caixa('consola-%s-%d' % (i, niveis.index(q)), x, (q - CONSOLA - cy, q - cy), (a, b), 'betao', 'estrutura', 0.006, o, detalhe='consola')
            if z1 < 8.7:
                h = (z1 - z0) / 2
                x = sorted((s * 0.1, -s * 0.095))  # mástique 5 mm atrás da face: a junta lê-se mesmo de lado
                caixa('junta-' + i, x, (EMPENA_BASE - cy, N['topo'] - cy - 0.012), (h - JUNTA / 2 - 0.004, h + JUNTA / 2 + 0.004), 'junta', 'estrutura', 0, o, detalhe='junta')
        elif i.startswith('central-'):
            h = N['sobLaje'] / 2
            l = o.dimensions.y / 2
            for s in (-1, 1):
                x = sorted((s * 0.1, s * (0.1 + CONSOLA)))
                caixa('consola-%s-%s' % (i, 'e' if s < 0 else 'd'), x, (h - CONSOLA, h), (-l, l), 'betao', 'estrutura', 0.006, o, detalhe='consola')
    rnd = random.Random(7)
    estados = [((-0.36, -0.14), (0.12, 0.36)), ((-0.42, 0.42),), ((-0.40, -0.02),), ((0.05, 0.40),), ((-0.40, -0.20),), ((-0.42, 0.20),)]
    for i, o in ed['fachada'].items():
        if o['papel'] == 'janela' and i != 'porta-entrada':
            e = rnd.randrange(len(estados))
            for j, (a, b) in enumerate(estados[e]):
                me = _partilhada(('cortina', a, b), lambda: _cortina(a * 1.15, b * 1.15, -1.28, 1.26, len(_cache)))
                _obj('cortina-%s-%d' % (i, j), me, P(0, 0, -0.25), ['cortina'], 'fachada', o, detalhe='cortina')
    ed['fundacao']['embasamento'] = caixa('embasamento', (-9.6, 9.6), (EMPENA_BASE, -N['laje'] - 0.004), (-8.755, 8.755), 'betao_exterior', 'fundacao', 0.0, id='embasamento', grupo='fundacao', f=0)


def _limites_z(i):
    J = geometria()['dados']['empenas']['juntas']
    k = int(i.rsplit('p', 1)[1])
    return J[k - 1], J[k]


def _acabamentos(ed, D, N):
    """Tinta nos tetos e paramentos das varandas e epóxi no chão: peças de 3 a 4 mm, para poderem entrar no fim da obra."""
    zi, zb = D['interior']['z'], D['pegada']['z']
    troços = [(-D['interior']['x'], D['central']['x'][0]), (D['central']['x'][1], D['interior']['x'])]
    for n in range(4):
        B = n * N['pp']
        T = B + N['sobLaje']
        for s, nome in ((1, 'frente'), (-1, 'tras')):
            zz = lambda a, b: sorted((s * a, s * b))
            q = dict(grupo='acabamento', f=n)
            m = Malha()
            for a, b in troços:
                m.caixa(a + CONSOLA + 0.003, b - CONSOLA - 0.003, T - 0.003, T, *zz(zi, zb - 0.064))
            for parte, papel, malha, mat in (('teto-varanda', 'reboco', m, 'reboco'), ('paramento-varanda', 'reboco', _paramento(troços, B, T, zz, zi, zb), 'reboco'),
                                             ('chao-varanda', 'epoxi', _chao(troços, B, zz, zi, zb), 'epoxi')):
                i = '%s-%s-p%d' % (parte, nome, n)
                malha.v = [(x, y - B, z) for x, y, z in malha.v]
                ed['acabamento'][i] = _obj(i, malha.fazer(i), P(0, B, 0), [mat], 'acabamento', id=i, papel=papel, parte=parte, **q)


def _paramento(troços, B, T, zz, zi, zb):
    m, e, c = Malha(), 0.003, CONSOLA
    for a, b in troços:
        for x, s in ((a, 1), (b, -1)):
            m.caixa(*sorted((x, x + s * e)), B, T - c, *zz(zi, zb - 0.008))
            m.caixa(*sorted((x + s * e, x + s * (c + e))), T - c - e, T - c, *zz(zi, zb - 0.008))
            m.caixa(*sorted((x + s * c, x + s * (c + e))), T - c, T, *zz(zi, zb - 0.008))
    return m


def _chao(troços, B, zz, zi, zb):
    m = Malha()
    for a, b in troços:
        m.caixa(a, b, B, B + 0.004, *zz(zi, zb - 0.010), 0.001)
    return m


def _luzes(ed, D, N):
    """Um ponto de luz no teto de cada divisão com vão; só emitem ao crepúsculo (luz('crepusculo'))."""
    rnd = random.Random(16)
    me = _partilhada('ponto', lambda: Malha().caixa(-0.22, 0.22, -0.02, 0.02, -0.22, 0.22).fazer('ponto'))
    for n in range(4):
        for s, nome in ((1, 'frente'), (-1, 'tras')):
            for j, x in enumerate((-8.1, -4.4, 1.0, 5.0, 8.1)):
                if n == 0 and s > 0 and j == 2:
                    x = 2.4
                acesa = rnd.random() < 0.88
                i = 'luz-%s-p%d-%d' % (nome, n, j + 1)
                o = _obj(i, me, P(x, n * N['pp'] + N['teto'], s * 5.1), ['luz'], 'luz', id=i, grupo='luz', f=n, acesa=int(acesa))
                o.hide_render, o.visible_camera = not acesa, False
                ed['luz'][i] = o
    for j, z in enumerate((6.4, 4.2, 2.2)):
        i = 'luz-atrio-%d' % (j + 1)
        ed['luz'][i] = _obj(i, me, P(0.0, N['teto'], z), ['luz'], 'luz', id=i, grupo='luz', f=0, acesa=1)
        ed['luz'][i].visible_camera = False


def peca(ed, ident):
    for g in ed.values():
        if ident in g:
            return g[ident]
    raise KeyError(ident)


def pecas(ed, grupo=None, prefixo='', **props):
    """Objetos que cumprem todos os critérios (grupo, papel, f, parte, lado, fracao; prefixo do id)."""
    return [o for g, d in ed.items() if grupo in (None, g) for i, o in d.items()
            if i.startswith(prefixo) and all(o.get(k) == v for k, v in props.items())]


def mostrar(obj, sim=True, frame=None):
    for o in [obj] + list(obj.children_recursive):
        o.hide_render = not sim
        if frame is not None:
            o.keyframe_insert('hide_render', frame=frame)


# ---------------------------------------------------------------- luz

# ceu: HDRI CC0 só de céu; el e u: posição do sol medida no ficheiro; corte: valor a que o disco do sol é limitado;
# e: irradiância horizontal do céu já cortado (média das três cores); ceu_e e sol: o que queremos na cena
# visto, neutro, viva: quanto se escurece o céu à vista, e a saturação do céu que ilumina e do que se vê
HORAS = {
    'manha': dict(ceu='autumn_field_puresky', el=31.0, u=0.601, corte=1.8, e=0.97, ceu_e=1.15, sol=4.6, cor=(1.0, 0.92, 0.82), az=-38, bruma=(0.62, 0.72, 0.86), exp=0.25, k=7000),
    'tarde': dict(ceu='kloofendal_48d_partly_cloudy_puresky', el=40.0, u=0.595, corte=2.7, e=1.5, ceu_e=1.25, sol=4.8, cor=(1.0, 0.94, 0.86), az=36, bruma=(0.62, 0.71, 0.84), exp=0.45, k=7200),
    'fim_de_tarde': dict(ceu='wasteland_clouds_puresky', el=14.0, u=0.600, corte=7.5, e=3.46, ceu_e=1.05, sol=3.6, cor=(1.0, 0.74, 0.47), az=48, bruma=(0.78, 0.70, 0.62), exp=0.75, k=6800),
    'crepusculo': dict(ceu='industrial_sunset_02_puresky', el=2.0, u=0.600, corte=12.0, e=2.6, ceu_e=0.76, visto=0.50, neutro=0.35, viva=1.25, az=-118,
                       sol=0.18, sol_az=-58, sol_el=5.0, cor=(1.0, 0.50, 0.24), bruma=(0.66, 0.56, 0.54), exp=1.6, k=7400),
}


def luz(hora='tarde', azimute=None, elevacao=None, exposicao=None):
    h = HORAS[hora]
    az = math.radians(h['az'] if azimute is None else azimute)
    el = math.radians(h['el'] if elevacao is None else elevacao)
    s = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name.startswith('sol')]:
        bpy.data.objects.remove(o)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    w = bpy.data.worlds.new('ceu')
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes.clear()
    n = _Nos(w.node_tree)
    fi = (0.5 - h['u']) * 2 * math.pi
    rot = fi - math.atan2(d.y, d.x)
    mp = n.no('ShaderNodeMapping', {'Vector': n.no('ShaderNodeTexCoord').outputs['Generated'], 'Rotation': (0, 0, rot)})
    im = n.no('ShaderNodeTexEnvironment', {'Vector': mp.outputs[0]})
    im.image = bpy.data.images.load(_ceu(h['ceu']), check_existing=True)
    c = n.no('ShaderNodeVectorMath', {0: im.outputs[0], 1: (h['corte'],) * 3}, operation='MINIMUM')
    forca, cor = h['ceu_e'] / h['e'], c.outputs[0]
    if 'visto' in h:                     # céu à vista mais escuro e mais colorido do que o que ilumina, como com um filtro graduado na câmara
        ve = n.no('ShaderNodeLightPath').outputs['Is Camera Ray']
        cor = n.no('ShaderNodeHueSaturation', {'Color': cor, 'Saturation': n.faixa(ve, 0, 1, h['neutro'], h['viva'])}).outputs[0]
        forca = n.faixa(ve, 0, 1, forca, forca * h['visto'])
    bg = n.no('ShaderNodeBackground', {0: cor, 1: forca})
    n.t.links.new(bg.outputs[0], n.no('ShaderNodeOutputWorld').inputs[0])
    w.cycles.sampling_method = 'MANUAL'
    w.cycles.sample_map_resolution = 1024
    sol = None
    if h['sol']:
        l = bpy.data.lights.new('sol', 'SUN')
        l.energy, l.color, l.angle = h['sol'], h['cor'], math.radians(0.9 if hora == 'fim_de_tarde' else 0.6)
        sol = bpy.data.objects.new('sol', l)
        s.collection.objects.link(sol)
        if 'sol_az' in h:                # último sol, rasante à fachada, vindo do lado do poente
            a, e = math.radians(h['sol_az']), math.radians(h['sol_el'])
            d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        sol.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    # luz interior: quente ao fim do dia, quase neutra de dia (senão o vidro da entrada fica castanho)
    e = _mat['luz'].node_tree.nodes['emissao'].inputs
    noite = hora in ('crepusculo', 'fim_de_tarde')
    e[0].default_value = (1.0, 0.54, 0.17, 1) if hora == 'crepusculo' else (1.0, 0.72, 0.44, 1) if noite else (1.0, 0.90, 0.80, 1)
    e[1].default_value = 240.0 if hora == 'crepusculo' else 14.0
    for o in bpy.data.objects:
        if o.get('grupo') == 'luz' and 'atrio' not in o.name:
            o.hide_render = not o['acesa'] or not noite
    b = _mat['serra'].node_tree.nodes['bruma'].inputs
    b[0].default_value, b[1].default_value = (*h['bruma'], 1), 0.55 * h['ceu_e']
    v = s.view_settings
    v.exposure = h['exp'] if exposicao is None else exposicao
    v.use_white_balance, v.white_balance_temperature = True, h['k']
    return sol


# ---------------------------------------------------------------- terreno

def _espalhar(nome, me, mats, pontos):
    """Instancia uma malha numa lista de (x, y, z, rotação, escala) em eixos Blender, com um objeto só."""
    v, f = [], []
    for x, y, z, r, e in pontos:
        k = len(v)
        for q in range(4):
            a = r + math.pi / 4 + q * math.pi / 2
            v.append((x + e * 0.70711 * math.cos(a), y + e * 0.70711 * math.sin(a), z))
        f.append((k, k + 1, k + 2, k + 3))
    m = bpy.data.meshes.new(nome)
    m.from_pydata(v, [], f)
    m.update()
    pai = bpy.data.objects.new(nome, m)
    _colecao('terreno').objects.link(pai)
    pai.instance_type = 'FACES'
    pai.use_instance_faces_scale = True
    pai.show_instancer_for_render = False
    filho = _obj(nome + '-peca', me, (0, 0, 0), mats, 'terreno', pai)
    filho.visible_shadow = True
    return pai


def _tufo(semente, laminas=2600, alt=(0.035, 0.075)):
    """Um metro quadrado de relva cortada: lâminas de três triângulos."""
    r = np.random.default_rng(semente)
    n = laminas
    p = r.uniform(-0.5, 0.5, (n, 2))
    a = r.uniform(0, 2 * np.pi, n)
    h = r.uniform(*alt, n) * (0.8 + 0.4 * r.random(n))
    w = r.uniform(0.0016, 0.0032, n)
    d = np.stack([np.cos(a), np.sin(a)], 1)
    q = np.stack([-d[:, 1], d[:, 0]], 1)
    inc = r.uniform(0.1, 0.7, n) * h
    v = np.zeros((n, 5, 3))
    for k, (lado, t) in enumerate(((-1, 0), (1, 0), (1, 0.55), (-1, 0.55), (0, 1))):
        v[:, k, :2] = p + q * (lado * w * (1 if t == 0 else 0.8))[:, None] + d * (inc * t * t)[:, None]
        v[:, k, 2] = h * t * (1 - 0.18 * t)
    v = v.reshape(-1, 3)
    i = np.arange(n)[:, None] * 5
    f = [tuple(x) for x in (i + [0, 1, 2, 3])] + [tuple(x) for x in (i + [3, 2, 4])]
    m = bpy.data.meshes.new('tufo')
    m.from_pydata(v.tolist(), [], [tuple(int(k) for k in x) for x in f])
    m.materials.append(None)
    m.update()
    return m


def _seixos(semente, n=420, lado=(1.0, 0.5)):
    """Metro de brita: pedras facetadas arredondadas, de 1 a 4 cm."""
    import bmesh
    r = np.random.default_rng(semente)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    base = np.array([v.co[:] for v in bm.verts])
    fac = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    V, F = [], []
    for k in range(n):
        e = r.uniform(0.008, 0.021) * np.array([1, r.uniform(0.6, 1), r.uniform(0.45, 0.8)])
        b = base * (1 + r.uniform(-0.18, 0.18, (len(base), 1))) * e
        a, t = r.uniform(0, 2 * np.pi), r.uniform(-0.5, 0.5)
        b = b @ np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]) @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        F.append(fac + len(V) * len(base))
        V.append(b + [r.uniform(-lado[0] / 2, lado[0] / 2), r.uniform(-lado[1] / 2, lado[1] / 2), r.uniform(0.0, 0.014)])
    m = bpy.data.meshes.new('seixos')
    m.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(F).tolist())
    m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    m.materials.append(None)
    m.update()
    return m


def _anel_ret(ext, inte, y):
    """Plano horizontal retangular (x0, x1, z0, z1) com um buraco retangular."""
    m = Malha()
    a, b, c, d = ext
    e, f, g, h = inte
    for q in ((a, e, c, d), (f, b, c, d), (e, f, c, g), (e, f, h, d)):
        if q[1] - q[0] > 1e-4 and q[3] - q[2] > 1e-4:
            m.plano(*q, y)
    return m


def _encostas():
    """Terreno ondulado e serra baixa à volta, a partir de 60 m."""
    na, nr = 240, 46
    r = 60 * (1400 / 60) ** (np.linspace(0, 1, nr))
    a = np.linspace(0, 2 * np.pi, na, endpoint=False)
    A, R = np.meshgrid(a, r)
    onda = 0.5 + 0.25 * np.sin(3 * A + 0.6) + 0.18 * np.sin(5 * A + 2.1 + R / 420) + 0.12 * np.sin(11 * A + R / 160) + 0.06 * np.sin(23 * A - R / 90)
    t = np.clip((R - 110) / 900, 0, 1)
    H = -0.46 + 92 * onda * (t * t * (3 - 2 * t))
    v = np.stack([R * np.cos(A), R * np.sin(A), H], -1).reshape(-1, 3)
    f = [(j * na + k, j * na + (k + 1) % na, (j + 1) * na + (k + 1) % na, (j + 1) * na + k) for j in range(nr - 1) for k in range(na)]
    m = bpy.data.meshes.new('serra')
    m.from_pydata(v.tolist(), [], f)
    m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    m.materials.append(None)
    m.update()
    return m


def _altura_encosta(x, y):
    R, A = math.hypot(x, y), math.atan2(y, x)
    onda = 0.5 + 0.25 * math.sin(3 * A + 0.6) + 0.18 * math.sin(5 * A + 2.1 + R / 420) + 0.12 * math.sin(11 * A + R / 160) + 0.06 * math.sin(23 * A - R / 90)
    t = min(max((R - 110) / 900, 0), 1)
    return -0.46 + 92 * onda * t * t * (3 - 2 * t)


def terreno(relva=True, arvores=True, envolvente=True, rua=True, faixa=True):
    """Envolvente neutra. Cotas do projeto: passeio a -0,37; a rede do piso 0 desce a -0,48 dentro de uma faixa de brita."""
    out, T = {}, TERRENO
    X, Z = 10.45, 9.45
    passeio = (-70.0, 70.0, Z + 0.06, 13.0)

    def poe(nome, malha, mat, loc=(0, 0, 0), **k):
        out[nome] = _obj(nome, malha.fazer(nome, normais=True) if isinstance(malha, Malha) else malha, loc, [mat], 'terreno', grupo='terreno', **k)
        return out[nome]
    if faixa:
        poe('faixa-brita', _anel_ret((-X, X, -Z, Z), (-9.7, 9.7, -8.55, 8.55), T - BRITA), 'brita')
        m = Malha()
        for q in ((-X - 0.06, X + 0.06, Z, Z + 0.06), (-X - 0.06, X + 0.06, -Z - 0.06, -Z), (-X - 0.06, -X, -Z, Z), (X, X + 0.06, -Z, Z)):
            m.caixa(q[0], q[1], T - 0.3, T + 0.006, q[2], q[3], 0.004)
        poe('lancil-faixa', m, 'lancil')
        r, pts = random.Random(3), ([], [], [])
        for lado in (1, -1):
            for camada in (0, 1):
                for k in range(-10, 11):
                    x = k + 0.0
                    if lado > 0 and -1.6 < x < 7.2 and camada:
                        continue
                    pts[r.randrange(3)].append((x, -lado * (8.95 + 0.27 * camada), T - BRITA + 0.002, r.choice((0, math.pi)), 1.0))
                for k in range(-9, 10):
                    pts[r.randrange(3)].append((lado * (10.0 + 0.24 * camada), k, T - BRITA + 0.002, r.choice((0.5, 1.5)) * math.pi, 1.0))
        for j, p in enumerate(pts):
            out['seixos-%d' % j] = _espalhar('seixos-%d' % j, _seixos(j), ['pedra'], p)
    if rua:
        poe('passeio', Malha().caixa(*passeio[:2], T - 0.2, T, *passeio[2:]), 'passeio')
        m = Malha()
        for k in range(-70, 70):
            m.caixa(k + 0.003, k + 0.997, T - 0.30, T + 0.004, 13.0, 13.15, 0.012)
            m.caixa(k + 0.003, k + 0.997, T - 0.30, T + 0.004, 20.15, 20.30, 0.012)
        poe('lancil', m, 'lancil')
        poe('estrada', Malha().plano(-400, 400, 13.15, 20.15, T - 0.125), 'asfalto')
        m = Malha()
        for k in range(-24, 25):
            m.plano(k * 5.0, k * 5.0 + 2.0, 16.59, 16.71, T - 0.122)
        poe('marcacao', m, 'marcacao')
        poe('passeio-oposto', Malha().caixa(-70, 70, T - 0.2, T, 20.30, 22.30), 'passeio')
    frente = 13.0 if not rua else passeio[2]
    ext = 62.0
    m = _anel_ret((-ext, ext, -ext, frente), (-X - 0.06, X + 0.06, -Z - 0.06, frente), T - 0.035)
    if rua:
        for a, b in ((-ext, -70.0), (70.0, ext)):
            if b > a:
                m.plano(a, b, frente, 13.15, T - 0.035)
        m.plano(-ext, ext, 22.30, ext, T - 0.035)
    else:
        m.plano(-ext, ext, frente, ext, T - 0.035)
    poe('relva', m, 'relva')
    if relva:
        r, pts = random.Random(5), ([], [], [], [])
        for i in range(-27, 27):
            for j in range(-37, 24):
                x, z = i + 0.5, -(j + 0.5)
                if z > 22 and rua:
                    pts[r.randrange(4)].append((x, -z - 0.33, T - 0.037, r.randrange(4) * math.pi / 2, 1.0))
                    continue
                if abs(x) < X + 0.56 and z > -Z - 0.56 or z > Z - 0.44 or (abs(x) < X + 0.4 and z > -Z - 0.4):
                    continue
                pts[r.randrange(4)].append((x, -z, T - 0.037, r.randrange(4) * math.pi / 2, 1.0))
        for j, p in enumerate(pts):
            out['relva-%d' % j] = _espalhar('relva-%d' % j, _tufo(j), ['relva_folha'], p)
    if envolvente:
        poe('serra', _encostas(), 'serra')
    if arvores:
        _vegetacao(out, T)
    return out


def _folhagem_leve(me, folha, manter, escala, manter_ramos=1.0, semente=1):
    """Cópia de uma malha de árvore com menos folhas, cada uma maior: mesma massa, muito menos triângulos.
    folha: índice do material das folhas. Na cópia o material 0 são os ramos e o 1 as folhas."""
    nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons)
    co, li = np.empty(nv * 3, 'f'), np.empty(nl, 'i')
    ini, tot, mi = np.empty(nf, 'i'), np.empty(nf, 'i'), np.empty(nf, 'i')
    uv = np.empty(nl * 2, 'f')
    me.vertices.foreach_get('co', co)
    me.loops.foreach_get('vertex_index', li)
    me.polygons.foreach_get('loop_start', ini)
    me.polygons.foreach_get('loop_total', tot)
    me.polygons.foreach_get('material_index', mi)
    me.uv_layers[0].data.foreach_get('uv', uv)
    co, uv = co.reshape(-1, 3), uv.reshape(-1, 2)
    face = np.repeat(np.arange(nf), tot)
    lab = np.arange(nv)
    while True:                       # ilhas: menor vértice ligado, por propagação
        fm = np.full(nf, nv)
        np.minimum.at(fm, face, lab[li])
        novo = lab.copy()
        np.minimum.at(novo, li, fm[face])
        if (novo == lab).all():
            break
        lab = novo
    r = np.random.default_rng(semente)
    sorte = r.random(nv)[lab]
    ef = mi[face] == folha
    vf = np.zeros(nv, bool)
    vf[li[ef]] = True
    grandes = np.bincount(lab, minlength=nv)[lab] > 400
    fica_v = np.where(vf, sorte < manter, (sorte < manter_ramos) | grandes)
    n = np.bincount(lab, minlength=nv).astype('f')
    cen = np.stack([np.bincount(lab, co[:, k], nv) for k in range(3)], 1) / np.maximum(n, 1)[:, None]
    co = np.where(vf[:, None], cen[lab] + (co - cen[lab]) * escala, co)
    fica = fica_v[li[ini]]
    lf = fica[face]
    vs = np.unique(li[lf])
    mapa = np.full(nv, -1)
    mapa[vs] = np.arange(len(vs))
    m = bpy.data.meshes.new(me.name + '-leve')
    m.vertices.add(len(vs))
    m.vertices.foreach_set('co', co[vs].ravel())
    m.loops.add(int(lf.sum()))
    m.loops.foreach_set('vertex_index', mapa[li[lf]].astype('i'))
    m.polygons.add(int(fica.sum()))
    t = tot[fica]
    m.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(t)[:-1]]).astype('i'))
    m.polygons.foreach_set('material_index', (mi[fica] == folha).astype('i'))
    m.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[lf].ravel())
    m.materials.append(None)
    m.materials.append(None)
    m.update(calc_edges=True)
    m.validate()
    return m


def _plantas():
    """Malhas leves da vegetação: {nome: (malha, materiais)}. Calculadas uma vez e guardadas em ativos/gerados."""
    p = os.path.join(ATIVOS, 'gerados', 'vegetacao-v2.blend')
    fontes = {'arvore-a': ('tree_small_02', 'tree_small_02_LOD1', 0.42, 1.45, 1.0), 'arvore-a-longe': ('tree_small_02', 'tree_small_02_LOD1', 0.07, 3.2, 0.10),
              'arvore-b': ('island_tree_02', 'island_tree_02_LOD1', 0.45, 1.45, 0.8), 'arvore-b-longe': ('island_tree_02', 'island_tree_02_LOD1', 0.07, 3.3, 0.08),
              'arbusto-a': ('searsia_lucida', 'searsia_lucida_a_LOD1', 1, 1, 1), 'arbusto-c': ('searsia_lucida', 'searsia_lucida_c_LOD1', 1, 1, 1), 'arbusto-e': ('searsia_lucida', 'searsia_lucida_e_LOD1', 1, 1, 1)}
    for ident in ('tree_small_02', 'island_tree_02', 'searsia_lucida'):
        if not os.path.exists(os.path.join(ATIVOS, ident, ident + '.blend')):
            modelo(ident, [])
    if not os.path.exists(p):
        ms = set()
        for nome, (ident, obj, mf, e, mr) in fontes.items():
            o = modelo(ident, [obj])[0]
            folha = [k for k, m in enumerate(o.data.materials) if 'leaves' in m.name][0]
            m = _folhagem_leve(o.data, folha, mf, e, mr)
            m.name = nome
            print('vegetação', nome, len(m.polygons), 'faces', flush=True)
            ms.add(m)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = '%s.%d.tmp' % (p, os.getpid())
        bpy.data.libraries.write(tmp, ms, fake_user=True)
        os.replace(tmp, p)
        for m in ms:
            bpy.data.meshes.remove(m)
    with bpy.data.libraries.load(p) as (_, para):
        para.meshes = list(fontes)
    return {n: (m, [n[:8].replace('-', '_').rstrip('_') + '_ramo', n[:8].replace('-', '_').rstrip('_') + '_folha']) for n, m in zip(fontes, para.meshes)}


def _vegetacao(out, T):
    r = random.Random(11)
    pl = _plantas()
    y0 = T - 0.04
    pts = {k: [] for k in pl}
    # árvores próximas, fora da frente do edifício: (x, z do projeto, escala)
    for x, z, e in ((-17.5, 3.0, 1.15), (-22.0, -7.0, 1.95), (17.5, -13.0, 1.35), (24.5, -3.5, 1.7), (-13.0, -16.5, 1.2), (6.0, -19.0, 1.85), (33.0, 5.5, 1.4)):
        pts['arvore-a'].append((x, -z, y0, r.uniform(0, 6.28), e))
    for x, z, e in ((-20.0, -14.5, 1.45), (15.0, -19.5, 2.05), (-5.0, -20.5, 1.65), (29.0, -13.0, 2.15), (-29.0, 1.5, 1.6)):
        pts['arvore-b'].append((x, -z, y0, r.uniform(0, 6.28), e))
    # orla ao longe, em volta: árvores e mato por baixo; mais rala do lado da rua
    for k in range(560):
        t, d = r.uniform(0, 2 * math.pi), r.uniform(46, 140)
        x, y = d * math.cos(t), d * math.sin(t)
        if y < 0 and (d < 66 or r.random() < 0.45):
            continue
        z = _altura_encosta(x, y) if d > 60 else y0
        if k % 2 == 0:
            pts['arbusto-a'].append((x, y, z, r.uniform(0, 6.28), r.uniform(0.9, 2.8)))
        else:
            pts['arvore-a-longe' if r.random() < 0.55 else 'arvore-b-longe'].append((x, y, z, r.uniform(0, 6.28), r.uniform(1.15, 3.35)))
    for x, z in ((12.4, -8.2), (13.1, -7.4), (12.1, -6.6), (-12.3, -8.0), (-13.0, -7.1), (-12.2, 6.8), (13.4, -9.4), (-14.5, 5.9), (19.0, -10.5), (-9.0, -13.5), (3.0, -14.0), (4.1, -14.6)):
        pts[r.choice(('arbusto-a', 'arbusto-c', 'arbusto-e'))].append((x, -z, y0, r.uniform(0, 6.28), r.uniform(0.55, 0.85)))
    for nome, (me, mats) in pl.items():
        if pts[nome]:
            out[nome] = _espalhar(nome, me, mats, pts[nome])


# ---------------------------------------------------------------- câmara e gravação

def camara(pos, alvo, lente=35, vertical=None, foco=None, abertura=4.0):
    s = bpy.context.scene
    o = s.camera
    if o is None or o.name not in bpy.data.objects:
        o = bpy.data.objects.new('camara', bpy.data.cameras.new('camara'))
        s.collection.objects.link(o)
        s.camera = o
    c = o.data
    c.lens, c.sensor_width, c.clip_start, c.clip_end = lente, 36, 0.05, 5000
    pos, alvo = Vector(pos), Vector(alvo)
    d = alvo - pos
    plano = Vector((d.x, d.y, 0))
    if vertical is None:
        vertical = plano.length > 0 and abs(d.z) / max(plano.length, 1e-6) < 0.32
    o.location = pos
    c.shift_x = 0
    if vertical:
        o.rotation_euler = plano.to_track_quat('-Z', 'Y').to_euler()
        c.shift_y = d.z / plano.length * lente / c.sensor_width
    else:
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        c.shift_y = 0
    c.dof.use_dof = foco is not None
    if foco is not None:
        c.dof.focus_distance = foco if isinstance(foco, (int, float)) else (Vector(foco) - pos).length
        c.dof.aperture_fstop = abertura
    return o


def gravar(caminho):
    r = bpy.context.scene.render
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    jpg = caminho.lower().endswith(('.jpg', '.jpeg'))
    r.image_settings.file_format = 'JPEG' if jpg else 'PNG'
    r.image_settings.quality = 94
    r.filepath = os.path.abspath(caminho)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    print('GRAVADO %s %.1f s' % (caminho, dt), flush=True)
    return dt


def gravar_sequencia(pasta, ini, fim, passo=1):
    s = bpy.context.scene
    s.render.use_persistent_data = True
    for f in range(ini, fim + 1, passo):
        p = os.path.join(pasta, '%04d.png' % f)
        if not os.path.exists(p):
            s.frame_set(f)
            gravar(p)


# ---------------------------------------------------------------- provas

VISTAS = {
    'frente': dict(cam=((-1.0, -40.0, 1.35), (0.2, -8.9, 5.9), 33)),
    'canto': dict(cam=((27.0, -31.5, 1.35), (1.8, 0, 6.6), 31)),
    'canto-esq': dict(cam=((-27.0, -31.5, 1.35), (-1.8, 0, 6.6), 31)),
    'entrada': dict(cam=((4.6, -17.6, 1.3), (0.9, -8.0, 1.75), 34)),
    'aereo': dict(cam=((26, -30, 24), (0, 0, 6.0), 35)),
    'cobertura': dict(cam=((13.5, -14.5, 19.5), (1.5, 0.5, 13.0), 32)),
    'betao': dict(cam=((13.6, -4.6, 1.5), (9.8, -1.6, 1.9), 40)),
    'reboco': dict(cam=((6.3, -8.72, 4.8), (4.2, -7.645, 4.7), 32)),
    'aluminio': dict(cam=((8.6, -11.2, 4.7), (6.4, -8.85, 3.9), 55)),
    'vidro': dict(cam=((5.6, -9.9, 4.9), (4.15, -7.64, 4.75), 32)),
    'laje': dict(cam=((7.6, -11.6, 1.2), (6.1, -8.8, 3.0), 45)),
    'epoxi': dict(cam=((9.1, -8.55, 5.1), (4.0, -8.0, 3.25), 26)),
}


def _provas():
    a = argparse.ArgumentParser()
    a.add_argument('--prova', default='frente')
    a.add_argument('--perfil', default='prova')
    a.add_argument('--hora', default='tarde')
    a.add_argument('--saida', default=os.path.join(OBRA, 'provas'))
    a.add_argument('--nome')
    a.add_argument('--threads', type=int)
    a.add_argument('--res')
    a.add_argument('--amostras', type=int)
    a.add_argument('--sem', default='')
    a = a.parse_args()
    t = time.time()
    s = preparar(a.perfil, threads=a.threads)
    if a.res:
        s.render.resolution_x, s.render.resolution_y = map(int, a.res.split('x'))
    if a.amostras:
        s.cycles.samples = a.amostras
    carregar_edificio()
    print('edifício %.1f s' % (time.time() - t), flush=True)
    luz(a.hora)
    sem = a.sem.split(',')
    terreno(relva='relva' not in sem, arvores='arvores' not in sem)
    print('cena %.1f s, %d objetos' % (time.time() - t, len(bpy.data.objects)), flush=True)
    s.render.use_persistent_data = True
    for v in a.prova.split(','):
        camara(*VISTAS[v]['cam'])
        gravar(os.path.join(a.saida, 'base-%s%s.png' % (v, '-' + a.nome if a.nome else '')))
    import resource
    print('memória máxima %.1f GB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6))


if __name__ == '__main__':
    _provas()
