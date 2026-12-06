// Captura das páginas à densidade real do aparelho (o render.js captura a 1x e serve para provar que não há erros).
// Uso: node captura.js <pastaDocs> <pagina[#rota]> <prefixoSaida> <aparelho> <perfil> <passos> [opções]
//   aparelho: telemovel (iPhone 13: janela 390x664 CSS num ecrã 390x844, a 3x, toque), deitado (844x390 a 3x, toque),
//   portatil (1440x900 a 2x) ou LxA@D (por exemplo 1366x768@1)
//   perfil: none, admin ou tenant (na plataforma, o botão de perfil a escolher antes dos passos)
//   passos, separados por vírgulas: yNNNN (desloca e captura o ecrã), ver:<seletor> (desloca até ao elemento e captura),
//   #rota (muda de vista e captura), tap:<seletor> e click:<seletor>
//   (tocam ou clicam, imprimem a posição de scroll antes e depois e capturam), passar:<seletor> (rato por cima e captura),
//   tecla:<nome> (carrega numa tecla, por exemplo tecla:Escape, e captura), espera:NNNN (milissegundos, sem captura),
//   fotogramas:NNNN e rolar:NNNN (tempos de fotograma, sem captura; ver fotogramas() abaixo)
//   opções, separadas por vírgulas: escuro (tema escuro), reduzido (prefers-reduced-motion), semwebgl (WebGL desligado)
// Cada captura grava <prefixoSaida>-<passo>.png e imprime uma linha JSON com o tamanho de cada tela (píxeis do aparelho e CSS), se tem
// anti-serrilhado (MSAA), a posição de scroll, o passo ativo da landing (passoAtivo, -1 fora do guião), o data-state e os erros
// da página. ESPERA (variável de ambiente, 3500 ms por omissão) é o tempo antes de cada captura: o Chromium dos testes desenha
// WebGL por software (SwiftShader), devagar, e os tempos medidos assim não representam um aparelho real. As bibliotecas externas
// são servidas de vendor/, como no render.js. Playwright resolve-se pelo NODE_PATH (por exemplo NODE_PATH="$(npm root -g)").
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const [RAIZ, PAGINA, SAIDA, APARELHO, PERFIL, PASSOS, OPC] = process.argv.slice(2);
if (!RAIZ || !PAGINA || !SAIDA) { console.log('uso: node captura.js <pastaDocs> <pagina[#rota]> <prefixoSaida> <aparelho> <perfil> <passos> [opções]'); process.exit(1); }
const ESPERA = +(process.env.ESPERA || 3500);
const opc = new Set((OPC || '').split(',').filter(Boolean));
const VEND = path.join(__dirname, 'vendor');
const TIPOS = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.txt': 'text/plain'};
function contexto(a) {
  if (a === 'telemovel' || !a) return {...devices['iPhone 13']};
  if (a === 'deitado') return {...devices['iPhone 13 landscape'], viewport: {width: 844, height: 390}};
  if (a === 'portatil') return {viewport: {width: 1440, height: 900}, deviceScaleFactor: 2};
  const m = /^(\d+)x(\d+)@([\d.]+)$/.exec(a);
  if (!m) throw new Error('aparelho desconhecido: ' + a);
  return {viewport: {width: +m[1], height: +m[2]}, deviceScaleFactor: +m[3]};
}
(async () => {
  const args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'];
  if (opc.has('semwebgl')) args.push('--disable-3d-apis');
  const b = await chromium.launch({args});
  const c = await b.newContext({...contexto(APARELHO), colorScheme: opc.has('escuro') ? 'dark' : 'light', reducedMotion: opc.has('reduzido') ? 'reduce' : 'no-preference'});
  const p = await c.newPage(), erros = [];
  /* Conta as chamadas de desenho WebGL, para os tempos de fotograma contarem só os quadros em que a página desenhou */
  await p.addInitScript(() => {
    window.__desenhos = 0;
    for (const K of [window.WebGL2RenderingContext, window.WebGLRenderingContext]) {
      if (!K) continue;
      for (const m of ['drawElements', 'drawArrays']) { const o = K.prototype[m]; K.prototype[m] = function () { window.__desenhos++; return o.apply(this, arguments); }; }
    }
  });
  p.on('pageerror', e => erros.push(e.message));
  p.on('console', m => { if (m.type() === 'error') erros.push('consola: ' + m.text()); });
  await p.route('**/*', r => {
    const u = new URL(r.request().url());
    if (u.host === 'site.local') {
      const f = path.join(RAIZ, decodeURIComponent(u.pathname));
      if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({status: 404, body: 'em falta ' + u.pathname});
      return r.fulfill({body: fs.readFileSync(f), contentType: TIPOS[path.extname(f)] || 'application/octet-stream'});
    }
    for (const n of ['three.min.js', 'gsap.min.js', 'ScrollTrigger.min.js', 'OrbitControls.js']) if (u.pathname.endsWith(n)) return r.fulfill({path: path.join(VEND, n), contentType: 'text/javascript'});
    return r.abort();
  });
  await p.goto('http://site.local/' + PAGINA);
  await p.waitForTimeout(1500);
  if (PERFIL && PERFIL !== 'none') { const bt = await p.$('[data-role=' + PERFIL + ']'); if (bt) { await bt.click(); await p.mouse.move(1, 1); await p.waitForTimeout(800); } }
  const info = () => p.evaluate(() => ({
    dpr: devicePixelRatio, scrollY: Math.round(scrollY), rota: location.hash,
    passoAtivo: [...document.querySelectorAll('.palco .passo')].findIndex(s => s.classList.contains('ativo')),
    estado: (document.querySelector('[data-state]') || {}).dataset ? document.querySelector('[data-state]').dataset.state : null,
    telas: [...document.querySelectorAll('canvas')].filter(t => t.width > 1 && t.clientWidth > 0).map(t => {
      let g = null; try { g = t.getContext('webgl2') || t.getContext('webgl'); } catch (e) { /* tela 2D */ }
      return {px: [t.width, t.height], css: [t.clientWidth, t.clientHeight], msaa: g && g.getContextAttributes ? g.getContextAttributes().antialias : null};
    })
  }));
  /* Tempos de fotograma: intervalos de requestAnimationFrame e intervalos entre quadros com desenho WebGL (mediana e percentil 90, ms),
     e a tarefa longa maior. fotogramas:NNNN mede parado durante NNNN ms (a rotação da plataforma); rolar:NNNN desloca a página até
     NNNN em 30 passos de 33 ms e mede durante o movimento e 1,5 s depois. Em SwiftShader estes números não representam um aparelho real. */
  async function fotogramas(s) {
    await p.evaluate(() => {
      const w = window; w.__rf = []; w.__qd = []; w.__lt = []; w.__on = true;
      let t0 = performance.now(), tq = t0, d0 = w.__desenhos;
      const f = t => { w.__rf.push(t - t0); t0 = t; if (w.__desenhos > d0) { w.__qd.push(t - tq); tq = t; d0 = w.__desenhos; } if (w.__on) requestAnimationFrame(f); };
      requestAnimationFrame(f);
      try { new PerformanceObserver(l => l.getEntries().forEach(e => w.__lt.push(e.duration))).observe({type: 'longtask'}); } catch (e) { /* sem longtask */ }
    });
    const n = +s.slice(s.indexOf(':') + 1);
    if (s.startsWith('rolar')) {
      const y0 = await p.evaluate(() => scrollY);
      for (let i = 1; i <= 30; i++) { await p.evaluate(y => window.scrollTo(0, y), Math.round(y0 + (n - y0) * i / 30)); await p.waitForTimeout(33); }
      await p.waitForTimeout(1500);
    } else await p.waitForTimeout(n);
    return p.evaluate(() => {
      const w = window; w.__on = false;
      const est = a => { const d = a.slice(1).sort((x, y) => x - y), q = k => d.length ? +d[Math.min(d.length - 1, Math.floor(d.length * k))].toFixed(1) : null; return {n: d.length, mediana: q(0.5), p90: q(0.9), max: d.length ? +d[d.length - 1].toFixed(1) : null}; };
      return {raf: est(w.__rf), desenho: est(w.__qd), tarefaLongaMax: w.__lt.length ? Math.round(Math.max(...w.__lt)) : 0};
    });
  }
  const nome = s => s.replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '').slice(0, 40);
  for (const s of (PASSOS || 'y0').split(',').filter(Boolean)) {
    let antes = null, depois = null;
    if (/^y\d+$/.test(s)) await p.evaluate(y => window.scrollTo(0, y), +s.slice(1));
    else if (s[0] === '#') await p.evaluate(h => { location.hash = h; }, s);
    else if (/^ver:/.test(s)) { const el = await p.$(s.slice(4)); if (!el) { console.log(JSON.stringify({passo: s, erro: 'seletor em falta'})); continue; } await el.evaluate(e => e.scrollIntoView({block: 'start'})); }
    else if (/^espera:\d+$/.test(s)) { await p.waitForTimeout(+s.slice(7)); continue; }
    else if (/^passar:/.test(s)) { const el = await p.$(s.slice(7)); if (!el) { console.log(JSON.stringify({passo: s, erro: 'seletor em falta'})); continue; } await el.hover(); }
    else if (/^tecla:/.test(s)) await p.keyboard.press(s.slice(6));
    else if (/^(fotogramas|rolar):\d+$/.test(s)) { console.log(JSON.stringify({passo: s, ...(await fotogramas(s)), erros: erros.splice(0)})); continue; }
    else if (/^(tap|click):/.test(s)) {
      const sel = s.slice(s.indexOf(':') + 1), el = await p.$(sel);
      if (!el) { console.log(JSON.stringify({passo: s, erro: 'seletor em falta'})); continue; }
      /* O toque e o clique trazem o elemento à vista primeiro: a posição de antes conta-se depois disso */
      await el.scrollIntoViewIfNeeded();
      await p.waitForTimeout(300);
      antes = await p.evaluate(() => Math.round(scrollY));
      if (s[0] === 't') await el.tap().catch(() => el.click()); else await el.click();
    } else { console.log(JSON.stringify({passo: s, erro: 'passo desconhecido'})); continue; }
    await p.waitForTimeout(ESPERA);
    const f = SAIDA + '-' + nome(s) + '.png';
    await p.screenshot({path: f});
    const i = await info();
    if (antes !== null) { depois = i.scrollY; i.scroll = [antes, depois]; }
    console.log(JSON.stringify({passo: s, ficheiro: f, ...i, erros: erros.splice(0)}));
  }
  await b.close();
})();
