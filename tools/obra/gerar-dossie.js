/* Dossiê para imprimir (pedido do cliente de 27 dez 2026): capa, índice, um capítulo por página em A4 ao baixo e o preço, com as imagens
   grandes da apresentação e os textos do guião; os anexos (plantas, acabamentos, equipamentos) são os PDF A3 já gerados e juntam-se à parte.
   node tools/obra/gerar-dossie.js <saida.pdf> [--valores-de <index.html>] [--ver <pasta>] [--data "28 de dezembro de 2026"] [--anexos a.pdf b.pdf ...]
   Com --anexos, os PDF A3 (plantas, acabamentos, equipamentos) entram no fim do mesmo ficheiro, reduzidos a A4 ao baixo (71 %, em vetor),
   com uma folha de separação e os números de página no índice; precisa de python3 com pypdf.
   Lê docs/obra-pombal-7f3k/index.html (bloco dados). Os valores em euros vêm do index.html indicado em --valores-de (a cópia publicada,
   gerada com --final --com-valores), porque a cópia de trabalho tem "000 000 €". Sem valores reais, o dossiê não se escreve. */
'use strict';
const fs = require('fs'), path = require('path');
const A = process.argv.slice(2), ALVO = A.find(a => !a.startsWith('--') && (A.indexOf(a) === 0 || !A[A.indexOf(a) - 1].startsWith('--')));
const opt = n => { const i = A.indexOf(n); return i >= 0 ? A[i + 1] : null; };
if (!ALVO) { console.error('uso: gerar-dossie.js <saida.pdf> [--valores-de <index.html>] [--ver <pasta>] [--data <texto>]'); process.exit(2); }
const DOCS = path.join(__dirname, '../../docs'), D = path.join(DOCS, 'obra-pombal-7f3k'), M = path.join(D, 'media');
const DATA = opt('--data') || '28 de dezembro de 2026', VER = opt('--ver');
const ANEXOS = (() => { const i = A.indexOf('--anexos'); if (i < 0) return []; const l = []; for (let k = i + 1; k < A.length && !A[k].startsWith('--'); k++) l.push(A[k]); return l; })();
const { execFileSync } = require('child_process');
const nomeAnexo = f => { const n = path.basename(f, '.pdf'); return /plantas/i.test(n) ? 'Plantas: pisos, casas tipo, implantação, corte e alçados' : /equipamentos/i.test(n) ? 'Equipamentos' : /acabamentos/i.test(n) ? 'Acabamentos' : n; };   /* pelo nome do ficheiro, não pela pasta */
const paginasDe = fs_ => fs_.length ? execFileSync('python3', ['-I', '-c', 'import sys,pypdf;print(" ".join(str(len(pypdf.PdfReader(f).pages)) for f in sys.argv[1:]))', ...fs_], { encoding: 'utf8' }).trim().split(' ').map(Number) : [];
const dados = f => JSON.parse(fs.readFileSync(f, 'utf8').match(/<script type="application\/json" id="dados">([\s\S]*?)<\/script>/)[1]);
const J = dados(path.join(D, 'index.html')), caps = J.capitulos, grupos = J.grupos;
const JV = dados(opt('--valores-de') || path.join(D, 'index.html')), preco = caps.find(c => c.id === 'preco'), precoV = JV.capitulos.find(c => c.id === 'preco');
if (!precoV || !precoV.valores || precoV.valores.some(v => /^0[0 ]*€/.test(v.valor))) { console.error('sem valores reais: passar --valores-de com a cópia publicada'); process.exit(1); }
preco.valores = precoV.valores;
const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const b64 = f => fs.readFileSync(f).toString('base64');
const img = id => { const f = path.join(M, id + '-g.webp'); if (!fs.existsSync(f)) throw new Error('falta ' + f); return 'data:image/webp;base64,' + b64(f); };
const letra = [400, 600, 700].map(w => `@font-face{font-family:"Aileron";font-weight:${w};src:url(data:font/woff2;base64,${b64(path.join(DOCS, 'fonts', `Aileron-${w}.woff2`))}) format("woff2")}`).join('');

const CSS = `
@page{size:297mm 210mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--surface:#fff;--concrete-100:#f1efeb;--concrete-300:#d8d5cf;--concrete-600:#8e8a84;--ink:#141414;--steel:#4c4b4b;--muted:#6a6866;--orange:#cd500e;--line:rgba(20,20,20,.12)}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{background:var(--surface);color:var(--steel);font-family:"Aileron";font-size:3.1mm;line-height:1.4;font-variant-numeric:tabular-nums lining-nums}
.folha{position:relative;width:297mm;height:210mm;overflow:hidden;break-after:page;break-inside:avoid;background:var(--surface);padding:14mm 14mm 16mm}
.folha:last-child{break-after:auto}
.marca{color:var(--ink);font-size:6mm;line-height:1;letter-spacing:-.01em;white-space:nowrap}
.marca::before{content:"";display:inline-block;width:.38em;height:.38em;margin-right:.35em;vertical-align:.155em;background:var(--orange)}
.marca b{font-weight:700}.marca span{font-weight:400}
.pe{position:absolute;left:14mm;right:14mm;bottom:8mm;display:flex;justify-content:space-between;align-items:baseline;color:var(--muted);font-size:2.6mm;border-top:.2mm solid var(--line);padding-top:2mm}
.pe .marca{font-size:3.6mm}
.pe .n{color:var(--ink);font-weight:600}
h1{color:var(--ink);font-size:9.5mm;font-weight:600;line-height:1.05;letter-spacing:-.025em}
.grupo{color:var(--muted);font-size:2.8mm;text-transform:none;letter-spacing:.02em;margin-bottom:2mm}
.capitulo{display:grid;grid-template-columns:184mm 1fr;gap:9mm;margin-top:6mm}
.imagem{position:relative;width:184mm;height:103.5mm;background:var(--concrete-100);overflow:hidden}
.imagem img{display:block;width:100%;height:100%;object-fit:cover}
.imagem.inteira img{object-fit:contain}
.ponto{position:absolute;width:5.2mm;height:5.2mm;margin:-2.6mm 0 0 -2.6mm;background:var(--orange);color:#fff;font-size:3mm;font-weight:700;line-height:5.2mm;text-align:center}
.texto{display:flex;flex-direction:column;min-width:0}
.lead{color:var(--ink);font-size:4.2mm;line-height:1.3;font-weight:400}
.nota{margin-top:2.4mm;color:var(--muted);font-size:2.7mm;line-height:1.35}
h2{margin-top:5mm;padding-bottom:1.4mm;border-bottom:.25mm solid var(--ink);color:var(--muted);font-size:2.6mm;font-weight:400}
dl{margin-top:1.2mm}
dl div{display:grid;grid-template-columns:6mm 1fr;gap:0 1.5mm;padding:1.5mm 0;border-bottom:.15mm solid var(--line);line-height:1.3}
dl div.semNumero{grid-template-columns:1fr}
dl i{display:inline-block;width:4.4mm;height:4.4mm;background:var(--orange);color:#fff;font-style:normal;font-size:2.5mm;font-weight:700;line-height:4.4mm;text-align:center;margin-top:.4mm}
dt{color:var(--ink);font-weight:600;font-size:3mm}
dd{grid-column:2;color:var(--ink);font-size:2.9mm}
dl div.semNumero dd{grid-column:1}
dd small{display:block;color:var(--muted);font-size:2.7mm;line-height:1.35;margin-top:.3mm}
.legenda{margin-top:auto;padding-top:3mm;color:var(--muted);font-size:2.6mm;line-height:1.35}
/* prazo: diagrama ao comprido */
.largo{margin-top:5mm}
.largo .cabeca{display:grid;grid-template-columns:1fr 1fr;gap:9mm;align-items:start}
.largo .cabeca .nota{margin-top:.8mm}
.diagrama{margin:5mm 0 1mm;width:269mm;background:#fff}
.diagrama img{display:block;width:100%;height:auto}
dl.duas{columns:2;column-gap:10mm}
dl.duas div{break-inside:avoid}
/* capa */
.capa{padding:0}
.capa .foto{position:absolute;left:0;top:0;width:297mm;height:138mm;overflow:hidden}
.capa .foto img{width:100%;height:100%;object-fit:cover;object-position:50% 60%}
.capa .baixo{position:absolute;left:14mm;right:14mm;top:138mm;bottom:0;padding-top:11mm}
.capa .marca{font-size:9mm}
.capa h1{margin-top:7mm;font-size:16mm}
.capa .sub{margin-top:3mm;color:var(--steel);font-size:5mm}
.capa .meta{position:absolute;left:0;right:0;bottom:10mm;display:flex;justify-content:space-between;color:var(--muted);font-size:3mm}
/* índice */
.indice{display:grid;grid-template-columns:1fr 1fr;gap:0 14mm;margin-top:8mm}
.indice h3{margin-top:5mm;padding-bottom:1.2mm;border-bottom:.25mm solid var(--ink);color:var(--muted);font-size:2.7mm;font-weight:400}
.indice h3:first-child{margin-top:0}
.indice ol{list-style:none}
.indice li{display:flex;justify-content:space-between;gap:4mm;padding:1.6mm 0;border-bottom:.15mm solid var(--line);color:var(--ink);font-size:3.2mm}
.indice li span:last-child{color:var(--muted);font-variant-numeric:tabular-nums}
.indice .anexos li{color:var(--steel)}
.indice .anexos.grande li{font-size:4.2mm;padding:3mm 0;color:var(--ink)}
/* preço */
.valores{display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:3mm 6mm;margin-top:5mm}
.valor b{display:block;color:var(--ink);font-size:8.6mm;font-weight:600;line-height:1;letter-spacing:-.03em}
.valor span{display:block;margin-top:1.2mm;color:var(--muted);font-size:2.9mm}
.iva{margin-top:3mm;color:var(--ink);font-size:2.9mm;font-weight:600}
dd b{font-weight:400;color:var(--muted)}
`;

/* ---- as fotografias das peças (parceiros, prazo, plantas): capturam-se da própria página, sem o texto, em 1920x1080 a 2x ---- */
async function capturas(b){
  const out = {}, u = 'file://' + path.join(D, 'index.html');
  for (const id of ['parceiros', 'prazo', 'folhas']){
    const c = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2, reducedMotion: 'reduce' }), p = await c.newPage();
    await p.goto(u + '#' + id); await p.waitForFunction(() => window.__obra && __obra.estado().certo, null, { timeout: 20000 }).catch(() => {});
    await p.waitForSelector('.visor', { timeout: 20000 }); await p.waitForTimeout(600);
    await p.keyboard.press('t'); await p.addStyleTag({ content: '.visor button{visibility:hidden!important}' }); await p.waitForTimeout(1200);
    if (id === 'prazo') await p.waitForFunction(() => [...document.querySelectorAll('.dprazo-fase i')].every(e => +e.style.getPropertyValue('--cheia') === 1), null, { timeout: 12000 }).catch(() => {});
    await p.waitForTimeout(400);
    const el = await p.$(id === 'prazo' ? '.dprazo' : id === 'parceiros' ? '.pc-lista' : '.visor'); out[id] = 'data:image/png;base64,' + (await el.screenshot({ type: 'png' })).toString('base64');
    const r = await el.boundingBox(); out[id + ':am'] = r.width / r.height;
    await c.close();
  }
  return out;
}

function pagCapitulo(c, n, cap){
  const de = c.imagemDe || c.id, pontos = (c.pontos || []).filter(p => p.material || p.detalhe), comMarca = pontos.filter(p => !p.semMarca && p.x != null);
  let foto;
  if (c.peca && cap[c.id]) foto = `<div class="imagem inteira" style="background:#fff"><img src="${cap[c.id]}" alt=""></div>`;
  else foto = `<div class="imagem${c.inteira ? ' inteira' : ''}"><img src="${img(de)}" alt="${esc(c.alt)}">${comMarca.map((p, i) => `<span class="ponto" style="left:${(p.x * 100).toFixed(2)}%;top:${(p.y * 100).toFixed(2)}%">${i + 1}</span>`).join('')}</div>`;
  const fase = p => c.id === 'prazo' && c.prazo ? c.prazo.fases.find(f => f.rotulo === p.rotulo) : null, meses = f => f ? ` <b>(${f.inicio === 0 ? 'do início' : 'do mês ' + String(f.inicio).replace('.', ',')} ao mês ${String(f.fim).replace('.', ',')})</b>` : '';
  const lista = pontos.length ? `<h2>${esc(c.pontosNome || 'Pontos')}${c.id === 'prazo' ? ', em meses de obra' : ''}</h2><dl>` + pontos.map(p => { const k = comMarca.indexOf(p); return `<div${k < 0 ? ' class="semNumero"' : ''}>${k < 0 ? '' : `<i>${k + 1}</i>`}<dt>${esc(p.rotulo)}</dt><dd>${esc(p.material)}${meses(fase(p))}${p.detalhe ? `<small>${esc(p.detalhe)}</small>` : ''}</dd></div>`; }).join('') + '</dl>' : '';
  let extra = '';
  if (c.id === 'folhas' && c.folhas) extra = `<h2>Folhas</h2><dl>` + c.folhas.map(f => `<div class="semNumero"><dt>${esc(f.titulo)}</dt><dd>${esc(f.detalhe)}${f.casas && f.casas.length ? `<small>${f.casas.map(h => esc(h.titulo) + ': ' + esc(h.material).toLowerCase() + ', ' + esc(h.detalhe).replace(/\.$/, '').toLowerCase()).join('. ')}.</small>` : ''}</dd></div>`).join('') + '</dl><p class="nota">Plantas completas, implantação, corte e alçados no Anexo A.</p>';
  if (c.id === 'preco') foto = `<div>${foto}<div class="valores">${c.valores.map(v => `<div class="valor"><b>${esc(v.valor)}</b><span>${esc(v.legenda)}</span></div>`).join('')}</div><p class="iva">Valores sem IVA; acresce IVA à taxa em vigor.</p></div>`;
  const lead = c.id === 'folhas' ? c.texto.replace(/\s*Toque numa casa[^.]*\./, '') : c.texto;      /* no papel não se toca */
  const texto = `<div class="texto"><p class="lead">${esc(lead)}</p>${c.nota && c.id !== 'preco' ? `<p class="nota">${esc(c.nota)}</p>` : ''}${lista}${c.id === 'preco' ? `<p class="nota">${esc(c.nota)}</p>` : extra}</div>`;
  if (c.id === 'prazo') return `<section class="folha"><p class="grupo">${esc(grupos[c.grupo])}</p><h1>${esc(c.titulo)}</h1><div class="largo"><div class="cabeca"><p class="lead">${esc(c.texto)}</p>${c.nota ? `<p class="nota">${esc(c.nota)}</p>` : ''}</div><div class="diagrama"><img src="${cap.prazo}" alt=""></div><div class="texto">${lista.replace('<dl>', '<dl class="duas">')}</div></div>${pe(n)}</section>`;
  return `<section class="folha"><p class="grupo">${esc(grupos[c.grupo])}</p><h1>${esc(c.titulo)}</h1><div class="capitulo">${foto}${texto}</div>${pe(n)}</section>`;
}
const pe = n => `<footer class="pe"><span class="marca"><b>Poli</b><span>Living</span></span><span>Habitação acessível para Pombal · Câmara Municipal de Pombal · ${esc(DATA)}</span><span class="n">${n}</span></footer>`;

(async () => {
  const { chromium } = require('playwright'), b = await chromium.launch();
  const cap = await capturas(b);
  const lista = caps.filter(c => c.id !== 'capa');
  const capa = caps[0];
  const paginas = [];
  paginas.push(`<section class="folha capa"><div class="foto"><img src="${img('capa')}" alt=""></div><div class="baixo"><p class="marca"><b>Poli</b><span>Living</span></p><h1>${esc(capa.titulo)}</h1><p class="sub">${esc(capa.texto)}</p><div class="meta"><span>Apresentação à Câmara Municipal de Pombal</span><span>${esc(DATA)}</span></div></div></section>`);
  /* índice: capítulos a partir da página 3 */
  let n = 3; const pag = {}; for (const c of lista) pag[c.id] = n++;
  const porGrupo = grupos.map((g, i) => `<h3>${esc(g)}</h3><ol>` + lista.filter(c => c.grupo === i).map(c => `<li><span>${esc(c.indice || c.titulo)}</span><span>${pag[c.id]}</span></li>`).join('') + '</ol>');
  const meio = Math.ceil(porGrupo.length / 2);
  /* anexos: no mesmo documento, a seguir a uma folha de separação (página n), ou à parte */
  const nAnexos = paginasDe(ANEXOS), letras = 'ABCDEFGH'; let pa = n + 1; const anexos = ANEXOS.map((f, i) => { const a = { letra: letras[i], nome: nomeAnexo(f), folhas: nAnexos[i], pagina: pa }; pa += nAnexos[i]; return a; });
  const listaAnexos = ANEXOS.length ? `<h3>Anexos, a partir da página ${n}</h3><ol class="anexos">` + anexos.map(a => `<li><span>${a.letra}. ${esc(a.nome)}</span><span>${a.pagina}</span></li>`).join('') + '</ol>'
    : `<h3>Anexos, em A3, no segundo PDF</h3><ol class="anexos"><li><span>A. Plantas: pisos, casas tipo, implantação, corte e alçados</span><span>7 folhas</span></li><li><span>B. Acabamentos</span><span>5 folhas</span></li><li><span>C. Equipamentos</span><span>3 folhas</span></li></ol>`;
  paginas.push(`<section class="folha"><p class="grupo">Índice</p><h1>Do terreno à chave na mão, peça a peça.</h1><div class="indice"><div>${porGrupo.slice(0, meio).join('')}</div><div>${porGrupo.slice(meio).join('')}${listaAnexos}</div></div>${pe(2)}</section>`);
  for (const c of lista) paginas.push(pagCapitulo(c, pag[c.id], cap));
  if (ANEXOS.length) paginas.push(`<section class="folha"><p class="grupo">Anexos</p><h1>Plantas, acabamentos e equipamentos.</h1><div class="indice" style="grid-template-columns:1fr"><div><ol class="anexos grande">${anexos.map(a => `<li><span>${a.letra}. ${esc(a.nome)}</span><span>${a.folhas} folhas, página ${a.pagina}</span></li>`).join('')}</ol><p class="nota" style="margin-top:6mm;max-width:190mm">Folhas desenhadas em A3 ao baixo, aqui reduzidas a A4 (71 %). As escalas escritas no cartucho valem para impressão em A3; a barra de escala desenhada mantém-se certa em qualquer formato.</p></div></div>${pe(n)}</section>`);
  const html = `<!DOCTYPE html><html lang="pt"><head><meta charset="utf-8"><title>PoliLiving, habitação acessível para Pombal</title><style>${letra}${CSS}</style></head><body>${paginas.join('')}</body></html>`;
  const p = await b.newPage(); await p.setContent(html, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  /* nada pode sair da folha nem passar por cima do rodapé */
  const mal = await p.evaluate(() => [...document.querySelectorAll('.folha')].flatMap((f, k) => { const q = f.getBoundingClientRect(), r = f.querySelector('.pe'), lim = r ? r.getBoundingClientRect().top - 4 : q.bottom;
    return [...f.querySelectorAll('.texto > *, .texto dl div, .indice li, .valor')].filter(e => e.getBoundingClientRect().bottom > lim).map(e => `página ${k + 1}: "${e.textContent.trim().slice(0, 40)}" passa do rodapé`); }));
  if (mal.length) { console.error(mal.join('\n')); await b.close(); process.exit(1); }
  fs.mkdirSync(path.dirname(ALVO), { recursive: true });
  const so = ANEXOS.length ? ALVO.replace(/\.pdf$/i, '') + '.so-dossie.pdf' : ALVO;
  await p.pdf({ path: so, width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true, tagged: true });
  if (ANEXOS.length) {
    execFileSync('python3', ['-I', '-c', `import sys,pypdf
out,dos,*an=sys.argv[1:]
w=pypdf.PdfWriter()
for q in pypdf.PdfReader(dos).pages: w.add_page(q)
for f in an:
    for q in pypdf.PdfReader(f).pages:
        q.scale_to(841.8898, 595.2756); w.add_page(q)
w.write(out)`, ALVO, so, ...ANEXOS]);
    fs.unlinkSync(so);
  }
  if (VER) { fs.mkdirSync(VER, { recursive: true }); await p.setViewportSize({ width: 1123, height: 794 }); for (const [k, e] of (await p.$$('.folha')).entries()) await e.screenshot({ path: path.join(VER, String(k + 1).padStart(2, '0') + '.png') }); }
  await b.close(); console.log('dossiê: ' + paginas.length + ' páginas' + (ANEXOS.length ? ' + ' + nAnexos.reduce((a, b) => a + b, 0) + ' de anexos' : '') + ' em ' + ALVO);
})().catch(e => { console.error(e); process.exit(1); });
