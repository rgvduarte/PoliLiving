#!/usr/bin/env node
/* Os ecrãs do capítulo "plataforma" da apresentação, tirados da plataforma verdadeira (docs/plataforma.html), que não é alterada.

   NODE_PATH=<pasta do Playwright> node capturar-plataforma.js [--so estado,energia] [--forma baixo|alto] [--docs <docs>] [--saida <pasta>]

   Grava na pasta de saída (por omissão media/, ao lado deste ficheiro):
     baixo  <nome>-g.webp 2880x1620 e <nome>.webp 1920x1080          alto  <nome>-m.webp 1080x1350
     <nome> é "plataforma" para o estado e "plataforma-<ponto>" para os outros
   e em mestre/ os PNG sem perdas, mais o estado antes do alerta ("antes"), de que o filme precisa.
   ecras.json fica com as medidas de cada ecrã, os textos à vista e o resultado das verificações.

   A captura só mexe na composição, com CSS posto por cima da página já aberta (COMUM e o "css" de cada ecrã): margens, e secções
   que ficam de fora do quadro. Os textos, os números, as cores e o 3D são os da plataforma. Requer Playwright com Chromium e Python com Pillow
   ($PYTHON ou python3). */
'use strict';
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');

const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : process.argv[i + 1]; };
const REPO = process.env.POLI_REPO || require('path').join(__dirname, '../../..');
const DOCS = path.resolve(arg('docs', path.join(REPO, 'docs')));
const VEND = path.resolve(arg('bibliotecas', path.join(REPO, 'tools/preview/vendor')));
const SAIDA = path.resolve(arg('saida', path.join(__dirname, 'media')));
const MESTRE = path.resolve(arg('mestre', path.join(__dirname, 'mestre')));
const SO = arg('so', '') ? arg('so', '').split(',') : null, FORMA = arg('forma', '');
const PY = process.env.PYTHON || 'python3';

/* A janela: 1120 px é a largura mais pequena em que a plataforma mostra a barra lateral, por isso a letra sai o maior possível.
   16 px da plataforma são 27 px num ecrã de 1920. Ao alto, 384 px é a largura de um telemóvel comum: o que se lê na plataforma lê-se na apresentação, ao mesmo tamanho. */
const FORMAS = {
  baixo: {vista: {width: 1120, height: 630}, densidade: 2880 / 1120, telemovel: false},
  alto: {vista: {width: 384, height: 480}, densidade: 1080 / 384, telemovel: true}
};
const COMUM = {
  tudo: '::-webkit-scrollbar{display:none!important}html{scrollbar-width:none!important}*{caret-color:transparent!important;cursor:none!important}:focus,:focus-visible{outline:none!important}.skip{display:none!important}',
  /* O título à altura do logótipo da barra lateral; à direita a margem com que tudo cabe entre 0,232 e 0,912 da largura */
  baixo: 'main{padding-top:20px!important}.vhead{margin-bottom:46px!important}',
  /* A frase da simulação fica dita na nota do capítulo */
  alto: 'main{padding-top:18px!important}main>.sim{display:none!important}.vhead{margin-bottom:20px!important}'
};

/* O mesmo edifício antes do alerta: resolve-se o da 2.1 e tira-se a escolha, pelos comandos da própria página */
const ANTES = `(async () => { document.querySelector('#sel [data-done]').click(); await new Promise(r => setTimeout(r, 900)); document.activeElement.blur(); document.body.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true})); await new Promise(r => setTimeout(r, 900)); })()`;
const ESTADO = 'main{padding-right:100px!important}.est{grid-template-columns:302px minmax(0,1fr)!important;column-gap:44px!important}.est .three{width:calc(100% + 60px)!important;margin-inline:-30px!important}.est .v3c{margin:4px 0 16px!important}#sel h2{margin-bottom:10px!important}.figs{margin-top:16px!important;grid-template-columns:130px minmax(0,1fr) minmax(0,1fr)!important}';
const ECRAS = {
  estado: {
    nome: 'plataforma', perfil: 'administrador', rota: 'edificio', tela: '#three canvas',
    baixo: {css: ESTADO},
    alto: {css: '.lede{min-height:52px}.vhead{margin-bottom:8px!important}.est .three{height:204px!important}.est .v3{margin:0!important}.est .v3c{margin:0 0 60px!important}'}
  },
  antes: {
    nome: 'antes', so: 'mestre', perfil: 'administrador', rota: 'edificio', tela: '#three canvas', fazer: ANTES, como: 'estado', maisCss: '.figs .rd{display:none!important}'
  },
  alertas: {
    nome: 'plataforma-alertas', perfil: 'administrador', rota: 'alertas',
    /* O botão do resumo fica na linha do filtro, para os três alertas caberem inteiros */
    baixo: {css: 'main{padding-right:107px!important}.vhead{position:relative;margin-bottom:26px!important}.vact{position:absolute!important;right:0;top:calc(100% + 30px);margin:0!important}.tbl .sub,.tbl td{text-wrap:balance}'},
    /* O texto de cada campo fica na coluna dele: na plataforma, a esta largura, a segunda linha cai na coluna dos nomes */
    alto: {css: '.vact,main .seg{display:none!important}.vhead{margin-bottom:4px!important}.tbl td{grid-template-columns:108px minmax(0,1fr)!important;gap:8px!important}.tbl td .sub{grid-column:2;margin-top:-6px!important}'}
  },
  energia: {
    nome: 'plataforma-energia', perfil: 'administrador', rota: 'energia',
    /* A curva do dia e, por baixo, a parte de cada casa (que na plataforma está em "Mais"). Fica fora do quadro a tabela dos consumos por fração */
    abrir: true,
    baixo: {css: 'main{padding-right:107px!important}.vhead{margin-bottom:20px!important}.rhead .steps,section:has(#h-tb),section:has(#h-cc),.how>summary,#en-pick,.how-b>.txt,.how-b>.cap{display:none!important}.how{margin:0!important;padding:0!important;border:0!important}.how-b{padding:0!important}section:has(#h-ch){margin-top:20px!important;display:grid;grid-template-columns:auto 1fr;align-items:center;gap:8px 24px}section:has(#h-ch)>*{margin:0!important}section:has(#h-ch) .legend{justify-self:end}#chain{grid-column:1/-1}'},
    alto: {css: '.rhead .steps{display:none!important}.vhead{margin-bottom:12px!important}.ruler{margin-bottom:80px!important}'}
  },
  casa: {
    nome: 'plataforma-casa', perfil: 'inquilino', rota: 'casa', tela: '#plan canvas',
    baixo: {css: 'main{padding-right:100px!important}'},
    alto: {css: '.vhead{margin-bottom:4px!important}#plan{width:296px!important;margin:-6px auto 0!important}.cap{margin-top:-4px!important}'}
  },
  privacidade: {
    nome: 'plataforma-privacidade', perfil: 'administrador', rota: 'edificio', tela: '#three canvas',
    /* O motivo é o que está no registo de acessos da simulação */
    fazer: `(async () => { document.querySelector('#sel [data-cq]').click(); await new Promise(r => setTimeout(r, 900)); const m = document.querySelector('#cq-m'); m.value = 'Verificar a ventilação do quarto'; m.dispatchEvent(new Event('input', {bubbles: true})); })()`,
    /* O pedido toma o lugar do modelo 3D: a lista fica onde estava e só muda a coluna da direita */
    baixo: {css: ESTADO + '.est .v3,.est .v3c,#sel .dx{display:none!important}#sel{padding-top:2px}'},
    alto: {css: '.vhead,.est-l,.est .v3,.est .v3c,#sel .dx{display:none!important}#sel{margin-top:0!important}#sel h2{margin-bottom:6px!important}.figs{margin-top:14px!important;gap:10px!important;grid-template-columns:131px minmax(0,1fr) minmax(0,1fr)!important}.sel-act{margin-top:18px!important}'}
  },
  registo: {
    nome: 'plataforma-privacidade-registo', perfil: 'inquilino', rota: 'casa', tela: '#plan canvas', abrir: true,
    baixo: {css: 'main{padding-right:107px!important}section:has(#h-hj){visibility:hidden}', ate: '#h-cs', folga: 27},
    alto: {css: '', ate: '#h-cs', folga: 72}
  }
};

const TIPOS = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json'};
async function pagina(b, e, f, forma) {
  const c = await b.newContext({viewport: f.vista, deviceScaleFactor: f.densidade, isMobile: f.telemovel, hasTouch: f.telemovel, reducedMotion: 'reduce', colorScheme: 'light', locale: 'pt-PT', timezoneId: 'Europe/Lisbon'});
  const p = await c.newPage(), erros = [];
  p.on('pageerror', x => erros.push(x.message));
  await p.route('**/*', r => {
    const u = new URL(r.request().url());
    if (u.host === 'site.local') {
      const q = path.join(DOCS, decodeURIComponent(u.pathname));
      return fs.existsSync(q) && fs.statSync(q).isFile() ? r.fulfill({body: fs.readFileSync(q), contentType: TIPOS[path.extname(q)] || 'application/octet-stream'}) : r.fulfill({status: 404, body: ''});
    }
    for (const n of ['three.min.js', 'OrbitControls.js']) if (u.pathname.endsWith(n)) return r.fulfill({path: path.join(VEND, n), contentType: 'text/javascript'});
    return r.abort();
  });
  await p.goto(`http://site.local/plataforma.html?perfil=${e.perfil}&qualidade=alta#${e.rota}`);
  const g = (e.como ? ECRAS[e.como] : e)[forma];
  await p.addStyleTag({content: COMUM.tudo + COMUM[forma] + g.css + (e.maisCss || '')});
  await p.evaluate(() => document.fonts.ready);
  if (e.tela) await p.waitForSelector(e.tela, {state: 'attached', timeout: 60000});
  if (e.abrir) await p.evaluate(() => document.querySelectorAll('main details').forEach(d => { d.open = true; }));
  if (e.fazer) await p.evaluate(e.fazer);
  await p.evaluate(() => window.dispatchEvent(new Event('resize')));
  await p.waitForTimeout(700);
  if (g.ate) await p.evaluate(([s, d]) => window.scrollTo(0, document.querySelector(s).getBoundingClientRect().top + scrollY - d), [g.ate, g.folga || 0]);
  await p.evaluate(() => { if (document.activeElement) document.activeElement.blur(); });
  /* Parado: duas capturas seguidas iguais */
  let a = null, img = null;
  for (let i = 0; i < 12; i++) { await p.waitForTimeout(500); img = await p.screenshot({animations: 'disabled'}); if (a && a.equals(img)) break; a = img; }
  return {c, p, img, erros, parado: a.equals(img)};
}

/* O que se vê: textos dentro do quadro, os que a beira corta, e o que não pode aparecer */
const ver = () => {
  const W = innerWidth, H = innerHeight, tapa = [...document.querySelectorAll('.top,.bnav')].filter(x => getComputedStyle(x).display !== 'none').map(x => x.getBoundingClientRect());
  const alto = Math.max(0, ...tapa.filter(r => r.top <= 1).map(r => r.bottom)), baixo = Math.min(H, ...tapa.filter(r => r.bottom >= H - 1).map(r => r.top));
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), textos = [], cortados = [];
  for (let n; (n = w.nextNode());) {
    const t = n.nodeValue.trim(); if (!t || /^(SCRIPT|STYLE|NOSCRIPT)$/.test(n.parentElement.tagName)) continue;
    const s = getComputedStyle(n.parentElement); if (s.visibility === 'hidden' || s.display === 'none') continue;
    const g = document.createRange(); g.selectNodeContents(n);
    const fixo = n.parentElement.closest('.top,.bnav,.side');
    for (const r of g.getClientRects()) {
      if (r.width < 2 || r.height < 2 || r.right <= 0 || r.left >= W || r.bottom <= 0 || r.top >= H) continue;
      if (n.parentElement.closest('.vh,.sr')) continue;
      const A = fixo ? 0 : alto, B = fixo ? H : baixo;
      if (r.bottom <= A || r.top >= B) continue;
      textos.push({t, x: Math.round(r.left), y: Math.round(r.top), d: Math.round(r.right), b: Math.round(r.bottom), px: parseFloat(s.fontSize)});
      if (r.left < -.5 || r.right > W + .5 || r.top < A - .5 || r.bottom > B + .5) cortados.push(t);
    }
  }
  return {textos, cortados};
};
const PROIBIDO = [[/€|\beuros?\b/i, 'valor em euros'], [/\b(Sr|Sra|Dona|Senhor|Senhora)\b\.?/, 'tratamento por nome'], [/vigobloco/i, 'nome de empresa'], [/[–—]|--/, 'travessão']];

(async () => {
  fs.mkdirSync(SAIDA, {recursive: true}); fs.mkdirSync(MESTRE, {recursive: true});
  const fj = path.join(__dirname, 'ecras.json'), rel = fs.existsSync(fj) ? JSON.parse(fs.readFileSync(fj, 'utf8')) : {};
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--font-render-hinting=none']});
  let mal = 0;
  for (const [id, e] of Object.entries(ECRAS)) {
    if (SO && !SO.includes(id)) continue;
    for (const [forma, f] of Object.entries(FORMAS)) {
      if (FORMA && FORMA !== forma) continue;
      const {c, p, img, erros, parado} = await pagina(b, e, f, forma), v = await p.evaluate(ver);
      const png = path.join(MESTRE, `${e.nome}-${forma === 'baixo' ? 'g' : 'm'}.png`); fs.writeFileSync(png, img); await c.close();
      const tudo = v.textos.map(t => t.t).join('\n'), nao = PROIBIDO.filter(([r]) => r.test(tudo)).map(x => x[1]);
      const saidas = e.so === 'mestre' ? [] : forma === 'baixo' ? [[`${e.nome}-g.webp`, 2880, 1620], [`${e.nome}.webp`, 1920, 1080]] : [[`${e.nome}-m.webp`, 1080, 1350]];
      if (saidas.length) execFileSync(PY, ['-I', path.join(__dirname, 'gravar-webp.py'), png, ...saidas.flatMap(([n, w, h]) => [path.join(SAIDA, n), `${w}x${h}`])], {stdio: 'inherit'});
      (rel[id] = rel[id] || {})[forma] = {ficheiros: saidas.map(s => s[0]), vista: f.vista, parado, erros, cortados: v.cortados, proibidos: nao, letraMinima: Math.min(...v.textos.map(t => t.px)), textos: v.textos};
      const ok = parado && !erros.length && !v.cortados.length && !nao.length; if (!ok) mal++;
      console.log(`${id} ${forma}: ${ok ? 'bem' : 'VER'}${v.cortados.length ? ' | cortados: ' + v.cortados.join(' / ') : ''}${nao.length ? ' | não pode: ' + nao.join(', ') : ''}${erros.length ? ' | erros: ' + erros.join('; ') : ''}${parado ? '' : ' | não parou'}`);
    }
  }
  await b.close(); fs.writeFileSync(fj, JSON.stringify(rel, null, 1)); process.exitCode = mal ? 2 : 0;
})();
