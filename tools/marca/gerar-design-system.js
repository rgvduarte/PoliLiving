#!/usr/bin/env node
/* Gera o documento do design system PoliLiving em PDF (A4 ao alto, uma secção por página ou mais, sem cortar blocos).
   Lê handoff/design-system/README.md e tokens.json e os logótipos; escreve handoff/design-system/PoliLiving-design-system.pdf.
   Correr: NODE_PATH=/home/user/PoliLiving/node_modules:/opt/node-tools/node_modules node tools/marca/gerar-design-system.js [--ver pasta] */
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const RAIZ = path.join(__dirname, '..', '..');
const DS = path.join(RAIZ, 'handoff', 'design-system');
const LOGOS = path.join(DS, 'assets', 'Logos', 'poliliving');
const FONTES = path.join(RAIZ, 'docs', 'fonts');
const SAIDA = path.join(DS, 'PoliLiving-design-system.pdf');
const DATA = '30 de dezembro de 2026';
const ver = process.argv.indexOf('--ver') > -1 ? process.argv[process.argv.indexOf('--ver') + 1] : null;

const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const inline = s => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
const svg = n => fs.readFileSync(path.join(LOGOS, n), 'utf8').replace(/<\?xml[^>]*>/, '');
const b64 = p => 'data:image/' + (p.endsWith('.webp') ? 'webp' : 'png') + ';base64,' + fs.readFileSync(p).toString('base64');

// --- markdown do README em blocos por secção
const md = fs.readFileSync(path.join(DS, 'README.md'), 'utf8').split('\n');
const seccoes = []; let atual = { titulo: 'PoliLiving', blocos: [] }; seccoes.push(atual);
let lista = null;
const fecha = () => { if (lista) { atual.blocos.push(lista); lista = null; } };
for (const ln of md) {
  if (/^# /.test(ln)) continue;
  const h = /^## (.*)/.exec(ln);
  if (h) { fecha(); atual = { titulo: h[1], blocos: [] }; seccoes.push(atual); continue; }
  const li = /^(\s*)- (.*)/.exec(ln);
  if (li) {
    const nivel = li[1].length >= 2 ? 1 : 0;
    if (!lista) lista = { tipo: 'ul', itens: [] };
    if (nivel === 0) lista.itens.push({ t: li[2], sub: [] }); else lista.itens[lista.itens.length - 1].sub.push(li[2]);
    continue;
  }
  if (!ln.trim()) { fecha(); continue; }
  fecha(); atual.blocos.push({ tipo: 'p', t: ln.trim() });
}
fecha();
const blocoHtml = b => b.tipo === 'p' ? `<p>${inline(b.t)}</p>` :
  b.itens.map(i => `<ul><li>${inline(i.t)}${i.sub.length ? '<ul>' + i.sub.map(s => `<li>${inline(s)}</li>`).join('') + '</ul>' : ''}</li></ul>`).join('');

// --- tokens
const tok = JSON.parse(fs.readFileSync(path.join(DS, 'tokens.json'), 'utf8'));
const cores = tok.color.tokens.map(c => `<div class="sw"><div class="amostra" style="background:${c.value.light}"></div><div class="amostra escura" style="background:${c.value.dark}"></div><p class="n">${esc(c.name)}</p><p class="v"><code>${esc(c.value.light)}</code> · <code>${esc(c.value.dark)}</code></p><p class="u">${esc(c.usage)}</p></div>`).join('');
const estilos = tok.type.groups.flatMap(g => g.styles.map(s => ({ g: g.name, fam: g.family, ...s })));
const tipo = estilos.map(s => {
  const px = parseFloat(s.fontSize); const tam = s.fontSize.endsWith('pt') ? px * 1.333 : px;
  const mostra = Math.min(tam, 64) * 0.55; // em pontos de página: escala para caber
  return `<div class="ts"><div class="espec" style="font-family:${s.fam === 'mono' ? "'IBM Plex Mono',monospace" : 'Aileron'};font-size:${mostra}pt;font-weight:${s.fontWeight};line-height:1.05;letter-spacing:${s.letterSpacing || 'normal'}">${esc(s.sample || 'PoliLiving')}</div><p class="n">${esc(s.name)} <span class="muted">${esc(s.g)} · ${esc(s.fontSize)} · ${s.fontWeight} · ${s.lineHeight}</span></p><p class="u">${esc(s.usage || '')}</p></div>`;
}).join('');
const espaco = tok.spacing.tokens.map(t => `<tr><td><code>${t.name}</code></td><td class="num">${t.value}</td><td><span class="barra" style="width:${parseInt(t.value) / 2}pt"></span></td><td>${esc(t.usage)}</td></tr>`).join('');
const outros = ['radius', 'border', 'layout'].map(k => (tok[k]?.tokens || []).map(t => `<tr><td><code>${t.name}</code></td><td class="num">${t.value}</td><td></td><td>${esc(t.usage)}</td></tr>`).join('')).join('');

// --- exemplo de marca de água (um fotograma já marcado do site)
const exemplo = path.join(RAIZ, 'docs', 'media', 'sala.webp');

const GRUPOS = [
  ['O que é a PoliLiving.', ['PoliLiving', 'A ideia: a folha de desenho', 'Nome e assinatura']],
  ['Voz e conteúdo.', ['Voz e conteúdo']],
  ['Tipografia, desenho técnico e layout.', ['Tipografia', 'Desenho técnico', 'Layout']],
  ['Formatos e proteção do material.', ['Formatos', 'Marca de água e proteção do material']],
];
const folhaTexto = (titulo, html, cls = '') => `<section class="folha ${cls}" data-titulo="${esc(titulo)}"><header><p class="marca"><b>Poli</b><span>Living</span></p><p class="ref">Design system · ${DATA}</p></header><h2>${esc(titulo)}</h2><div class="corpo fluxo">${html}</div><footer><span>PoliLiving, uma marca Poliune</span><span class="pag"></span></footer></section>`;

const html = `<!DOCTYPE html><html lang="pt"><head><meta charset="utf-8"><title>PoliLiving design system</title><style>
@font-face{font-family:Aileron;font-weight:300;src:url("file://${FONTES}/Aileron-300.woff2") format("woff2")}
@font-face{font-family:Aileron;font-weight:400;src:url("file://${FONTES}/Aileron-400.woff2") format("woff2")}
@font-face{font-family:Aileron;font-weight:600;src:url("file://${FONTES}/Aileron-600.woff2") format("woff2")}
@font-face{font-family:Aileron;font-weight:700;src:url("file://${FONTES}/Aileron-700.woff2") format("woff2")}
@page{size:210mm 297mm;margin:0}
:root{--ink:#141414;--steel:#4c4b4b;--muted:#6a6866;--line:rgba(20,20,20,.12);--c100:#f1efeb;--c300:#d8d5cf;--orange:#cd500e;--surface:#fff}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:var(--steel);font-family:Aileron,sans-serif;font-size:10pt;line-height:1.45;font-variant-numeric:tabular-nums lining-nums}
.folha{position:relative;width:210mm;height:297mm;padding:16mm 18mm 14mm;page-break-after:always;overflow:hidden;display:flex;flex-direction:column}
header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--ink);padding-bottom:3mm;margin-bottom:8mm}
.marca{color:var(--ink);font-size:14pt;line-height:1;letter-spacing:-.01em;white-space:nowrap;margin:0}
.marca b{font-weight:700}.marca span{font-weight:400}
.marca::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;background:url("file://${LOGOS}/marca-cor.svg") no-repeat center/contain}
.ref{margin:0;font-size:8pt;color:var(--muted)}
h2{font-weight:300;font-size:26pt;line-height:1.05;letter-spacing:-.02em;color:var(--ink);margin:0 0 6mm;max-width:22ch}
h3{font-weight:600;font-size:11pt;color:var(--ink);margin:6mm 0 2mm}
.corpo{flex:1;min-height:0}
p{margin:0 0 2.6mm;max-width:68ch}
ul{margin:0 0 2.6mm;padding-left:4.5mm}li{margin-bottom:1.6mm;max-width:70ch}li ul{margin:1.2mm 0 0}
code{font-family:"IBM Plex Mono",ui-monospace,Menlo,monospace;font-size:.9em;color:var(--ink);background:var(--c100);padding:0 .25em}
footer{display:flex;justify-content:space-between;border-top:1px solid var(--line);padding-top:2.5mm;margin-top:auto;font-size:8pt;color:var(--muted)}
.capa{background:var(--surface);padding:0}
.capa .alto{height:150mm;background:var(--c100);display:flex;align-items:flex-end;padding:18mm}
.capa .alto svg{height:24mm;width:auto}
.capa .baixo{padding:16mm 18mm}
.capa h1{font-weight:300;font-size:44pt;line-height:.98;letter-spacing:-.03em;color:var(--ink);margin:0 0 6mm}
.capa .lead{font-size:13pt;color:var(--steel);max-width:52ch}
.capa .meta{position:absolute;left:18mm;bottom:14mm;font-size:9pt;color:var(--muted)}
.grelha2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8mm}
.logos{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.logos div{height:34mm;display:flex;align-items:center;justify-content:center;border:1px solid var(--line)}
.logos svg{height:11mm;width:auto;max-width:85%}
.logos .escuro{background:#141414;border-color:#141414}
.logos .papel{background:var(--c100)}
.constru svg{width:100%;height:auto}
.pequenos{display:flex;gap:6mm;align-items:center;margin-top:4mm}
.pequenos img{display:block}
.cores{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2mm 4mm}
.sw .amostra{height:7mm;border:1px solid var(--line)}
.sw .amostra.escura{height:3mm;border-top:0}
.sw .n{font-weight:600;color:var(--ink);margin:1mm 0 0;font-size:9pt}
.sw .v{font-size:8pt;margin:0 0 .8mm}.sw .v code{background:none;padding:0;color:var(--muted)}
.sw .u{font-size:6.9pt;color:var(--muted);line-height:1.25;margin:0}
.ts{border-bottom:1px solid var(--line);padding:2.5mm 0}
.ts .espec{color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ts .n{font-weight:600;color:var(--ink);margin:1.5mm 0 0;font-size:9pt}.muted{font-weight:400;color:var(--muted)}
.ts .u{font-size:8pt;color:var(--muted);margin:0}
table{border-collapse:collapse;width:100%;font-size:9pt}td{padding:1.6mm 2mm 1.6mm 0;border-bottom:1px solid var(--line);vertical-align:top}td.num{text-align:right;white-space:nowrap;color:var(--ink)}
.barra{display:inline-block;height:3mm;background:var(--orange);vertical-align:middle}
.agua img{width:100%;display:block;border:1px solid var(--line)}
.agua .nota{font-size:8.5pt;color:var(--muted);margin-top:2mm}
.cont{color:var(--muted);font-weight:400;font-size:14pt}
</style></head><body>
<section class="folha capa"><div class="alto">${svg('logotipo-cor.svg')}</div><div class="baixo"><h1>Design system e identidade.</h1><p class="lead">O que é a PoliLiving no papel, no ecrã e na obra: logótipo, cor, tipografia, folha de desenho, voz e marca de água. Para quem faz apresentações, documentos, o site e a plataforma.</p></div><p class="meta">Versão de ${DATA} · PoliLiving, uma marca Poliune · ficheiros em handoff/design-system e no sistema no Claude</p></section>

<section class="folha" data-titulo="Logótipo"><header><p class="marca"><b>Poli</b><span>Living</span></p><p class="ref">Design system · ${DATA}</p></header><h2>Logótipo.</h2><div class="corpo"><div class="grelha2"><div><h3>Construção</h3><div class="constru"><svg viewBox="-10 -14 128 134" xmlns="http://www.w3.org/2000/svg"><g stroke="#8e8a84" stroke-width=".4" stroke-dasharray="1.5 1.5" fill="none"><rect x="0" y="0" width="100" height="100"/><line x1="22" y1="-8" x2="22" y2="108"/><line x1="78" y1="-8" x2="78" y2="108"/><line x1="-8" y1="22" x2="108" y2="22"/><line x1="-8" y1="78" x2="108" y2="78"/></g><rect x="0" y="22" width="78" height="78" fill="#cd500e"/><path fill="#141414" fill-rule="evenodd" d="M22 0h78v78H22zM30 8v62h62V8z"/><g font-family="IBM Plex Mono,monospace" font-size="4.2" fill="#6a6866"><text x="-9" y="62" transform="rotate(-90 -9 62)" text-anchor="middle">78</text><text x="50" y="-9" text-anchor="middle">78</text><text x="11" y="106" text-anchor="middle">22</text><text x="104" y="40" transform="rotate(90 104 40)" text-anchor="middle">22</text><text x="26" y="-3" text-anchor="middle">8</text></g></svg></div><p>Caixa de 100. Quadrado cheio em laranja em (0, 22), lado 78. Quadrado em contorno na cor do texto em (22, 0), lado 78, traço 8. O cheio é o edifício, sólido e pré-fabricado. O contorno é a leitura que a plataforma faz dele.</p><p>Logótipo: a marca à altura das maiúsculas, espaço de 40 por 100 de altura, "Poli" em Aileron 700 e "Living" em Aileron 400, sem espaço entre as duas palavras.</p></div>
<div><h3>Versões</h3><div class="logos"><div>${svg('logotipo-cor.svg')}</div><div class="escuro">${svg('logotipo-cor-escuro.svg')}</div><div class="papel">${svg('logotipo-preto.svg')}</div><div class="escuro">${svg('logotipo-branco.svg')}</div></div><h3>Marca sozinha, favicon e ícone</h3><div class="pequenos"><img src="${b64(path.join(LOGOS, 'marca-cor-256.png'))}" style="height:14mm"><img src="${b64(path.join(LOGOS, 'icone-app-180.png'))}" style="height:14mm;border-radius:3mm"><img src="${b64(path.join(LOGOS, 'favicon-32.png'))}" style="height:6mm;image-rendering:auto"><img src="${b64(path.join(LOGOS, 'favicon-16.png'))}" style="height:4mm"></div><h3>Regras</h3><ul><li>Laranja sempre presente. Preto e branco só para impressão numa cor.</li><li>Nunca o quadrado laranja sozinho, nunca "Poli Living" separado, nunca rodado, inclinado, com sombra ou gradiente.</li><li>Espaço livre: metade do lado da marca. Mínimos: marca 14 px ou 4 mm, logótipo 90 px ou 24 mm.</li><li>Sobre fundo escuro ou fotografia, a versão laranja e branca. Sobre fundo claro, laranja e tinta.</li></ul></div></div></div><footer><span>PoliLiving, uma marca Poliune</span><span class="pag"></span></footer></section>

<section class="folha" data-titulo="Marca de água"><header><p class="marca"><b>Poli</b><span>Living</span></p><p class="ref">Design system · ${DATA}</p></header><h2>Marca de água.</h2><div class="corpo agua"><img src="${b64(exemplo)}" alt=""><p class="nota">Exemplo: imagem do site poli.living com a marca de água no canto inferior direito.</p><ul style="margin-top:4mm"><li>Todas as imagens e filmes publicados levam o logótipo completo no canto inferior direito, a 62 % de opacidade, com 2 % do lado menor de altura e 2,5 % de margem.</li><li>Laranja e branco sobre fundos escuros, laranja e tinta sobre fundos claros: mede-se a luminância do canto.</li><li>Aplica-se na exportação, com <code>tools/marca/marca-agua.py</code>. Os ficheiros mestres ficam sem marca e não se publicam.</li></ul></div><footer><span>PoliLiving, uma marca Poliune</span><span class="pag"></span></footer></section>

<section class="folha" data-titulo="Cor"><header><p class="marca"><b>Poli</b><span>Living</span></p><p class="ref">Design system · ${DATA}</p></header><h2>Cor.</h2><div class="corpo"><p>Cada amostra mostra o tema Papel (em cima) e o tema Ecrã (faixa em baixo). O laranja é o sinal: uma marca por folha.</p><div class="cores">${cores}</div></div><footer><span>PoliLiving, uma marca Poliune</span><span class="pag"></span></footer></section>

<section class="folha" data-titulo="Tipografia"><header><p class="marca"><b>Poli</b><span>Living</span></p><p class="ref">Design system · ${DATA}</p></header><h2>Tipografia.</h2><div class="corpo fluxo"><p>Aileron em toda a parte, nos pesos 300, 400, 600 e 700. IBM Plex Mono só para dados. Tamanhos para o diapositivo 1920 x 1080; em A4, <code>body-doc</code> 10 pt.</p>${tipo}</div><footer><span>PoliLiving, uma marca Poliune</span><span class="pag"></span></footer></section>

<section class="folha" data-titulo="Espaço, raio, traço e layout"><header><p class="marca"><b>Poli</b><span>Living</span></p><p class="ref">Design system · ${DATA}</p></header><h2>Espaço, raio, traço e layout.</h2><div class="corpo"><table>${espaco}${outros}</table></div><footer><span>PoliLiving, uma marca Poliune</span><span class="pag"></span></footer></section>

${GRUPOS.map(([titulo, nomes]) => folhaTexto(titulo, nomes.map(n => { const s = seccoes.find(x => x.titulo === n); if (!s) return ''; return (nomes.length > 1 && n !== 'PoliLiving' ? `<h3>${esc(n)}</h3>` : '') + s.blocos.map(blocoHtml).join(''); }).join(''))).join('')}

${folhaTexto('Ficheiros.', `<ul><li>Sistema vivo no Claude: "PoliLiving design system" (tokens, componentes com pré-visualização, logótipos e logótipos das entidades parceiras).</li><li>No repositório do site: <code>handoff/design-system/</code> (README, tokens.json, components/bundle.css, assets/Logos/poliliving, assets/Parceiros) e este PDF.</li><li>Logótipo: <code>tools/marca/gera-marca.py</code> gera os SVG e PNG; <code>tools/marca/aplica-marca.py</code> põe a marca nas páginas, favicon e ícone de iPhone; <code>tools/marca/marca-agua.py</code> aplica a marca de água.</li><li>Fontes: Aileron (licença OFL, em <code>docs/fonts/</code>) e IBM Plex Mono (Google Fonts).</li><li>Cópia de segurança: pasta "Poli.living backup" no Google Drive e ramo <code>gd/trabalho-obra</code> no GitHub.</li></ul>`)}
<script>
// paginação: uma secção .fluxo que não cabe divide-se em páginas de continuação, bloco a bloco (nunca a meio de um bloco)
(function(){
  const folhas=[...document.querySelectorAll('.folha')];
  for(const f of folhas){
    const corpo=f.querySelector('.corpo.fluxo'); if(!corpo) continue;
    let atual=f, c=corpo;
    const cabe=()=>c.scrollHeight<=c.clientHeight+1;
    while(!cabe()){
      const blocos=[...c.children]; const movidos=[];
      while(blocos.length>1 && !cabe()){ movidos.unshift(blocos.pop()); c.removeChild(movidos[0]); }
      if(!movidos.length) break;
      const nova=atual.cloneNode(false); nova.innerHTML=atual.innerHTML;
      const nc=nova.querySelector('.corpo.fluxo'); nc.innerHTML=''; movidos.forEach(b=>nc.appendChild(b));
      nova.querySelector('h2').innerHTML=atual.querySelector('h2').textContent.replace(/\\(continuação\\)/,'').trim()+' <span class="cont">(continuação)</span>';
      atual.after(nova); atual=nova; c=nc;
    }
  }
  const todas=[...document.querySelectorAll('.folha')];
  todas.forEach((f,i)=>{const p=f.querySelector('.pag'); if(p) p.textContent=(i+1)+' / '+todas.length;});
  window.__transborda=todas.filter(f=>{const c=f.querySelector('.corpo');return c&&c.scrollHeight>c.clientHeight+1;}).map(f=>f.dataset.titulo||'capa');
  window.__paginas=todas.length;
})();
</script>
</body></html>`;

(async () => {
  const tmp = path.join(RAIZ, 'handoff', 'design-system', '.design-system.html');
  fs.writeFileSync(tmp, html);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const pg = await b.newPage();
  await pg.goto('file://' + tmp); await pg.waitForTimeout(600); await pg.evaluate(() => document.fonts.ready);
  const transborda = await pg.evaluate(() => window.__transborda), paginas = await pg.evaluate(() => window.__paginas);
  await pg.pdf({ path: SAIDA, width: '210mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
  if (ver) { fs.mkdirSync(ver, { recursive: true }); for (let i = 0; i < paginas; i++) { await pg.evaluate(i => document.querySelectorAll('.folha')[i].scrollIntoView(), i); } }
  await b.close(); fs.unlinkSync(tmp);
  console.log('páginas', paginas, 'transborda', JSON.stringify(transborda), '->', path.relative(RAIZ, SAIDA), Math.round(fs.statSync(SAIDA).size / 1024) + ' KB');
})();
