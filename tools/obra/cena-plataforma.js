/* Capítulo "Plataforma": o edifício ao anoitecer (a imagem da capa) com as leituras dos sensores escritas sobre ele, cada uma ligada
   por um fio ao seu sítio. Sem ecrã da plataforma (pedido do cliente de 26 dez 2026: uma cena, não uma captura).
   Imagem e filme curto, nos dois formatos: as etiquetas acendem uma a uma e o filme para na imagem.

     node cena-plataforma.js            escreve media/plataforma(.webp, -g.webp, .mp4) e media/plataforma-m(.webp, .mp4)
     node cena-plataforma.js --ver      só as duas imagens, em PNG, na pasta de trabalho

   Dados fictícios, os mesmos da plataforma simulada (docs/plataforma.html): alerta de humidade na 2.1, tarefa do filtro na 3.2.
   Sem números de potência nem de poupança do fotovoltaico (regra do cliente). Precisa de node com playwright e de ffmpeg. */
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const AQUI = __dirname, DOCS = path.resolve(AQUI, '../../docs'), MEDIA = path.join(DOCS, 'obra-pombal-7f3k/media');
const TRABALHO = process.env.POLI_OBRA ? path.join(process.env.POLI_OBRA, '.trabalho') : path.join(AQUI, '.trabalho');
const VER = process.argv.includes('--ver');
const IPS = 24, DUR = 5.0, N = Math.round(IPS * DUR);
const LARANJA = '#cd500e';

/* Cada cena: a imagem de base, as suas medidas, o cabeçalho e as etiquetas. Coordenadas na imagem de base.
   Etiqueta: nome em maiúsculas pequenas, valor, pormenor; o ponto no edifício (px, py); o lado do texto (d: acaba em x; e: começa em x). */
const CENAS = {
  plataforma: {
    base: 'capa-g.webp', w: 2880, h: 1620, T: { nome: 25, valor: 44, pormenor: 29, sup: 25, linha: 52 },
    cabecalho: { x: 300, y: 300, linhas: ['1 alerta · 1 tarefa · 14 casas sem avisos'] },
    etiquetas: [
      { nome: 'Cobertura · fotovoltaico', valor: 'A produzir', pormenor: 'Partilha por casa, hora a hora', tipo: 'ok', x: 1160, y: 560, px: 1904, py: 528 },
      { nome: 'Fração 3.2 · tarefa', valor: 'Filtro da ventilação a 12 %', pormenor: 'Trocar nos próximos 12 dias', tipo: 'tarefa', x: 1160, y: 745, px: 2113, py: 676 },
      { nome: 'Fração 2.1 · alerta', valor: 'Humidade alta no quarto', pormenor: '6 noites seguidas · verificar a ventilação', tipo: 'alerta', x: 1160, y: 930, px: 1540, py: 896 },
      { nome: 'Fração 1.3 · sem avisos', valor: '21,4 °C · 47 %', pormenor: 'Leituras normais', tipo: 'ok', x: 1160, y: 1115, px: 1950, py: 1046 },
      { nome: 'Átrio · servidor do edifício', valor: 'Assistente local, sem internet', pormenor: 'Sensores por cabo de rede, todos ativos', tipo: 'ok', x: 1160, y: 1300, px: 1888, py: 1300 }],
  },
  'plataforma-m': {
    base: 'capa-m-g.webp', w: 1620, h: 2880, T: { nome: 34, valor: 64, pormenor: 44, sup: 34, linha: 76 },
    cabecalho: { x: 140, y: 300, linhas: ['1 alerta · 1 tarefa', '14 casas sem avisos'] },
    etiquetas: [
      /* Ao alto os fios nunca atravessam outra etiqueta: o alerta sai pela direita do valor (saida: 'd', medido na página) para a esquerda da
         fachada; o fotovoltaico, por baixo, sai pela esquerda para a ponta esquerda da cobertura */
      { nome: 'Fração 2.1 · alerta', valor: 'Humidade alta no quarto', pormenor: '6 noites seguidas', tipo: 'alerta', x: 140, y: 650, lado: 'e', saida: 'd', px: 240, py: 1668 },
      { nome: 'Cobertura · fotovoltaico', valor: 'A produzir', pormenor: 'Partilha por casa', tipo: 'ok', x: 140, y: 890, lado: 'e', px: 320, py: 1340 },
      { nome: 'Fração 3.2 · tarefa', valor: 'Filtro da ventilação a 12 %', pormenor: 'Trocar nos próximos 12 dias', tipo: 'tarefa', x: 1480, y: 1115, lado: 'd', px: 1160, py: 1400 }],
  },
};

const b64 = f => fs.readFileSync(f).toString('base64');
const letra = [400, 600].map(w => `@font-face{font-family:Aileron;font-weight:${w};src:url(data:font/woff2;base64,${b64(path.join(DOCS, 'fonts', `Aileron-${w}.woff2`))})}`).join('');
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

/* Uma etiqueta: três linhas de texto, um fio até ao ponto e o ponto. O texto acaba (ou começa) em x, no lado de onde sai o fio. */
function etiqueta(e, i, T) {
  const d = e.lado || 'd', anc = d === 'd' ? 'end' : 'start', s = T.valor / 44;   // tudo à escala do valor
  const fim = d === 'd' ? e.x + 34 * s : e.x - 34 * s;        // onde o fio começa, com folga para o texto
  const ponto = e.tipo === 'alerta' ? `<circle cx="${e.px}" cy="${e.py}" r="${13 * s}" fill="${LARANJA}" stroke="#fff" stroke-width="${3 * s}"/>`
    : e.tipo === 'tarefa' ? `<circle cx="${e.px}" cy="${e.py}" r="${11 * s}" fill="none" stroke="#fff" stroke-width="${3.5 * s}"/>`
    : `<circle cx="${e.px}" cy="${e.py}" r="${8 * s}" fill="#fff"/>`;
  const L = Math.hypot(e.px - fim, e.py - (e.y + 12 * s));
  return `<g class="et" data-i="${i}"${e.saida === 'd' ? ` data-saida="d" data-folga="${34 * s}"` : ''}>
  <text x="${e.x}" y="${e.y - 50 * s}" text-anchor="${anc}" font-size="${T.nome}" font-weight="600" letter-spacing="${T.nome * 0.144}" fill="rgba(255,255,255,.72)">${esc(e.nome.toUpperCase())}</text>
  <text class="valor" x="${e.x}" y="${e.y}" text-anchor="${anc}" font-size="${T.valor}" font-weight="600" fill="#fff">${esc(e.valor)}</text>
  <text x="${e.x}" y="${e.y + T.valor}" text-anchor="${anc}" font-size="${T.pormenor}" font-weight="400" fill="rgba(255,255,255,.86)">${esc(e.pormenor)}</text>
  <line class="fio" x1="${e.px}" y1="${e.py}" x2="${fim}" y2="${e.y + 12 * s}" stroke="#fff" stroke-width="${2 * s}" stroke-dasharray="${L}" stroke-dashoffset="${L}" opacity=".9"/>
  <g class="ponto">${ponto}</g></g>`;
}

function pagina(nome) {
  const c = CENAS[nome], T = c.T, cab = c.cabecalho;
  const linhas = cab.linhas.map((l, i) => `<text x="${cab.x}" y="${cab.y + T.linha * (1.23 + 1.15 * i)}" font-size="${T.linha}" font-weight="600" fill="#fff">${esc(l)}</text>`).join('');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${c.w} ${c.h}" width="${c.w}" height="${c.h}">
  <g class="cab">
   <text x="${cab.x}" y="${cab.y}" font-size="${T.sup}" font-weight="600" letter-spacing="${T.sup * 0.144}" fill="rgba(255,255,255,.72)">ESTADO DO EDIFÍCIO · 19:42</text>${linhas}
  </g>${c.etiquetas.map((e, i) => etiqueta(e, i, T)).join('')}</svg>`;
  return `<!doctype html><meta charset="utf-8"><style>${letra}
  html,body{margin:0;background:#000}
  .cena{position:relative;width:${c.w}px;height:${c.h}px;transform-origin:0 0;transform:scale(var(--z,1))}
  .cena img{position:absolute;inset:0;width:100%;height:100%;display:block}
  .cena svg{position:absolute;inset:0;font-family:Aileron,sans-serif}
  .cab,.et text,.et .ponto{opacity:0}
  .cena.pronta .cab,.cena.pronta .et text,.cena.pronta .et .ponto{opacity:1}
  .cena.pronta .fio{stroke-dashoffset:0}
  </style><div class="cena" id="cena"><img src="data:image/webp;base64,${b64(path.join(MEDIA, c.base))}">${svg}</div>
  <script>
  const suave = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x) };
  /* Um fio que sai pela direita de um texto alinhado à esquerda: o fim mede-se com a letra carregada */
  window.ajustar = () => document.querySelectorAll('.et[data-saida="d"]').forEach(g => {
    const t = g.querySelector('text.valor'), l = g.querySelector('.fio'), x2 = parseFloat(t.getAttribute('x')) + t.getComputedTextLength() + parseFloat(g.dataset.folga);
    const L = Math.hypot(parseFloat(l.getAttribute('x1')) - x2, parseFloat(l.getAttribute('y1')) - parseFloat(l.getAttribute('y2')));
    l.setAttribute('x2', x2); l.setAttribute('stroke-dasharray', L); l.setAttribute('stroke-dashoffset', L);
  });
  /* t em [0, 1]: o cabeçalho primeiro, depois cada etiqueta: o ponto, o fio a desenhar-se, o texto a subir */
  window.momento = t => {
    const cena = document.getElementById('cena'); cena.classList.remove('pronta');
    const cab = cena.querySelector('.cab'); const a = suave((t - 0.02) / 0.16); cab.style.opacity = a; cab.style.transform = 'translateY(' + (1 - a) * 10 + 'px)';
    cena.querySelectorAll('.et').forEach((g, i) => {
      const s0 = 0.14 + i * 0.145, p = suave((t - s0) / 0.07), f = suave((t - s0 - 0.04) / 0.14), x = suave((t - s0 - 0.12) / 0.14);
      g.querySelector('.ponto').style.opacity = p;
      const fio = g.querySelector('.fio'), L = parseFloat(fio.getAttribute('stroke-dasharray')); fio.style.strokeDashoffset = L * (1 - f);
      g.querySelectorAll('text').forEach(tx => { tx.style.opacity = x; tx.style.transform = 'translateY(' + (1 - x) * 8 + 'px)' });
    });
  };
  </script>`;
}

(async () => {
  const { chromium } = require('playwright');
  fs.mkdirSync(TRABALHO, { recursive: true });
  const b = await chromium.launch();
  for (const nome of Object.keys(CENAS).filter(n => !process.env.SO || n === process.env.SO)) {   // SO=plataforma-m: só essa cena
    const c = CENAS[nome], alto = c.h > c.w, W = alto ? 1080 : 1920, H = alto ? 1920 : 1080, html = pagina(nome);
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: alto ? 1 : 1.5 });
    await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.evaluate(() => window.ajustar());
    await p.evaluate(z => document.getElementById('cena').style.setProperty('--z', z), W / c.w);
    // a imagem final: tudo aceso
    await p.evaluate(() => { window.momento(1); document.getElementById('cena').classList.add('pronta') });
    const png = path.join(TRABALHO, nome + '-g.png');
    await p.screenshot({ path: png, type: 'png' });
    console.log(png);
    if (VER) { await p.close(); continue; }
    const pasta = path.join(TRABALHO, 'cena-' + nome); fs.rmSync(pasta, { recursive: true, force: true }); fs.mkdirSync(pasta);
    await p.setViewportSize({ width: W, height: H });
    const p1 = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    await p1.setContent(html); await p1.evaluate(() => document.fonts.ready); await p1.evaluate(() => window.ajustar());
    await p1.evaluate(z => document.getElementById('cena').style.setProperty('--z', z), W / c.w);
    for (let i = 0; i < N; i++) {
      const t = Math.min(1, i / (N - 1) / 0.86);                     // chega a 1 a 86% do filme e fica
      await p1.evaluate(t => window.momento(t), t);
      await p1.screenshot({ path: path.join(pasta, `q${String(i).padStart(4, '0')}.png`), type: 'png' });
    }
    await p1.close(); await p.close();
    const medida = `${W}:${H}`, cor = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv'];
    const mp4 = path.join(MEDIA, nome + '.mp4');
    execFileSync('ffmpeg', ['-v', 'error', '-nostdin', '-y', '-framerate', String(IPS), '-i', path.join(pasta, 'q%04d.png'),
      '-vf', `scale=${medida}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p`, '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-bf', '2', ...cor,
      '-movflags', '+faststart', '-an', '-g', String(IPS), mp4]);
    console.log(mp4);
  }
  await b.close();
  // as imagens em webp, pelo Pillow: a grande e a normal (ao alto, só a normal)
  execFileSync('python3', ['-I', '-c', `
from PIL import Image
import sys
T, M = sys.argv[1], sys.argv[2]
g = Image.open(T + '/plataforma-g.png').convert('RGB'); assert g.size == (2880, 1620), g.size
g.save(M + '/plataforma-g.webp', quality=86, method=6); g.resize((1920, 1080), Image.LANCZOS).save(M + '/plataforma.webp', quality=86, method=6)
m = Image.open(T + '/plataforma-m-g.png').convert('RGB'); assert m.size == (1080, 1920), m.size
m.save(M + '/plataforma-m.webp', quality=86, method=6)
`, TRABALHO, MEDIA]);
  console.log('media: plataforma.webp plataforma-g.webp plataforma-m.webp');
})().catch(e => { console.error(e); process.exit(1); });
