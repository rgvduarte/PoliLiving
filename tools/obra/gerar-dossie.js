/* Dossiê para imprimir (pedido do cliente de 27 dez 2026): um resumo comercial executivo para acompanhar a apresentação e ficar na mesa
   da Câmara. A4 ao baixo: capa, resumo de uma página, índice, um capítulo por página (imagem grande com os pontos numerados, texto e lista)
   e o preço; os anexos (plantas, acabamentos, equipamentos) são os PDF A3 já gerados. Lê-se de seguida, por isso uma frase que já apareceu
   num capítulo anterior não volta a entrar (ver semRepetir); as notas, que são ressalvas, ficam sempre.
   --compacto (pedido do cliente de 27 dez 2026, 17h: "o objetivo é o projeto no terreno 2, o início pode ser um resumo clean"): 12 páginas
   centradas na Rua Quinta dos Pereiras (capa, resumo, terreno, blocos, casas, sala e cozinha, quarto e banho, equipamentos e plataforma,
   prazo, como se constrói em oito imagens, bairro e parceiros, preço) e os anexos a seguir, sem índice nem folha de separação.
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
const DATA = opt('--data') || '28 de dezembro de 2026', VER = opt('--ver'), COMPACTO = A.includes('--compacto');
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
/* --imagem id=caminho troca a imagem de um capítulo só no dossiê (por exemplo, a sala antiga enquanto a nova não está pronta) */
const SUBST = Object.fromEntries(A.flatMap((a, i) => a === '--imagem' && A[i + 1] && A[i + 1].includes('=') ? [A[i + 1].split(/=(.*)/s).slice(0, 2)] : []));
const img = id => { const f = SUBST[id] || path.join(M, id + '-g.webp'); if (!fs.existsSync(f)) throw new Error('falta ' + f); const e = f.toLowerCase().split('.').pop(); return 'data:image/' + (e === 'jpg' ? 'jpeg' : e) + ';base64,' + b64(f); };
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
.marca::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;background:url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22%3E%3Crect x=%220%22 y=%2222%22 width=%2278%22 height=%2278%22 fill=%22%23cd500e%22/%3E%3Cpath fill=%22%23141414%22 fill-rule=%22evenodd%22 d=%22M22 0h78v78H22zM30 8v62h62V8z%22/%3E%3C/svg%3E") no-repeat center/contain}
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
/* resumo */
.resumo{display:grid;grid-template-columns:1fr 84mm;gap:14mm;margin-top:8mm}
.resumo .lead{font-size:4.6mm}
dl.razoes{margin-top:6mm}
dl.razoes div{grid-template-columns:1fr;padding:2.6mm 0}
dl.razoes dt{font-size:3.4mm}
dl.razoes dd{grid-column:1;margin-top:.6mm;color:var(--steel);font-size:3.1mm;line-height:1.4}
.numeros{display:grid;grid-template-columns:1fr 1fr;gap:6mm 6mm;align-content:start;margin-top:2mm}
.numeros b{display:block;color:var(--ink);font-size:11mm;font-weight:600;line-height:1;letter-spacing:-.03em}
.numeros span{display:block;margin-top:1.4mm;color:var(--muted);font-size:2.9mm;line-height:1.3}
.folha.branca{background:#fff}
/* páginas duplas e quadro de imagens (modo compacto) */
.dupla{display:grid;grid-template-columns:1fr 1fr;gap:0 9mm;margin-top:5mm}
.dupla .imagem{width:124mm;height:69.75mm}
.dupla dl{margin-top:3mm;columns:2;column-gap:7mm;width:124mm}
.dupla dl div{break-inside:avoid;margin-top:1.2mm}
.dupla .lead{grid-column:1 / -1;max-width:230mm}
.dupla .nota{grid-column:1 / -1;margin-bottom:4mm}
.dupla h2{margin-top:3mm}
.dupla .pe-nota{grid-column:1 / -1;margin-top:3mm;color:var(--muted);font-size:2.7mm}
.quadro{display:grid;grid-template-columns:repeat(4,1fr);gap:5mm 6mm;margin-top:6mm}
.quadro .imagem{width:100%;height:auto;aspect-ratio:16/9}
.quadro dt{margin-top:2mm;color:var(--ink);font-weight:600;font-size:3mm}
.quadro dd{margin-top:.4mm;color:var(--steel);font-size:2.8mm;line-height:1.35}
.equip{display:grid;grid-template-columns:150mm 1fr;gap:0 9mm;margin-top:5mm}
.equip .imagem{width:150mm;height:84.4mm}
.equip .lado{display:flex;flex-direction:column;min-width:0}
.equip .baixo{margin-top:4mm}
.equip dl.duas{columns:2;column-gap:8mm}
.equip dl.duas div{break-inside:avoid}
.resumo .conteudo{margin-top:6mm;padding-top:2.5mm;border-top:.25mm solid var(--ink);color:var(--steel);font-size:2.9mm;line-height:1.5}
.resumo .conteudo b{color:var(--ink);font-weight:600}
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
    await p.keyboard.press('t');
    /* só nas folhas: os botões de navegação do visor saem da fotografia; no prazo cada fase é um botão e tem de ficar */
    if (id === 'folhas') await p.addStyleTag({ content: '.visor button{visibility:hidden!important}' });
    await p.waitForTimeout(1200);
    if (id === 'prazo') await p.waitForFunction(() => [...document.querySelectorAll('.dprazo-fase i')].every(e => +e.style.getPropertyValue('--cheia') === 1), null, { timeout: 12000 }).catch(() => {});
    await p.waitForTimeout(400);
    const el = await p.$(id === 'prazo' ? '.dprazo' : id === 'parceiros' ? '.pc-lista' : '.visor'); out[id] = 'data:image/png;base64,' + (await el.screenshot({ type: 'png' })).toString('base64');
    const r = await el.boundingBox(); out[id + ':am'] = r.width / r.height;
    await c.close();
  }
  return out;
}

/* Repetições: o mesmo material e a mesma frase aparecem em vários capítulos da apresentação (cada ecrã vive sozinho); no papel lê-se de
   seguida. Uma frase que já saiu, ou que está contida numa que já saiu, não volta: a primeira frase de cada capítulo fica sempre. */
const VISTAS = [], norm = s => String(s || '').normalize('NFC').replace(/[\u2060\u00ad]/g, '').replace(/\s+/g, ' ').trim().toLowerCase();
const frases = s => String(s || '').match(/[^.!?]+[.!?]+(?=\s|$)|[^.!?]+$/g) || [];
const jaVista = k => k.length >= 12 && VISTAS.some(v => v === k || v.includes(k) || k.includes(v));
const semRepetir = (s, primeira) => { const out = []; for (const [i, f] of frases(s).entries()) { const k = norm(f); if ((i === 0 && primeira) || !jaVista(k)) out.push(f.trim()); if (k.length >= 12) VISTAS.push(k); } return out.join(' '); };
const OMITIR = { 'terreno-2': ['Por fases'] };   /* pontos que só repetem a frase principal da mesma página ou de uma página anterior */
const SEM_DETALHE = new Set(['preco']);         /* no preço a lista é um recibo do que está incluído: título e material chegam */

function pagCapitulo(c, n, cap){
  const de = c.imagemDe || c.id, pontos = (c.pontos || []).filter(p => (p.material || p.detalhe) && !(OMITIR[c.id] || []).includes(p.rotulo)), comMarca = pontos.filter(p => !p.semMarca && p.x != null);
  let foto;
  if (c.peca && cap[c.id]) foto = `<div class="imagem inteira" style="background:#fff"><img src="${cap[c.id]}" alt=""></div>`;
  else foto = `<div class="imagem${c.inteira ? ' inteira' : ''}"><img src="${img(de)}" alt="${esc(c.alt)}">${comMarca.map((p, i) => `<span class="ponto" style="left:${(p.x * 100).toFixed(2)}%;top:${(p.y * 100).toFixed(2)}%">${i + 1}</span>`).join('')}</div>`;
  const leadRaw = c.id === 'folhas' ? c.texto.replace(/\s*Toque numa casa[^.]*\./, '') : c.texto;      /* no papel não se toca */
  const lead = semRepetir(leadRaw, true), detalhes = new Map(pontos.map(p => [p, SEM_DETALHE.has(c.id) ? '' : semRepetir(p.detalhe, false)])), det = p => detalhes.get(p) || '';
  const fase = p => c.id === 'prazo' && c.prazo ? c.prazo.fases.find(f => f.rotulo === p.rotulo) : null, meses = f => f ? ` <b>(${f.inicio === 0 ? 'do início' : 'do mês ' + String(f.inicio).replace('.', ',')} ao mês ${String(f.fim).replace('.', ',')})</b>` : '';
  const lista = pontos.length ? `<h2>${esc(c.pontosNome || 'Pontos')}${c.id === 'prazo' ? ', em meses de obra' : ''}</h2><dl>` + pontos.map(p => { const k = comMarca.indexOf(p); return `<div${k < 0 ? ' class="semNumero"' : ''}>${k < 0 ? '' : `<i>${k + 1}</i>`}<dt>${esc(p.rotulo)}</dt><dd>${esc(p.material)}${meses(fase(p))}${det(p) ? `<small>${esc(det(p))}</small>` : ''}</dd></div>`; }).join('') + '</dl>' : '';
  let extra = '';
  if (c.id === 'folhas' && c.folhas) extra = `<h2>Folhas</h2><dl>` + c.folhas.map(f => `<div class="semNumero"><dt>${esc(f.titulo)}</dt><dd>${esc(f.detalhe)}</dd></div>`).join('') + '</dl><p class="nota">Plantas completas, implantação, corte e alçados no Anexo A.</p>';
  if (c.id === 'preco') foto = `<div>${foto}<div class="valores">${c.valores.map(v => `<div class="valor"><b>${esc(v.valor)}</b><span>${esc(v.legenda)}</span></div>`).join('')}</div><p class="iva">Valores sem IVA; acresce IVA à taxa em vigor.</p></div>`;
  const texto = `<div class="texto"><p class="lead">${esc(lead)}</p>${c.nota && c.id !== 'preco' ? `<p class="nota">${esc(c.nota)}</p>` : ''}${lista}${c.id === 'preco' ? `<p class="nota">${esc(c.nota)}</p>` : extra}</div>`;
  if (c.id === 'prazo') return `<section class="folha"><p class="grupo">${esc(grupos[c.grupo])}</p><h1>${esc(c.titulo)}</h1><div class="largo"><div class="cabeca"><p class="lead">${esc(lead)}</p>${c.nota ? `<p class="nota">${esc(c.nota)}</p>` : ''}</div><div class="diagrama"><img src="${cap.prazo}" alt=""></div><div class="texto">${lista.replace('<dl>', '<dl class="duas">')}</div></div>${pe(n)}</section>`;
  return `<section class="folha"><p class="grupo">${esc(grupos[c.grupo])}</p><h1>${esc(c.titulo)}</h1><div class="capitulo">${foto}${texto}</div>${pe(n)}</section>`;
}
/* ---- modo compacto: peças reutilizáveis ---- */
const porId = Object.fromEntries(caps.map(c => [c.id, c]));
const primeira = s => (frases(s)[0] || '').trim();
function azulejo(c, cap, largura){   /* uma imagem com as marcas numeradas; devolve {html, pontos, comMarca} */
  const de = c.imagemDe || c.id, pontos = (c.pontos || []).filter(p => (p.material || p.detalhe) && !(OMITIR[c.id] || []).includes(p.rotulo)), comMarca = pontos.filter(p => !p.semMarca && p.x != null);
  const html = c.peca && cap[c.id] ? `<div class="imagem inteira" style="background:#fff"><img src="${cap[c.id]}" alt=""></div>`
    : `<div class="imagem${c.inteira ? ' inteira' : ''}"><img src="${img(de)}" alt="${esc(c.alt)}">${comMarca.map((p, i) => `<span class="ponto" style="left:${(p.x * 100).toFixed(2)}%;top:${(p.y * 100).toFixed(2)}%">${i + 1}</span>`).join('')}</div>`;
  return { html, pontos, comMarca };
}
function listaDe(c, t, nome, semDetalhe){
  if (!t.pontos.length) return '';
  const det = p => semDetalhe ? '' : semRepetir(p.detalhe, false);
  return `<h2>${esc(nome || c.pontosNome || 'Pontos')}</h2><dl>` + t.pontos.map(p => { const k = t.comMarca.indexOf(p), d = det(p); return `<div${k < 0 ? ' class="semNumero"' : ''}>${k < 0 ? '' : `<i>${k + 1}</i>`}<dt>${esc(p.rotulo)}</dt><dd>${esc(p.material)}${d ? `<small>${esc(d)}</small>` : ''}</dd></div>`; }).join('') + '</dl>';
}
function pagDupla(n, grupo, titulo, lead, nota, a, b, cap, extra){
  const A_ = porId[a], B_ = porId[b], ta = azulejo(A_, cap), tb = azulejo(B_, cap);
  const l = semRepetir(lead, true);
  return `<section class="folha"><p class="grupo">${esc(grupo)}</p><h1>${esc(titulo)}</h1><div class="dupla"><p class="lead">${esc(l)}</p>${nota ? `<p class="nota">${esc(nota)}</p>` : '<p class="nota"></p>'}
    <div>${ta.html}${listaDe(A_, ta, null, true)}</div><div>${tb.html}${listaDe(B_, tb, null, true)}</div>${extra ? `<p class="pe-nota">${esc(extra)}</p>` : ''}</div>${pe(n)}</section>`;
}
function pagQuadro(n, grupo, titulo, lead, ids, nota){
  const l = semRepetir(lead, true);
  return `<section class="folha"><p class="grupo">${esc(grupo)}</p><h1>${esc(titulo)}</h1><div class="texto" style="margin-top:5mm"><p class="lead">${esc(l)}</p>${nota ? `<p class="nota">${esc(nota)}</p>` : ''}</div><div class="quadro">` +
    ids.map(id => { const c = porId[id], de = c.imagemDe || c.id; return `<div><div class="imagem"><img src="${img(de)}" alt="${esc(c.alt)}"></div><dt>${esc(c.indice || c.titulo)}</dt><dd>${esc(semRepetir(primeira(c.texto), true))}</dd></div>`; }).join('') + `</div>${pe(n)}</section>`;
}
function pagEquip(n, cap){
  const P_ = porId.plataforma, E_ = porId.equipamentos, tp = azulejo(P_, cap), te = azulejo(E_, cap);
  return `<section class="folha"><p class="grupo">Para fechar</p><h1>Plataforma e equipamentos incluídos.</h1><div class="equip">
    <div class="lado">${tp.html}<div class="baixo"><h2>Equipamentos incluídos no preço</h2><dl class="duas">${te.pontos.map(p => `<div class="semNumero"><dt>${esc(p.rotulo)}</dt><dd>${esc(p.material)}</dd></div>`).join('')}</dl><p class="nota">${esc(E_.nota)}</p></div></div>
    <div class="lado"><p class="lead">${esc(semRepetir(P_.texto, true))}</p><p class="nota">${esc(P_.nota)}</p>${listaDe(P_, tp)}</div></div>${pe(n)}</section>`;
}
function pagResumo(n, pags){
  return `<section class="folha"><p class="grupo">Resumo</p><h1>32 casas na Rua Quinta dos Pereiras.</h1><div class="resumo">
    <div><p class="lead">Dois blocos iguais, de quatro pisos, com dezasseis casas cada um, T1 e T2, em betão pré-fabricado. Entregam-se chave na mão: acabamentos, equipamentos e uma plataforma que avisa a Câmara antes de o problema crescer. O primeiro bloco arrenda-se enquanto o segundo se constrói.</p>
    <dl class="razoes">
      <div><dt>O terreno.</dt><dd>2 158 m² numa rua que já existe, entre moradias, com a zona verde ao lado livre. Os blocos e o estacionamento cabem no terreno, dentro do PDM.</dd></div>
      <div><dt>Rápido e previsível.</dt><dd>A estrutura sai da fábrica e monta-se com grua: 6 a 8 meses de obra por bloco, com menos ruído, menos pó e menos surpresas na rua.</dd></div>
      <div><dt>Para todas as idades.</dt><dd>Elevador, entrada sem degraus, duche ao nível do pavimento e uma varanda em cada casa.</dd></div>
      <div><dt>Feito para durar e para rodar inquilinos.</dt><dd>Betão, alumínio natural e grés: limpa-se, repõe-se e entrega-se ao morador seguinte.</dd></div>
      <div><dt>Gerido desde o primeiro dia.</dt><dd>Sensores por cabo e um servidor no próprio edifício. A Câmara vê o estado de cada casa sem entrar nela, e a gestão está incluída.</dd></div>
    </dl>
    </div>
    <div class="numeros">
      <div><b>32</b><span>casas, em dois blocos iguais</span></div><div><b>18 + 14</b><span>T1 e T2, 66 e 87 m² brutos</span></div>
      <div><b>6 a 8</b><span>meses de obra por bloco</span></div><div><b>4</b><span>pisos, todos com elevador</span></div>
      <div><b>47</b><span>lugares de estacionamento, a fechar com a Câmara</span></div><div><b>1</b><span>bloco de cada vez: o primeiro arrenda-se enquanto o segundo se faz</span></div>
    </div></div>${pe(n)}</section>`;
}

const pe = n => `<footer class="pe"><span class="marca"><b>Poli</b><span>Living</span></span><span>Habitação acessível para Pombal · Câmara Municipal de Pombal · ${esc(DATA)}</span><span class="n">${n}</span></footer>`;

(async () => {
  const { chromium } = require('playwright'), b = await chromium.launch();
  const cap = await capturas(b);
  const lista = caps.filter(c => c.id !== 'capa');
  const capa = caps[0];
  const paginas = [];
  const nAnexos = paginasDe(ANEXOS), letras = 'ABCDEFGH';
  if (COMPACTO) {
    /* capa, folha em branco, índice (pedido do cliente de 27 dez 2026, 17h30), resumo e 11 páginas centradas no terreno; os anexos seguem-se sem folha de separação */
    const pg = { resumo: 4, terreno: 5, blocos: 6, casas: 7, equip: 10, prazo: 11, obra: 12, bairro: 13, preco: 14, anexos: 15 };
    /* capa: a imagem do terreno; com --imagem capa=<ficheiro> outra (pedido do cliente de 27 dez 2026, 17h40: "uma foto mais clara, de dia") */
    paginas.push(`<section class="folha capa"><div class="foto"><img src="${SUBST.capa ? img('capa') : img('terreno-2')}" alt=""></div><div class="baixo"><p class="marca"><b>Poli</b><span>Living</span></p><h1>${esc(capa.titulo)}</h1><p class="sub">Rua Quinta dos Pereiras: 32 casas em dois blocos, chave na mão.</p><div class="meta"><span>Apresentação à Câmara Municipal de Pombal</span><span>${esc(DATA)}</span></div></div></section>`);
    paginas.push('<section class="folha branca"></section>');
    let pa = pg.anexos; const anexosC = ANEXOS.map((f, i) => { const a = { letra: letras[i], nome: nomeAnexo(f), pagina: pa }; pa += nAnexos[i]; return a; });
    const seccoes = [
      ['Rua Quinta dos Pereiras', [['Resumo', pg.resumo], ['O terreno e a implantação', pg.terreno], ['As primeiras 16 casas em 6 a 8 meses de obra', pg.blocos]]],
      ['As casas', [['Um bloco, dezasseis casas', pg.casas], ['Sala e cozinha', pg.casas + 1], ['Quarto e casa de banho', pg.casas + 2]]],
      ['Para fechar', [['Plataforma e equipamentos incluídos', pg.equip], ['6 a 8 meses de obra', pg.prazo], ['Como se constrói', pg.obra], ['Do bloco ao bairro. Quem faz', pg.bairro], ['Chave na mão: o preço', pg.preco]]]];
    const coluna = g => `<h3>${esc(g[0])}</h3><ol>${g[1].map(([t, n]) => `<li><span>${esc(t)}</span><span>${n}</span></li>`).join('')}</ol>`;
    const anexosIdx = ANEXOS.length ? `<h3>Anexos, a partir da página ${pg.anexos}</h3><ol class="anexos">${anexosC.map(a => `<li><span>${a.letra}. ${esc(a.nome)}</span><span>${a.pagina}</span></li>`).join('')}</ol>` : '';
    paginas.push(`<section class="folha"><p class="grupo">Índice</p><h1>O que está neste dossiê.</h1><div class="indice"><div>${coluna(seccoes[0])}${coluna(seccoes[1])}</div><div>${coluna(seccoes[2])}${anexosIdx}</div></div>${pe(3)}</section>`);
    paginas.push(pagResumo(pg.resumo, pg));
    const sitio = porId['terreno-2-sitio'], impl = porId['terreno-2-implantacao'];
    paginas.push(pagDupla(pg.terreno, 'Rua Quinta dos Pereiras', 'O terreno e a implantação.', sitio.texto + ' ' + impl.texto, impl.nota, 'terreno-2-sitio', 'terreno-2-implantacao', cap));
    paginas.push(pagCapitulo(porId['terreno-2'], pg.blocos, cap));
    paginas.push(pagCapitulo(porId.plantas, pg.casas, cap).replace('</dl></div></div>', `</dl><p class="legenda">Plantas completas, implantação, corte e alçados no Anexo A, a partir da página ${pg.anexos}.</p></div></div>`));
    paginas.push(pagDupla(pg.casas + 1, 'As casas', 'Sala e cozinha.', porId.sala.texto + ' ' + porId.cozinha.texto, 'Acabamentos de referência. Mobiliário indicativo.', 'sala', 'cozinha', cap));
    paginas.push(pagDupla(pg.casas + 2, 'As casas', 'Quarto e casa de banho.', porId.quarto.texto + ' ' + porId.banho.texto, 'Acabamentos de referência. Mobiliário indicativo.', 'quarto', 'banho', cap, 'Materiais do exterior e do interior, com as fichas completas, no Anexo B.'));
    paginas.push(pagEquip(pg.equip, cap));
    paginas.push(pagCapitulo(porId.prazo, pg.prazo, cap));
    paginas.push(pagQuadro(pg.obra, 'A obra', 'Como se constrói.', 'As peças fazem-se em fábrica e montam-se com grua, do núcleo à cobertura. Paredes e lajes em betão pré-fabricado, fachada Baupanel, alumínio natural e vidro duplo.', ['terreno', 'nucleo', 'paredes', 'lajes', 'fachada', 'varandas', 'cobertura', 'corte'], 'Sequência de montagem ilustrativa. Composição das camadas a confirmar com as especialidades.'));
    paginas.push(pagDupla(pg.bairro, 'Para fechar', 'Do bloco ao bairro. Quem faz.', porId.bairro.texto, porId.bairro.nota, 'bairro', 'parceiros', cap));
    paginas.push(pagCapitulo(preco, pg.preco, cap));
  } else {
  paginas.push(`<section class="folha capa"><div class="foto"><img src="${img('capa')}" alt=""></div><div class="baixo"><p class="marca"><b>Poli</b><span>Living</span></p><h1>${esc(capa.titulo)}</h1><p class="sub">${esc(capa.texto)}</p><div class="meta"><span>Apresentação à Câmara Municipal de Pombal</span><span>${esc(DATA)}</span></div></div></section>`);
  /* resumo na página 2, índice na 3, capítulos a partir da 4 */
  let n = 4; const pag = {}; for (const c of lista) pag[c.id] = n++;
  const t2 = caps.find(c => c.id === 'terreno-2'), impl = caps.find(c => c.id === 'terreno-2-implantacao');
  paginas.push(`<section class="folha"><p class="grupo">Resumo</p><h1>Dezasseis casas por bloco, chave na mão.</h1><div class="resumo">
    <div><p class="lead">Um edifício de dezasseis casas, T1 e T2, em betão pré-fabricado, entregue chave na mão: acabamentos, equipamentos e uma plataforma que avisa a Câmara antes de o problema crescer.</p>
    <dl class="razoes">
      <div><dt>Rápido e previsível.</dt><dd>A estrutura sai da fábrica e monta-se com grua. A obra na rua dura 6 a 8 meses por bloco, com menos ruído, menos pó e menos surpresas.</dd></div>
      <div><dt>Feito para durar e para rodar inquilinos.</dt><dd>Betão, alumínio natural e grés em toda a casa: limpa-se, repõe-se e entrega-se ao morador seguinte.</dd></div>
      <div><dt>Para todas as idades.</dt><dd>Elevador, entrada sem degraus, duche ao nível do pavimento e uma varanda em cada casa.</dd></div>
      <div><dt>Gerido desde o primeiro dia.</dt><dd>Sensores por cabo e um servidor no próprio edifício. A Câmara vê o estado de cada casa sem entrar nela, e a gestão está incluída.</dd></div>
      <div><dt>Cresce com a procura.</dt><dd>O bloco repete-se lado a lado. Na Rua Quinta dos Pereiras cabem dois: 32 casas, entregues por fases.</dd></div>
    </dl>
    <p class="nota">O preço chave na mão está na página ${pag.preco}. Plantas, acabamentos e equipamentos, nos anexos.</p></div>
    <div class="numeros">
      <div><b>16</b><span>casas por bloco</span></div><div><b>9 + 7</b><span>T1 e T2, 66 e 87 m² brutos</span></div>
      <div><b>6 a 8</b><span>meses de obra por bloco</span></div><div><b>4</b><span>pisos, todos com elevador</span></div>
      <div><b>32</b><span>casas na Rua Quinta dos Pereiras</span></div><div><b>2</b><span>blocos, um de cada vez</span></div>
    </div></div>${pe(2)}</section>`);
  const porGrupo = grupos.map((g, i) => `<h3>${esc(g)}</h3><ol>` + lista.filter(c => c.grupo === i).map(c => `<li><span>${esc(c.indice || c.titulo)}</span><span>${pag[c.id]}</span></li>`).join('') + '</ol>');
  const meio = Math.ceil(porGrupo.length / 2);
  /* anexos: no mesmo documento, a seguir a uma folha de separação (página n), ou à parte */
  let pa = n + 1; const anexos = ANEXOS.map((f, i) => { const a = { letra: letras[i], nome: nomeAnexo(f), folhas: nAnexos[i], pagina: pa }; pa += nAnexos[i]; return a; });
  const listaAnexos = ANEXOS.length ? `<h3>Anexos, a partir da página ${n}</h3><ol class="anexos">` + anexos.map(a => `<li><span>${a.letra}. ${esc(a.nome)}</span><span>${a.pagina}</span></li>`).join('') + '</ol>'
    : `<h3>Anexos, em A3, no segundo PDF</h3><ol class="anexos"><li><span>A. Plantas: pisos, casas tipo, implantação, corte e alçados</span><span>7 folhas</span></li><li><span>B. Acabamentos</span><span>5 folhas</span></li><li><span>C. Equipamentos</span><span>3 folhas</span></li></ol>`;
  paginas.push(`<section class="folha"><p class="grupo">Índice</p><h1>O que está neste dossiê.</h1><div class="indice"><div>${porGrupo.slice(0, meio).join('')}</div><div>${porGrupo.slice(meio).join('')}${listaAnexos}</div></div>${pe(3)}</section>`);
  for (const c of lista) paginas.push(pagCapitulo(c, pag[c.id], cap));
  if (ANEXOS.length) paginas.push(`<section class="folha"><p class="grupo">Anexos</p><h1>Plantas, acabamentos e equipamentos.</h1><div class="indice" style="grid-template-columns:1fr"><div><ol class="anexos grande">${anexos.map(a => `<li><span>${a.letra}. ${esc(a.nome)}</span><span>${a.folhas} folhas, página ${a.pagina}</span></li>`).join('')}</ol><p class="nota" style="margin-top:6mm;max-width:190mm">Folhas desenhadas em A3 ao baixo, aqui reduzidas a A4 (71 %). As escalas escritas no cartucho valem para impressão em A3; a barra de escala desenhada mantém-se certa em qualquer formato.</p></div></div>${pe(n)}</section>`);
  }
  if (A.includes('--so-capa')) paginas.length = 1;
  const html = `<!DOCTYPE html><html lang="pt"><head><meta charset="utf-8"><title>PoliLiving, habitação acessível para Pombal</title><style>${letra}${CSS}</style></head><body>${paginas.join('')}</body></html>`;
  const p = await b.newPage(); await p.setContent(html, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  /* nada pode sair da folha nem passar por cima do rodapé */
  const mal = await p.evaluate(() => [...document.querySelectorAll('.folha')].flatMap((f, k) => { const q = f.getBoundingClientRect(), r = f.querySelector('.pe'), lim = r ? r.getBoundingClientRect().top - 4 : q.bottom;
    return [...f.querySelectorAll('.texto > *, .texto dl div, .indice li, .valor, .resumo dl div, .resumo .nota, .resumo .conteudo, .numeros div, .dupla dl div, .dupla .nota, .dupla .pe-nota, .quadro > div, .equip dl div, .equip .nota')].filter(e => e.getBoundingClientRect().bottom > lim).map(e => `página ${k + 1}: "${e.textContent.trim().slice(0, 40)}" passa do rodapé`); }));
  if (mal.length) { console.error(mal.join('\n')); if (!process.env.DOSSIE_FORCA) { await b.close(); process.exit(1); } }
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
