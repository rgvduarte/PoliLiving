// Cartazes da landing: os quadros fixos de cada passo (e o fundo do fecho) renderizados pela própria página em WebGL,
// com movimento reduzido, e gravados em WebP para quem não tem WebGL ou JavaScript. Dois tons: claro e escuro (sufixo -escuro).
// Reprodutível: a página desenha cada passo com a geometria mestre e os materiais; este script só captura as telas.
// Também imprime o estilo da planta do passo 2 por cima do cartaz (percentagens), para o HTML fixo.
// O esboço de carga (esboco-0) é o passo 0 sem o chão: a página carrega com o chão escondido e só se captura esse quadro.
// O esboço sai recortado à caixa do modelo (a que a câmara enquadra), com FOLGA a toda a volta: a página mostra-o só com CSS, antes
// de qualquer script, contido e centrado na área das margens do passo 0 e ampliado 1 + 2 * FOLGA (ver .esboco img na página).
// As larguras reais dos recortes vão no srcset do HTML e da pré-carga: o script imprime-as.
// Os quadros fixos desenham-se na largura exata da figura; o script acerta a janela para a figura ter a largura pedida.
// Depois de desenhado, cada quadro passa de tela a imagem PNG (img[data-gl], os mesmos píxeis): lê-se uma ou outra.
// Larguras: 720 (telemóvel a 2x), 1280 (telemóvel a 3x, cerca de 1080 píxeis) e 1600 (portátil a 2x, cerca de 1530 píxeis).
// Decisão: sem escalão de 2048. Num ecrã largo a 2x (1680 CSS ou mais) o cartaz de 1600 fica ampliado 1,13 a 1,31x, mas só se vê
// sem WebGL ou enquanto o WebGL não desenha os quadros fixos, e o total tem de ficar perto de 2 MB.
// Captura a deviceScaleFactor 1: a tela tem exatamente a largura do escalão, sem ampliar.
// Qualidade 73: as fiadas desenhadas na rede custam bytes; com 73 os 44 cartazes ficam abaixo de 2 000 000 bytes (com 75, perto de 2,04 MB).
// uso: node tools/preview/cartazes.js [docsDir] [saida] [larguras, por omissão 1600,1280,720] [qualidade WebP, por omissão 73]
// O passo Plataforma incluída (a figura .vista[data-ecra]) é um ecrã em HTML, sem cartaz: fica de fora. Os nomes dos ficheiros são os de
// antes desse passo (a mesma regra de nomeCartaz() na página): passo-4 e passo-5 são a energia e os blocos, nos passos 5 e 6.
// requer: playwright (chromium) e python3 com Pillow
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os'), {execFileSync} = require('child_process');
const RAIZ = path.resolve(process.argv[2] || path.join(__dirname, '../../docs'));
const SAIDA = path.resolve(process.argv[3] || path.join(RAIZ, 'img/v2'));
const LARG = (process.argv[4] || '1600,1280,720').split(',').map(Number);
const QUAL = +(process.argv[5] || 73);
const VEND = path.join(__dirname, 'vendor');
const FOLGA = 0.02;
const TIPOS = {'.woff2': 'font/woff2', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml'};
const VISTAS = '.vista:not([data-ecra])';

// Espera pelos quadros desenhados em WebGL na largura pedida (todos, ou só os estados indicados)
function quadrosProntos(p, L, estados) {
  return p.waitForFunction(([L, estados, VISTAS]) => {
    const figs = [...document.querySelectorAll(VISTAS)].filter(f => !estados || estados.includes(+f.dataset.estado));
    return figs.length && figs.every(f => { const c = f.querySelector('canvas, img[data-gl]'); return f.hasAttribute('data-pronto') && c && (!L || (c.naturalWidth || c.width) === L); });
  }, [L || 0, estados || null, VISTAS], {timeout: 180000});
}
async function pagina(b, largura, tom, opc = {}) {
  const p = await b.newPage({viewport: {width: largura, height: 1000}, deviceScaleFactor: 1, reducedMotion: 'reduce', colorScheme: tom === 'escuro' ? 'dark' : 'light'});
  const erros = [];
  p.on('pageerror', e => erros.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/img\/v2\//.test(m.location().url || '')) erros.push(m.text()); });
  await p.route('**/*', r => {
    const u = new URL(r.request().url());
    if (u.host === 'site.local') {
      const f = path.join(RAIZ, decodeURIComponent(u.pathname));
      if (!f.startsWith(RAIZ) || !fs.existsSync(f)) return r.fulfill({status: 404, body: 'missing'});
      let corpo = fs.readFileSync(f);
      /* Esboço: o chão continua na cena (limites e anel iguais), só não se desenha */
      if (opc.semChao && path.basename(f) === 'materiais.js') corpo = Buffer.concat([corpo, Buffer.from('\n;(function () { var c = POLI_MAT.chao; POLI_MAT.chao = function () { var r = c.apply(this, arguments); r.malha.visible = false; return r; }; })();\n')]);
      /* Caixa do modelo no quadro fixo do passo 0 (píxeis do quadro), para o recorte do esboço */
      if (opc.semChao && path.basename(f) === 'index.html') {
        const ancora = '  function esbocar() {', t = corpo.toString();
        if (t.indexOf(ancora) < 0) throw new Error('index.html sem esbocar()');
        corpo = t.replace(ancora, '  window.__caixaEsboco = function (w, h) { var sp = estado(0, false); sp.m = MARG_P; sp.foco = 0; return camara(sp, w, h, false).caixa; };\n' + ancora);
      }
      return r.fulfill({body: corpo, contentType: TIPOS[path.extname(f)] || 'text/html'});
    }
    for (const n of ['three.min.js', 'gsap.min.js', 'ScrollTrigger.min.js']) if (u.pathname.endsWith(n)) return r.fulfill({path: path.join(VEND, n), contentType: 'text/javascript'});
    return r.abort();
  });
  await p.addInitScript(LER);
  await p.goto('http://site.local/index.html?qualidade=alta');
  return {p, erros};
}
// Píxeis de um quadro fixo (tela ou a imagem PNG em que passou), em PNG: [largura, altura, dataURL]
const LER = `window.__lerQuadro = function (c) {
  if (!c) return null;
  if (c.tagName === 'CANVAS') return [c.width, c.height, c.toDataURL('image/png')];
  const t = document.createElement('canvas');
  t.width = c.naturalWidth; t.height = c.naturalHeight;
  t.getContext('2d').drawImage(c, 0, 0);
  return [t.width, t.height, t.toDataURL('image/png')];
};`;
// Ajusta a janela até as figuras terem a largura pedida (a do escalão) e espera que a página volte a desenhar os quadros nela
async function larguraFiguras(p, alvo, estados) {
  for (let i = 0; i < 6; i++) {
    const w = await p.evaluate(V => Math.round(document.querySelector(V).getBoundingClientRect().width), VISTAS);
    if (w === alvo) { await quadrosProntos(p, alvo, estados); return true; }
    const v = p.viewportSize();
    await p.setViewportSize({width: Math.max(320, Math.round(v.width + (alvo - w) * (v.width > 899 ? 12 / 7 : 1))), height: 1000});
    await p.waitForTimeout(400);
  }
  return false;
}
function webp(png, destino) {
  execFileSync('python3', ['-I', '-c', 'import sys\nfrom PIL import Image\nim = Image.open(sys.argv[1])\nim.save(sys.argv[2], "WEBP", quality=int(sys.argv[3]), method=6, alpha_quality=80)', png, destino, String(QUAL)]);
}
// recorte: [x0, y0, x1, y1] em píxeis da imagem (opcional)
function gravar(dataURL, nome, tmp, recorte) {
  const png = path.join(tmp, nome + '.png');
  fs.writeFileSync(png, Buffer.from(dataURL.split(',')[1], 'base64'));
  if (recorte) execFileSync('python3', ['-I', '-c', 'import sys\nfrom PIL import Image\nim = Image.open(sys.argv[1])\nim.crop(tuple(int(v) for v in sys.argv[2].split(","))).save(sys.argv[1])', png, recorte.join(',')]);
  const f = path.join(SAIDA, nome + '.webp');
  webp(png, f);
  return fs.statSync(f).size;
}

(async () => {
  fs.mkdirSync(SAIDA, {recursive: true});
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cartazes-'));
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const feitos = [];
  let estilo = '', erros = [];
  const esbocos = [];
  for (const tom of ['claro', 'escuro']) {
  const suf = tom === 'escuro' ? '-escuro' : '';
  for (const L of LARG) {
    const {p, erros: e} = await pagina(b, Math.round(128 + L * 12 / 7), tom);
    if (!await larguraFiguras(p, L)) throw new Error('figuras sem a largura ' + L);
    const q = await p.evaluate(V => {
      const e = document.querySelector('.vista[data-ecra]'), ke = e ? +e.dataset.estado : Infinity;
      return {ke,
        telas: [...document.querySelectorAll(V)].map(f => [+f.dataset.estado].concat(window.__lerQuadro(f.querySelector('canvas, img[data-gl]')))),
        planta: (document.querySelector('.vista .planta') || {style: {}}).style.cssText};
    }, VISTAS);
    for (const [k, w, h, d] of q.telas) { const n = 'passo-' + (k > q.ke ? k - 1 : k) + suf + '-' + L; feitos.push([n, w + 'x' + h, gravar(d, n, tmp)]); }
    console.log('planta ' + tom + ' ' + L + ': ' + q.planta);
    if (!suf && !estilo) estilo = q.planta;
    erros = erros.concat(e);
    await p.close();
  }
  // Esboço de carga: o passo 0 sem o chão
  for (const L of LARG) {
    const {p, erros: e} = await pagina(b, Math.round(128 + L * 12 / 7), tom, {semChao: true});
    if (!await larguraFiguras(p, L, [0])) throw new Error('esboço sem a largura ' + L);
    const d = await p.evaluate(() => window.__lerQuadro(document.querySelector('.vista[data-estado="0"] :is(canvas, img[data-gl])')));
    const cx = await p.evaluate(([w, h]) => window.__caixaEsboco(w, h), [d[0], d[1]]);
    const fx = FOLGA * (cx[1] - cx[0]), fy = FOLGA * (cx[3] - cx[2]);
    const rc = [Math.max(0, Math.floor(cx[0] - fx)), Math.max(0, Math.floor(cx[2] - fy)), Math.min(d[0], Math.ceil(cx[1] + fx)), Math.min(d[1], Math.ceil(cx[3] + fy))];
    const n = 'esboco-0' + suf + '-' + L;
    feitos.push([n, (rc[2] - rc[0]) + 'x' + (rc[3] - rc[1]), gravar(d[2], n, tmp, rc)]);
    if (!suf) esbocos.push(`img/v2/esboco-0-${L}.webp ${rc[2] - rc[0]}w`);
    if (!suf && L === 1280) console.log('esboço 1280: ' + (rc[2] - rc[0]) + 'x' + (rc[3] - rc[1]));
    erros = erros.concat(e);
    await p.close();
  }
  // Fundo do fecho: o último passo, esbatido por trás do texto num ecrã largo
  {
    const {p, erros: e} = await pagina(b, 1600, tom);
    await p.waitForFunction(() => document.querySelector('.fecho .fundo :is(canvas, img[data-gl])'), null, {timeout: 180000});
    const d = await p.evaluate(() => window.__lerQuadro(document.querySelector('.fecho .fundo :is(canvas, img[data-gl])')));
    if (d) feitos.push(['fecho' + suf + '-1600', d[0] + 'x' + d[1], gravar(d[2], 'fecho' + suf + '-1600', tmp)]);
    erros = erros.concat(e);
    await p.close();
  }
  }
  await b.close();
  fs.rmSync(tmp, {recursive: true, force: true});
  let total = 0;
  for (const [n, t, s] of feitos) { total += s; console.log(n.padEnd(21), t.padEnd(10), (s / 1024).toFixed(1) + ' KB'); }
  console.log('total', (total / 1024).toFixed(1) + ' KB');
  console.log('estilo da planta (HTML fixo): ' + estilo);
  console.log('srcset do esboço (HTML e pré-carga; o escuro tem as mesmas larguras): ' + esbocos.sort().join(', '));
  if (erros.length) { console.log('ERROS:\n' + erros.join('\n')); process.exitCode = 1; }
})().catch(e => { console.error(e); process.exit(1); });
