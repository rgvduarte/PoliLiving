#!/usr/bin/env node
/* Escreve na página da apresentação (docs/obra-pombal-7f3k/index.html) os textos, os pontos e a lista de media.
   Correr sempre que mudar um guião, uma âncora ou um ficheiro de media:

     node tools/obra/gerar-pagina.js [--verificar] [--final] [--com-valores]

   A pasta da página vem de POLI_PAGINA (por defeito docs/obra-pombal-7f3k) e o guião de POLI_GUIAO (por defeito guiao.json, nesta pasta):
   a apresentação genérica, em docs/habitacao-acessivel-9q2v, gera-se com os dois apontados para ela e para guiao-generico.json.
   Fontes, nesta pasta: guiao.json e guiao-interiores.json (textos e foco), ancoras.json, ancoras-montagem.json e ancoras-interiores.json
   (posição dos pontos na imagem final, de 0 a 1 a partir do canto superior esquerdo; a chave "<id>-m" é a da versão ao alto). As âncoras podem faltar: o
   ponto fica como pílula por baixo do texto. Onde o material ou o detalhe da âncora difere do guião, vale a âncora, que foi escrita com
   a imagem, e a diferença aparece no aviso.
   Só passam para a página os campos escolhidos aqui. As notas do orador e as indicações de produção nunca entram.
   Ao lado da imagem de um capítulo podem existir "<id>-m.webp" (ao alto, para o telemóvel), "<id>-g.webp" (2880 x 1620, para ecrãs grandes
   e para ver de perto) e "<id>-m-g.webp" (ao alto, para um tablet). Entram sozinhas quando estiverem na pasta media.
   Um ponto com "de" mostra outra imagem: um nome da pasta media ("plataforma-alertas", com as suas versões -g e -m) ou o id de outro capítulo.
   Um capítulo com "peca" monta um desenho na janela da imagem. Os ficheiros de cada peça estão em PECAS; a página leva a marca de versão de
   cada um: se mudar, o navegador não usa o antigo. As folhas das plantas (nomes, frases e casas) vêm de plantas/plantas-dados.js, escrito por
   gerar-plantas.js. As fases do prazo, com os textos e a imagem de cada uma, vêm de prazo.json, nesta pasta.
   --verificar não escreve: sai com erro se a página ou as plantas estiverem desatualizadas.
   --final não deixa passar nada por acabar: falha, sem escrever, se faltar media, se faltar uma âncora, se algum ficheiro for provisório ou
   anterior à sua imagem, ou se as plantas faltarem ou não vierem da geometria atual. Sem --final são só avisos.
   Um valor em euros em qualquer texto da página é um erro e nada se escreve. Os valores só entram com --com-valores.

   A origem de cada ficheiro de media está em .trabalho/registo-media.json, escrito por montar-clips.sh e procurado pelo conteúdo do ficheiro:
   serve em qualquer pasta. Um ficheiro sem registo conta como provisório. */
'use strict';
const fs = require('fs'), path = require('path'), cripto = require('crypto'), { execFileSync } = require('child_process');
const AQUI = __dirname, DOCS = process.env.POLI_PAGINA || path.join(AQUI, '../../docs/obra-pombal-7f3k'), PAGINA = path.join(DOCS, 'index.html'), MEDIA = path.join(DOCS, 'media');

function ler(nome, falta) {
  const f = path.join(AQUI, nome);
  if (!fs.existsSync(f)) { if (falta === undefined) throw new Error('Falta ' + nome); return falta; }
  return JSON.parse(fs.readFileSync(f, 'utf8'));
}
const GUIAO = process.env.POLI_GUIAO || path.join(AQUI, 'guiao.json');
if (!fs.existsSync(GUIAO)) throw new Error('Falta ' + GUIAO);
const guiaoTodo = JSON.parse(fs.readFileSync(GUIAO, 'utf8')), guiao = guiaoTodo.capitulos.slice().sort((a, b) => a.ordem - b.ordem);
const interiores = Object.fromEntries(ler('guiao-interiores.json', { capitulos: [] }).capitulos.map(c => [c.id, c]));
const ancoras = Object.assign({}, ler('ancoras.json', {}), ler('ancoras-montagem.json', {}), ler('ancoras-interiores.json', {}));
/* Nomes que mudaram no guião, para caberem nas pílulas ou para se perceberem: as âncoras continuam a sair das cenas com o nome antigo */
const CURTO = { 'Casa de banho e cozinha': 'Duche', 'Duche e cozinha': 'Duche', 'Portas, móveis e rodapé': 'Portas e móveis', 'Platibanda': 'Remate' };   /* o cerâmico ficou só no duche (26 dez 2026): a cozinha leva o grés do chão */
for (const k in ancoras) if (Array.isArray(ancoras[k])) for (const p of ancoras[k]) p.rotulo = CURTO[p.rotulo] || p.rotulo;
const avisos = [], erros = [], porAcabar = [];
const FINAL = process.argv.includes('--final'), TRABALHO = process.env.POLI_OBRA || path.join(AQUI, '.trabalho'), VALORES = process.argv.includes('--com-valores');

/* Espaços que não partem: 1 000 000 €, 2,70 m, 60 x 60, 16 apartamentos ficam inteiros */
const NB = '\u00a0';
function limpo(t) {
  return String(t || '').trim()
    .replace(/(\d) (?=\d{3}(?!\d))/g, '$1' + NB)
    .replace(/(\d) (?=(€|%|m²|m|cm|mm|T[12]|apartamentos|meses)(?![\wà-ú]))/g, '$1' + NB)
    .replace(/(\d) a (?=\d)/g, '$1' + NB + 'a' + NB).replace(/([Pp]isos?) (?=\d)/g, '$1' + NB)
    .replace(/(\d) x (?=\d)/g, '$1' + NB + 'x' + NB)
    .replace(/(?<=^|\s)([AEOÀÉaeoàé]) (?=\S)/g, '$1' + NB)               /* uma letra sozinha não acaba a linha */
    .replace(/pré-(?=\p{L})/gu, 'pré\u2060-\u2060')
    .replace(/(\p{L})-(?=(?:se|os?|as?|l[oa]s?|n[oa]s?|lhes?)(?!\p{L}))/gu, '$1\u2060-\u2060');      /* "fazem-se" não se parte */
}
/* Nos títulos também não se parte no hífen: "fecha-se" fica inteiro (ver \u2060 em baixo) */
/* As regras de escrita da página. Mais palavras a evitar, uma por linha: palavras-a-evitar.txt na pasta de trabalho, fora do git */
const evitar = path.join(TRABALHO, 'palavras-a-evitar.txt');
const PROIBIDO = new RegExp(['[\\u2013\\u2014]', '--', '!'].concat(!fs.existsSync(evitar) ? [] : fs.readFileSync(evitar, 'utf8').split('\n').map(l => l.trim()).filter(Boolean)
  .map(l => l.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))).join('|'), 'i');
/* Dinheiro: o sinal, a palavra, ou um número por extenso como "100 mil" */
const EUROS = /€|\beuros?\b|\bEUR\b|\d\s*(?:mil\b|milh(?:ão|ões)\b)/i;
function visivel(id, t) {
  const m = PROIBIDO.exec(t); if (m) erros.push(id + ': "' + m[0] + '" em "' + t + '"');
  if (!VALORES && EUROS.test(t)) erros.push(id + ': valor em euros em "' + t + '" (só entra com --com-valores)');
  return limpo(t);
}

/* De que imagem veio cada ficheiro e se é definitivo */
const lerJson = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { return null; } };
const registo = lerJson(path.join(TRABALHO, 'registo-media.json')), hora = d => new Date(d).toLocaleString('pt-PT').replace(',', '');
const sha = f => cripto.createHash('sha1').update(fs.readFileSync(f)).digest('hex'), data = f => fs.statSync(f).mtimeMs;
const SCRIPT = { 'interiores.py': ['sala', 'cozinha', 'quarto', 'banho', 'materiais-interior', 'casa-inteira'], 'pormenores.py': ['corte', 'plantas', 'materiais-exterior'],
  'capa.py': ['capa'], 'montar-prazo.py': ['prazo'], 'cena-plataforma.js': ['plataforma'], 'capturar-plataforma.js': ['plataforma-'] };
/* um nome acabado em "-" cobre os ids que começam por ele (os ecrãs da plataforma: plataforma-alertas, ...) */
const scriptDe = id => Object.keys(SCRIPT).find(k => SCRIPT[k].some(n => id === n || n.endsWith('-') && id.startsWith(n))) || 'montagem.py';
/* base.py é a cena comum da montagem, dos pormenores e da capa. Um script que ainda não esteja nesta pasta não conta */
const alterado = s => Math.max(0, ...[s, /montagem|pormenores|capa/.test(s) ? 'base.py' : s].map(f => path.join(AQUI, f)).filter(f => fs.existsSync(f)).map(data));
const provisorios = [], antigos = {};
function origem(nome, id, h) {
  const r = registo && registo[h], s = scriptDe(id);
  if (!r || r.provisorio) provisorios.push(nome);
  let feito = data(path.join(MEDIA, nome));
  if (r && fs.existsSync(r.imagem)) {
    if (sha(r.imagem) !== r.imagem_sha1) porAcabar.push(id + ': ' + nome + ' é mais antigo do que a imagem, que foi refeita em ' + hora(data(r.imagem)) + ': voltar a montar');
    feito = data(r.imagem);
  }
  if (feito < alterado(s)) (antigos[s] = antigos[s] || []).push(nome);
}

/* Marca de versão: o conteúdo do ficheiro. Uma imagem nova tem um endereço novo e o navegador não mostra a antiga */
function versao(nome, id) {
  const f = path.join(MEDIA, nome);
  if (!fs.existsSync(f)) return '';
  const h = sha(f);
  if (!vistos.has(nome)) { vistos.add(nome); origem(nome, id, h); }
  return h.slice(0, 8);
}
const vistos = new Set();
/* Largura a dividir pela altura, lida do cabeçalho do ficheiro .webp */
function proporcao(nome) {
  const b = fs.readFileSync(path.join(MEDIA, nome)), tipo = b.toString('latin1', 12, 16);
  if (tipo === 'VP8X') return (1 + b.readUIntLE(24, 3)) / (1 + b.readUIntLE(27, 3));
  if (tipo === 'VP8L') { const n = b.readUInt32LE(21); return (1 + (n & 0x3fff)) / (1 + (n >> 14 & 0x3fff)); }
  return (b.readUInt16LE(26) & 0x3fff) / (b.readUInt16LE(28) & 0x3fff);
}

/* ---------- Composição ----------
   Grupos do índice, por esta ordem */
/* Um guião pode trazer os seus próprios grupos ("grupos": [[título, [ids]], ...]): o site público tem poucos capítulos e dois grupos só */
const GRUPOS = (guiaoTodo.grupos || [['A obra', ['capa', 'terreno', 'nucleo', 'paredes', 'lajes', 'fachada', 'varandas', 'cobertura', 'corte']],
  ['As casas', ['plantas', 'folhas', 'sala', 'cozinha', 'quarto', 'banho']], ['Os materiais', ['materiais-exterior', 'materiais-interior']],
  ['Para fechar', ['plataforma', 'equipamentos', 'parceiros', 'prazo', 'bairro', 'parceria']],
  ['Rua Quinta dos Pereiras', ['terreno-2-sitio', 'terreno-2-implantacao', 'terreno-2', 'preco']]])
  /* Só os capítulos do guião contam. Um grupo que fique com um capítulo só (o preço, quando o guião não tem os capítulos do terreno) junta-se
     ao grupo anterior: a apresentação genérica fecha com o preço em "Para fechar" */
  .map(g => [g[0], g[1].filter(id => guiao.some(c => c.id === id))]).filter(g => g[1].length)
  .reduce((gs, g) => { if (g[1].length < 2 && gs.length) gs[gs.length - 1][1].push(...g[1]); else gs.push(g); return gs; }, []);
/* A parte da imagem que tem de ficar à vista ao lado do texto: [x0, y0, x1, y1]. Do terreno às varandas é a mesma, para o edifício crescer
   sempre no mesmo sítio. Os capítulos que não estão aqui enquadram-se pelo foco e pelos pontos. Medir outra vez se a câmara mudar */
const OBRA = [0.086, 0.1, 0.681, 0.95];
/* Ao baixo (tablet deitado, computador, televisão) a imagem enche a janela e o que sobra corta-se: a guarda é o que tem de ficar à vista nesse corte,
   quando é mais do que a zona. Na obra é o edifício com a grua e os camiões; na plataforma são as etiquetas e o edifício (pedido do cliente de
   27 dez 2026: sem faixas ao lado da imagem, e a grua à vista) */
const OBRA_GRUA = [0.086, 0.1, 0.96, 0.95];
const GUARDA = { terreno: OBRA_GRUA, nucleo: OBRA_GRUA, paredes: OBRA_GRUA, lajes: OBRA_GRUA, fachada: OBRA_GRUA, varandas: OBRA_GRUA, prazo: [0.086, 0.1, 0.96, 0.88],
  plataforma: [0.09, 0.16, 0.97, 0.86] };
/* Imagens inteiras de fundo liso (plantas, casa inteira, implantação): ao baixo mostram-se inteiras e o fundo continua para lá delas; as outras
   imagens inteiras (plataforma, materiais, fotografia aérea) enchem a janela como as restantes */
const LISO = new Set(['plantas', 'equipamentos', 'terreno-2-implantacao']);
const ZONA = { terreno: OBRA, nucleo: OBRA, paredes: OBRA, lajes: OBRA, fachada: OBRA, varandas: OBRA, prazo: [0.086, 0.1, 0.681, 0.88], cobertura: [0.12, 0.08, 0.82, 1],
  /* Na capa é o edifício: o texto fica no céu, à esquerda dele ou, ao alto, por cima. O fecho mostra a mesma imagem */
  capa: [0.47, 0.245, 0.935, 0.875], 'capa-m': [0.085, 0.415, 0.915, 0.79], preco: [0.47, 0.245, 0.935, 0.875], 'preco-m': [0.085, 0.415, 0.915, 0.79], fecho: [0.47, 0.245, 0.935, 0.875], 'fecho-m': [0.085, 0.415, 0.915, 0.79],
  /* O bairro: a fileira da frente e as de trás, com o horizonte. O terreno 2: os dois blocos, o limite e a cidade ao fundo */
  bairro: [0.12, 0.05, 0.7, 0.92], 'terreno-2': [0.35, 0.03, 0.87, 0.99], 'terreno-2-sitio': [0.2, 0.02, 0.8, 0.98], 'terreno-2-implantacao': [0.205, 0, 0.81, 1],
  /* Ao alto, os dois pisos ocupam a altura toda da janela */
  'plantas-m': [0.03, 0.055, 0.97, 0.945],
  /* A mesa das amostras: as seis inteiras, com mesa à volta */
  'materiais-interior': [0.21, 0.255, 0.775, 0.755] };
/* Os ecrãs da plataforma: a parte de cada imagem que se mostra com o texto à vista, [x0, y0, x1, y1]. De fora ficam a barra da plataforma e o título do
   topo, que ao lado do texto pareciam ser da página. O filme passa inteiro. "-baixa" é para ecrãs largos com pouca altura, onde a tabela toda ficava
   com a letra pequena de mais; "pontos", para os que se veem na própria imagem do capítulo. Medir outra vez se as capturas mudarem */
const RECORTE = {
  'plataforma-m': [0, 0.02, 1, 0.98],   /* a cena ao alto. Ao baixo mostra-se inteira, com o céu e o chão a continuarem para lá dela (margens) */
  'plataforma-alertas': [0.243, 0.094, 0.915, 0.985], 'plataforma-alertas-m': [0, 0.235, 1, 0.845],
  'plataforma-energia': [0.243, 0.575, 0.918, 0.99],      /* só a cadeia de permilagens: sem o gráfico de potência (nunca se mostram kW) */
  'plataforma-casa': [0.243, 0.094, 0.69, 1], 'plataforma-casa-m': [0, 0.235, 1, 0.85],      /* a planta e o aviso; sem a coluna da direita (kWh) */
  'plataforma-privacidade': [0.548, 0.22, 0.929, 0.907], 'plataforma-privacidade-m': [0, 0.145, 1, 0.85],
  'materiais-exterior-m': [0, 0, 1, 1],      /* o mosaico ao alto: inteiro, com a mesma folga à volta */
  pontos: { 'plataforma-m': { Estado: [0, 0.02, 1, 0.98] } }
};
/* Letras escritas sobre a imagem: [texto, x, y, lado]. e: começa ali, por cima do ponto; d: acaba ali; c: centrado */
const LETRAS = {
  plantas: [['Pisos 1 a 3', 0.047, 0.098, 'e'], ['Piso 0', 0.533, 0.098, 'e'], ['T1', 0.1488, 0.33, 'c'], ['T2', 0.304, 0.33, 'c'], ['T1', 0.1488, 0.587, 'c'], ['T2', 0.304, 0.587, 'c'],
    ['T1', 0.6345, 0.33, 'c'], ['T2', 0.786, 0.33, 'c'], ['T1', 0.6345, 0.587, 'c'], ['T1', 0.837, 0.587, 'c']],
  'plantas-m': [['Pisos 1 a 3', 0.205, 0.095, 'd'], ['Piso 0', 0.205, 0.505, 'd'], ['T1', 0.3627, 0.17, 'c'], ['T2', 0.563, 0.17, 'c'], ['T1', 0.3627, 0.328, 'c'], ['T2', 0.563, 0.328, 'c'],
    ['T1', 0.3627, 0.585, 'c'], ['T2', 0.563, 0.585, 'c'], ['T1', 0.3627, 0.755, 'c'], ['T1', 0.62, 0.755, 'c']]
};
/* Ver de perto: onde a câmara para quando não é no próprio ponto: [x, y, parte da largura da imagem que se vê]. Com "marca: 0" o quadrado
   não aparece (o ponto é a legenda de um piso inteiro) */
const VISTA = {
  plantas: { 'Pisos 1 a 3': { v: [0.258, 0.47, 0.5], marca: 0 }, 'Piso 0': { v: [0.747, 0.48, 0.5], marca: 0 } },
  'plantas-m': { 'Pisos 1 a 3': { v: [0.5, 0.27, 0.72], marca: 0 }, 'Piso 0': { v: [0.5, 0.7, 0.72], marca: 0 } },
};

/* ---------- Plantas ---------- */
const PASTA = path.join(DOCS, 'plantas');
/* Os ficheiros de cada peça, pela ordem por que se pedem. O PDF não faz parte do desenho: é a ligação do capítulo */
const PECAS = { plantas: ['plantas/visor.css', 'plantas/plantas-dados.js', 'plantas/visor.js'], parceiros: ['pecas/parceiros.css', 'pecas/parceiros.js'],
  prazo: ['pecas/diagrama-prazo.css', 'pecas/diagrama-prazo.js'] };
const PDF = 'plantas/PoliLiving-plantas.pdf';
const marcado = f => { const q = path.join(DOCS, f); return fs.existsSync(q) ? f + '?v=' + sha(q).slice(0, 8) : ''; };
const pecas = {};
for (const c of guiao) if (c.peca) {
  if (!PECAS[c.peca]) { erros.push(c.id + ': não há a peça "' + c.peca + '"'); continue; }
  pecas[c.peca] = PECAS[c.peca].map(marcado);
  PECAS[c.peca].forEach((f, i) => { if (!pecas[c.peca][i] && c.peca !== 'plantas') porAcabar.push(c.id + ': falta ' + f); });
}
/* As folhas das plantas só contam quando o guião tem a peça (o site público não a tem) */
let plantasMal = !guiao.some(c => c.peca === 'plantas') ? '' : PECAS.plantas.concat(PDF).filter(f => !marcado(f)).map(f => 'falta ' + f).join(', ');
if (!plantasMal && guiao.some(c => c.peca === 'plantas')) try { execFileSync(process.execPath, [path.join(AQUI, 'gerar-plantas.js'), '--verificar'], { stdio: 'pipe' }); } catch (e) { plantasMal = String(e.stderr || e.message).trim().split('\n').pop(); }
if (plantasMal) porAcabar.push('plantas: ' + plantasMal);
/* As folhas e as casas de cada uma, com o texto que a página mostra quando se escolhem */
function folhas() {
  if (!marcado(PECAS.plantas[1])) return [];
  const janela = {}; new Function('window', fs.readFileSync(path.join(DOCS, PECAS.plantas[1]), 'utf8'))(janela);
  const t = s => visivel('folhas', s), F = janela.POLI_PLANTAS.folhas, quartos = tipo => F.find(f => f.titulo === tipo).resumo.split(',')[0];
  return F.map(f => ({ id: f.id, rotulo: t(f.separador), titulo: t(f.titulo), detalhe: t(f.resumo), nota: f.aviso ? t(f.aviso) : undefined,
    casas: f.casas.map(c => ({ id: c.id, titulo: t(c.titulo), material: t(quartos(c.tipo)), detalhe: t('Cerca de ' + c.area + ' m² brutos, com varanda.') })) }));
}

/* ---------- Prazo ----------
   Os pontos do capítulo são as fases de prazo.json. O diagrama recebe só o que desenha: as notas do ficheiro não vão para a página */
function prazo(c) {
  const p = ler('prazo.json'), t = s => visivel(c.id, s), M = p.meses, curto = c.fases || {};
  const mal = m => erros.push(c.id + ': prazo.json, ' + m), n = v => typeof v === 'number' && v >= 0 && v <= M;
  if (!(M > 0) || !Array.isArray(p.fases) || !p.fases.length) { mal('faltam meses ou fases'); return { pontos: [], dados: null }; }
  if (!p.entrega || !n(p.entrega[0]) || !n(p.entrega[1])) mal('a janela de entrega não cabe em ' + M + ' meses');
  for (const f of p.fases) if (!n(f.inicio) || !n(f.fim) || f.fim <= f.inicio) mal(f.rotulo + ': de ' + f.inicio + ' a ' + f.fim + ' não cabe em ' + M + ' meses');
  const marcas = p.filme && p.filme.marcas;
  if (marcas && !marcas.every((q, i) => q[0] >= 0 && q[0] <= 1 && n(q[1]) && (!i || q[0] > marcas[i - 1][0] && q[1] >= marcas[i - 1][1]))) mal('as marcas do filme não andam sempre para a frente');
  return {
    pontos: p.fases.map(f => ({ rotulo: f.rotulo, material: f.material, detalhe: f.detalhe, de: f.imagem, pilula: curto[f.id], sem_marca: true })),
    dados: { meses: M, entrega: p.entrega, fases: p.fases.map(f => ({ rotulo: t(f.rotulo), curto: curto[f.id] ? t(curto[f.id]) : undefined, inicio: f.inicio, fim: f.fim })), filme: marcas ? { marcas } : undefined }
  };
}

/* Miniatura de menos de 1 kB escrita na própria página: numa rede lenta, abrir a apresentação nunca mostra um ecrã vazio. A da capa é maior.
   Só se volta a fazer quando a imagem muda */
const atuais = Object.fromEntries((JSON.parse((/id="dados">([\s\S]*?)<\/script>/.exec(fs.readFileSync(PAGINA, 'utf8')) || [0, '{}'])[1] || '{}').capitulos || []).map(c => [c.id, c]));
function miniatura(id, img, forma) {
  const a = atuais[id], grande = id === 'capa', campo = forma ? 'miniM' : 'mini', filme = forma + '.mp4';
  /* A da capa é a primeira imagem do filme, com as casas ainda às escuras: o filme arranca de onde ela está */
  const f = grande && fs.existsSync(path.join(MEDIA, id + filme)) ? id + filme : id + forma + '.webp';
  if (a && a[campo] && a[forma ? 'imgM' : 'img'] === img && (!grande || a[forma ? 'clipM' : 'clip'] === (versao(id + filme, id) || undefined) && a.cheia)) return a[campo];
  try {
    return execFileSync('ffmpeg', ['-v', 'error', '-i', path.join(MEDIA, f), '-vf', 'scale=' + (grande ? forma ? '216:384' : '384:216' : '64:36') + ':flags=area', '-c:v', 'libwebp', '-quality', '50', '-frames:v', '1', '-f', 'webp', '-']).toString('base64');
  } catch (e) { avisos.push(id + ': sem miniatura (falta o ffmpeg)'); return ''; }
}
/* As imagens do índice vão num bloco à parte, no fim da página: não atrasam o primeiro ecrã nem pedem a imagem grande ao telemóvel */
const htmlAtual = fs.readFileSync(PAGINA, 'utf8'), miudasAtuais = JSON.parse((/id="miudas">([\s\S]*?)<\/script>/.exec(htmlAtual) || [0, '{}'])[1] || '{}');
function miuda(id, img, ficheiro) {
  const a = miudasAtuais[id];
  if (a && a[0] === img) return a;
  try {
    return [img, execFileSync('ffmpeg', ['-v', 'error', '-i', path.join(MEDIA, (ficheiro || id) + '.webp'), '-vf', 'scale=320:180:flags=area', '-c:v', 'libwebp', '-quality', '52', '-frames:v', '1', '-f', 'webp', '-']).toString('base64')];
  } catch (e) { avisos.push(id + ': sem imagem no índice (falta o ffmpeg)'); return null; }
}
/* Uma imagem que se mostra inteira não enche o ecrã. Se as margens dela forem um fundo liso, o fundo continua para lá da imagem: guarda-se a cor
   e, quando a luz varia, a primeira e a última linha de píxeis. Um mosaico de imagens fica sobre branco */
function margens(ficheiro, forcar) {
  /* forcar: as margens continuam a imagem mesmo que as beiras variem (a cena da plataforma: céu em cima, chão molhado em baixo), medidas numa
     faixa mais alta para não ficarem riscas */
  const f = path.join(MEDIA, ficheiro), N = 24, alt = forcar ? 40 : 4;
  const linha = (y, fim) => execFileSync('ffmpeg', ['-v', 'error', '-i', f, '-vf', 'crop=iw:' + alt + ':0:' + y + ',scale=' + N + ':1:flags=area', '-frames:v', '1'].concat(fim));
  const cru = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], png = ['-f', 'image2pipe', '-c:v', 'png', '-pix_fmt', 'rgb24', '-'];
  try {
    const dif = b => Math.max(...[...Array(N - 1).keys()].map(i => Math.max(...[0, 1, 2].map(k => Math.abs(b[3 * i + k] - b[3 * i + 3 + k])))));
    const t = linha('0', cru), b = linha('ih-' + alt, cru);
    if (!forcar && Math.max(dif(t), dif(b)) > 9) return { fundo: '#ffffff' };
    const meio = k => Math.round([...Array(N).keys()].reduce((s, i) => s + t[3 * i + k] + b[3 * i + k], 0) / (2 * N));
    const cor = '#' + [0, 1, 2].map(k => meio(k).toString(16).padStart(2, '0')).join('');
    const varia = Math.max(...[t, b].map(l => Math.max(...[...l].map((v, i) => Math.abs(v - meio(i % 3))))));
    return varia < 5 && !forcar ? { fundo: cor } : { fundo: cor, margens: [linha('0', png).toString('base64'), linha('ih-' + alt, png).toString('base64')] };
  } catch (e) { avisos.push(ficheiro + ': margens por medir (falta o ffmpeg)'); return { fundo: '#ffffff' }; }
}

/* A cor de cima da imagem da capa: num telemóvel, a barra do navegador continua o céu */
function topo(ficheiro) {
  try {
    const b = execFileSync('ffmpeg', ['-v', 'error', '-i', path.join(MEDIA, ficheiro), '-vf', 'crop=iw:ih/20:0:0,scale=1:1:flags=area', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']);
    return '#' + b.toString('hex', 0, 3);
  } catch (e) { avisos.push(ficheiro + ': cor do céu por medir (falta o ffmpeg)'); return '#1d2b4a'; }
}

/* As imagens que só aparecem num ponto: um nome da pasta media que não é um capítulo. Mostram-se com o enquadramento do capítulo */
const soltas = {}, ids = new Set(guiao.map(c => c.id));
function solta(nome, c) {
  if (ids.has(nome) || soltas[nome]) return;
  const m = soltas[nome] = { id: nome, img: versao(nome + '.webp', nome), imgM: versao(nome + '-m.webp', nome), imgG: versao(nome + '-g.webp', nome) };
  if (!m.img) porAcabar.push(c.id + ': falta media/' + nome + '.webp');
  if (m.imgM) m.am = +proporcao(nome + '-m.webp').toFixed(4);
  for (const k of ['imgM', 'imgG']) if (!m[k]) delete m[k];
  if (c.inteira) m.inteira = 1;
  if (ZONA[nome] || ZONA[c.id]) m.zona = ZONA[nome] || ZONA[c.id];
  recortar(m, nome);
}
/* A janela à volta de um recorte é cinzenta, para o ecrã se destacar da coluna do texto, que é branca */
function recortar(m, nome) {
  if (RECORTE[nome]) Object.assign(m, { recorte: RECORTE[nome], fundo: '#f1efeb' });
  if (RECORTE[nome + '-baixa']) m.recorteB = RECORTE[nome + '-baixa'];
  if (m.imgM && RECORTE[nome + '-m']) Object.assign(m, { recorteM: RECORTE[nome + '-m'], fundoM: '#f1efeb' });
}

const capitulos = guiao.map(c => {
  const id = c.id, t = s => visivel(id, s), foco = (interiores[id] && interiores[id].foco) || c.foco;
  const larga = ancoras[id] || (c.imagem_de && ancoras[c.imagem_de]) || [], alta = ancoras[id + '-m'] || (c.imagem_de && ancoras[c.imagem_de + '-m']) || [];      /* imagem emprestada: as âncoras dela */
  const acha = (lista, r) => lista.find(p => p.rotulo === r) || {};
  const fases = c.peca === 'prazo' ? prazo(c) : null;
  if (fases) c.pontos = fases.pontos;
  /* o prazo empresta a imagem das varandas mas os pontos são só as fases: os pontos da âncora emprestada não entram (27 dez 2026: as teclas 8 e 9 abriam "Postes" e "Rede" no prazo) */
  /* sem_pontos: o capítulo não mostra nenhum ponto de perto, nem os da âncora (o site público é só a história, sem pormenor) */
  const nomes = c.sem_pontos ? [] : c.pontos.map(p => p.rotulo).concat(fases ? [] : larga.map(p => p.rotulo).filter(r => !c.pontos.some(p => p.rotulo === r)));
  const vista = Object.assign({}, VISTA[id]), vistaM = Object.assign({}, VISTA[id + '-m']);
  const pontos = nomes.map(r => {
    const g = c.pontos.find(p => p.rotulo === r) || {}, a = acha(larga, r), m = acha(alta, r);
    for (const k of ['material', 'detalhe']) if (g[k] && a[k] && g[k] !== a[k]) avisos.push(id + ', ' + r + ': o guião diz "' + g[k] + '" e a âncora "' + a[k] + '"; fica o guião');
    if (!g.rotulo) avisos.push(id + ', ' + r + ': ponto só na âncora, não está no guião');
    if (a.x == null && !g.sem_marca) porAcabar.push(id + ', ' + r + ': sem âncora, fica como pílula');
    const p = { rotulo: t(r), material: t(g.material || a.material), detalhe: t(g.detalhe || a.detalhe) };
    if (a.x != null) { p.x = a.x; p.y = a.y; }
    if (m.x != null) { p.xm = m.x; p.ym = m.y; }
    if (vista[r]) { p.v = vista[r].v; if (vista[r].marca === 0) p.semMarca = 1; }
    if (vistaM[r]) p.vm = vistaM[r].v;
    if (g.sem_marca) p.semMarca = 1;
    if (g.pilula) p.pilula = t(g.pilula);
    if (g.de) { p.de = g.de; solta(g.de, c); }
    for (const [fim, campo] of [['', 'recorte'], ['-baixa', 'recorteB'], ['-m', 'recorteM']]) { const q = RECORTE.pontos[id + fim]; if (q && q[r]) p[campo] = q[r]; }
    return p;
  });
  const s = { id, titulo: t(c.titulo).replace(/(\p{L})-(?=\p{L})/gu, '$1\u2060-\u2060'), indice: t(c.indice || c.titulo), texto: t(c.texto), nota: t(c.nota), alt: t(c.alt || c.titulo), pontos };
  const palavras = s.texto.split(' ').filter(Boolean).length;
  if (palavras > 25) erros.push(id + ': ' + palavras + ' palavras (máximo 25)');
  s.grupo = GRUPOS.findIndex(g => g[1].includes(id));
  if (s.grupo < 0) { s.grupo = 0; avisos.push(id + ': sem grupo no índice, fica em "' + GRUPOS[0][0] + '"'); }
  if (foco) s.foco = foco;
  if (ZONA[id]) s.zona = ZONA[id];
  if (GUARDA[id]) s.guarda = GUARDA[id];
  if (LISO.has(id)) s.liso = 1;
  if (c.inteira) s.inteira = 1;
  if (c.peca) s.peca = c.peca;
  if (c.peca === 'plantas') { s.folhas = folhas(); if (marcado(PDF)) s.ligacao = { texto: 'Abrir as folhas em PDF', curto: 'PDF', href: marcado(PDF) }; }
  if (fases) s.prazo = fases.dados;
  if (c.ligacao) {
    const l = c.ligacao, dentro = !/^(\.\.\/|https:|mailto:)/.test(l.href) && !/[?#]/.test(l.href), href = dentro ? marcado(l.href) : l.href;
    if (!href) porAcabar.push(id + ': falta ' + l.href); else s.ligacao = { texto: t(l.texto), curto: l.curto, href, descarregar: l.descarregar ? 1 : undefined };
  }
  if (c.ligacoes) {                                   /* várias peças para descarregar no mesmo capítulo */
    s.ligacoes = [];
    for (const l of c.ligacoes) {
      const dentro = !/^(\.\.\/|https:|mailto:)/.test(l.href) && !/[?#]/.test(l.href), href = dentro ? marcado(l.href) : l.href;
      if (!href) porAcabar.push(id + ': falta ' + l.href); else s.ligacoes.push({ texto: t(l.texto), curto: l.curto, href, descarregar: l.descarregar ? 1 : undefined, mesma: l.mesma ? 1 : undefined });
    }
    /* ligacoes_rotulo: o começo da frase das ligações ("" para só os nomes); sem ele a página diz "Descarregar em PDF: " */
    if (c.ligacoes_rotulo != null) s.ligacoesRotulo = t(c.ligacoes_rotulo);
    if (!s.ligacoes.length) delete s.ligacoes;
  }
  if (c.pontos_nome) s.pontosNome = t(c.pontos_nome);
  if (c.cheia) { s.cheia = 1; s.botao = t(c.botao); s.textoAos = c.texto_s; }
  if (ZONA[id + '-m']) s.zonaM = ZONA[id + '-m'];
  if (c.nota_fixa) s.notaFixa = 1;
  if (LETRAS[id]) s.letras = LETRAS[id];
  if (LETRAS[id + '-m']) s.letrasM = LETRAS[id + '-m'];
  /* As peças que tomam o lugar da imagem não precisam dela */
  const semImagem = c.peca === 'plantas' || c.peca === 'parceiros', im = c.imagem_de || id;
  if (semImagem) s.semImagem = 1;
  if (c.imagem_de) s.imagemDe = im;
  /* Frases que começam por um valor em euros: a página mostra-as em grande. O valor não vai para o índice nem para o nome do separador */
  const frases = (s.titulo + ' ' + s.texto).match(/[^.]+\./g) || [], euro = /^\s*([\d\u00a0]+€) (.+)$/;
  const valores = frases.map(f => euro.exec(f)).filter(Boolean).map(m => ({ valor: m[1], legenda: m[2] }));
  if (c.valores && !Array.isArray(c.valores)) erros.push(id + ': os valores têm de ser uma lista de {valor, legenda}');
  else if (c.valores && c.valores.length) {
    s.valores = c.valores.map(v => ({ valor: t(v.valor), legenda: t(v.legenda) }));
    s.resto = s.texto; s.indice = t(c.indice || 'O preço.');
  } else if (valores.length) {
    s.valores = valores;
    s.resto = frases.filter(f => !euro.test(f)).join('').trim();
    s.indice = 'O preço.';
  }
  s.img = versao(im + '.webp', im); s.clip = versao(id + '.mp4', id);
  s.imgM = versao(im + '-m.webp', im); s.clipM = versao(id + '-m.mp4', id);
  s.vida = versao(id + '-vida.mp4', id); s.vidaM = versao(id + '-vida-m.mp4', id);          // o filme em ciclo que continua por cima da imagem final
  s.imgG = versao(im + '-g.webp', im);
  if (s.imgM) s.imgMG = versao(im + '-m-g.webp', im);
  if (s.img && c.inteira) Object.assign(s, margens(im + '.webp', c.id === 'plataforma'));
  if (s.imgM) s.am = +proporcao(im + '-m.webp').toFixed(4);
  if (s.imgM && c.inteira) { const f = margens(im + '-m.webp'); s.fundoM = f.fundo; if (f.margens) s.margensM = f.margens; }
  recortar(s, id);
  if (s.recorte) delete s.margens;
  if (s.recorteM) delete s.margensM;
  if (s.img && !c.imagem_de) s.mini = miniatura(id, s.img, '');
  if (c.cheia && s.imgM) s.miniM = miniatura(id, s.imgM, '-m');
  if (c.cheia && s.img) { s.topo = topo(id + '.webp'); if (s.imgM) s.topoM = topo(id + '-m.webp'); }
  if (!s.img && !semImagem) porAcabar.push(id + ': falta media/' + im + '.webp');
  if (c.duracao_s && !s.clip) porAcabar.push(id + ': falta media/' + id + '.mp4 (o capítulo entra só com a imagem)');
  if (s.imgM && c.duracao_s && !s.clipM) avisos.push(id + ': há imagem ao alto sem clip ao alto');
  if (s.imgM) for (const p of pontos) if (p.xm == null && !p.semMarca) porAcabar.push(id + '-m, ' + p.rotulo + ': imagem ao alto sem âncora');
  for (const k of Object.keys(s)) if (s[k] === '' && k !== 'ligacoesRotulo') delete s[k];      /* o rótulo vazio das ligações é de propósito */
  if (!s.nota) s.nota = '';
  return s;
});

/* Uma imagem ao alto que só existe em parte dos pontos mudava de forma a meio do capítulo */
for (const c of capitulos) for (const p of c.pontos) if (p.de && soltas[p.de] && !!soltas[p.de].imgM !== !!c.imgM) porAcabar.push(c.id + ', ' + p.rotulo + ': falta ' + (c.imgM ? 'a imagem ao alto media/' + p.de + '-m.webp' : 'a imagem ao alto do capítulo'));
for (const c of capitulos) for (const p of c.pontos) if (p.de && !soltas[p.de] && !capitulos.some(q => q.id === p.de && q.img)) porAcabar.push(c.id + ', ' + p.rotulo + ': o capítulo "' + p.de + '" não tem imagem');
for (const f of Object.values(pecas).flat().filter(f => /\.js\?/.test(f)).map(f => f.split('?')[0])) {
  const m = !VALORES && /\d[\d\s.,]*(?:€|euros?\b)/i.exec(fs.readFileSync(path.join(DOCS, f), 'utf8'));
  if (m) erros.push(f + ': valor em euros "' + m[0] + '" (só entra com --com-valores)');
}

const usados = new Set(Object.values(soltas).concat(capitulos.map(c => Object.assign({}, c, { id: c.imagemDe || c.id, clip: '', clipM: '' }))).flatMap(m => [m.img && m.id + '.webp', m.imgM && m.id + '-m.webp', m.imgG && m.id + '-g.webp', m.imgMG && m.id + '-m-g.webp'])
  .concat(capitulos.flatMap(c => [c.img && c.id + '.webp', c.clip && c.id + '.mp4', c.imgM && c.id + '-m.webp', c.clipM && c.id + '-m.mp4', c.vida && c.id + '-vida.mp4', c.vidaM && c.id + '-vida-m.mp4', c.imgG && c.id + '-g.webp', c.imgMG && c.id + '-m-g.webp'])).filter(f => f && fs.existsSync(path.join(MEDIA, f))));
if (provisorios.length) porAcabar.push((provisorios.length === usados.size ? 'todos os ficheiros de media são provisórios' : 'provisórios: ' + provisorios.join(', ')) + (registo ? '' : ' (não há registo de origem em ' + TRABALHO + ')'));
for (const s of Object.keys(antigos)) avisos.push('mais antigos do que ' + s + ' (alterado em ' + hora(alterado(s)) + '): ' + antigos[s].join(', '));
for (const f of fs.existsSync(MEDIA) ? fs.readdirSync(MEDIA) : []) if (!usados.has(f)) avisos.push('media/' + f + ' não é usado por nenhum capítulo');
(FINAL ? erros : avisos).push(...porAcabar);
if (avisos.length) console.log('Avisos:\n  ' + avisos.join('\n  '));
if (erros.length) { console.error('Nada foi escrito:\n  ' + erros.join('\n  ')); process.exit(1); }
const html = htmlAtual;
const bloco = id => new RegExp('(<script type="application/json" id="' + id + '">)[\\s\\S]*?(</script>)');
for (const id of ['dados', 'miudas']) if (!bloco(id).test(html)) { console.error('Não encontro o bloco "' + id + '" em ' + PAGINA); process.exit(1); }
const json = o => JSON.stringify(o).replace(/</g, '\\u003c');
const dados = '{"grupos":' + json(GRUPOS.map(g => g[0])) + ',"pecas":' + json(pecas) + ',"soltas":' + json(soltas) + ',"capitulos":[\n' + capitulos.map(json).join(',\n') + '\n]}';
const miudas = '{\n' + capitulos.filter(c => c.img && !c.peca).map(c => [c.id, miuda(c.id, c.img, c.imagemDe)])      /* a imagem emprestada (equipamentos) dá a sua miniatura ao capítulo; uma peça fica com o desenho */.filter(m => m[1]).map(m => json(m[0]) + ':' + json(m[1])).join(',\n') + '\n}';
const novo = html.replace(bloco('dados'), (_, a, b) => a + dados + b).replace(bloco('miudas'), (_, a, b) => a + miudas + b)
  .replace(/<title>[^<]*<\/title>/, '<title>' + capitulos[0].indice + ' PoliLiving</title>');
/* Última guarda: o texto fixo da página, fora dos blocos gerados e do código */
const fixo = novo.replace(/<(script|style)[\s\S]*?<\/\1>/g, ' ');
if (!VALORES && EUROS.test(fixo)) { console.error('Nada foi escrito:\n  valor em euros no texto fixo da página: "' + fixo.slice(Math.max(0, fixo.search(EUROS) - 30)).slice(0, 80).trim() + '"'); process.exit(1); }
if (process.argv.includes('--verificar')) {
  console.log(novo === html ? 'Página em dia.' : 'Página desatualizada: correr sem --verificar.');
  if (plantasMal) console.log('Plantas: ' + plantasMal);
  process.exit(novo === html && !plantasMal ? 0 : 1);
}
if (novo !== html) fs.writeFileSync(PAGINA, novo);
console.log(capitulos.length + ' capítulos, ' + capitulos.filter(c => c.clip).length + ' com clip, ' + capitulos.reduce((n, c) => n + c.pontos.length, 0) + ' pontos.');
