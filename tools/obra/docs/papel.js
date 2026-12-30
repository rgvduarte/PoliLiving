/* O papel A4 ao alto dos documentos técnicos PoliLiving: capa, cabeçalho com a marca, texto corrido em secções que nunca se partem
   entre páginas (break-inside: avoid), quadros e numeração de página no rodapé. Design system: Aileron 400/600/700, tinta #141414,
   laranja #cd500e, sem sombras, sem gradientes, raio 0. Sem travessões nos textos. */
'use strict';
const fs = require('fs'), path = require('path');
const RAIZ = path.resolve(__dirname, '../../..'), FONTES = path.join(RAIZ, 'docs/fonts');
const letra = [400, 600, 700].map(w => `@font-face{font-family:"Aileron";font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(FONTES, `Aileron-${w}.woff2`)).toString('base64')}) format("woff2")}`).join('\n');
const MARCA_SVG = encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect x="0" y="22" width="78" height="78" fill="#cd500e"/><rect x="26" y="4" width="70" height="70" fill="none" stroke="#141414" stroke-width="8"/></svg>');

const CSS = `
@page{size:210mm 297mm;margin:22mm 18mm 20mm}
*{box-sizing:border-box;margin:0;padding:0}
:root{--surface:#fff;--concrete-100:#f1efeb;--concrete-300:#d8d5cf;--concrete-600:#8e8a84;--ink:#141414;--steel:#4c4b4b;--muted:#6a6866;--orange:#cd500e;--line:rgba(20,20,20,.12)}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{background:var(--surface);color:var(--steel);font-family:"Aileron";font-size:3.1mm;line-height:1.45;font-variant-numeric:tabular-nums lining-nums}
.marca{color:var(--ink);font-size:6mm;line-height:1;letter-spacing:-.01em;white-space:nowrap}
.marca::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;background:url("data:image/svg+xml,${MARCA_SVG}") no-repeat center/contain}
.marca b{font-weight:700}.marca span{font-weight:400}
/* capa */
.capa{height:255mm;display:flex;flex-direction:column;break-after:page}
.capa .marca{font-size:9mm}
.capa .tipo{margin-top:34mm;color:var(--muted);font-size:3.4mm;text-transform:uppercase;letter-spacing:.08em}
.capa h1{margin-top:4mm;color:var(--ink);font-size:13mm;font-weight:600;line-height:1.05;letter-spacing:-.025em;max-width:150mm}
.capa .sub{margin-top:5mm;color:var(--steel);font-size:4.4mm;line-height:1.35;max-width:150mm}
.capa .foto{margin-top:12mm;width:174mm;height:98mm;overflow:hidden;background:var(--concrete-100)}
.capa .foto img{width:100%;height:100%;object-fit:cover;display:block}
.capa dl{margin-top:auto;display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;border-top:.25mm solid var(--ink);padding-top:3mm}
.capa dt{color:var(--muted);font-size:2.7mm}.capa dd{color:var(--ink);font-size:3.2mm;margin-top:.6mm}
.capa .aviso{margin-top:5mm;color:var(--muted);font-size:2.8mm;line-height:1.4}
/* corpo */
h2.cap{margin-top:0;padding-top:2mm;break-inside:avoid;color:var(--ink);font-size:7.2mm;font-weight:600;line-height:1.1;letter-spacing:-.02em;break-after:avoid}
h2.cap small{display:block;margin-bottom:2mm;color:var(--orange);font-size:3mm;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.pag{break-before:page}
section{break-inside:avoid;margin-top:6mm}
section h3{color:var(--ink);font-size:3.6mm;font-weight:600;padding-bottom:1.2mm;border-bottom:.25mm solid var(--ink);margin-bottom:2mm;break-after:avoid}
section h3 i{font-style:normal;color:var(--muted);font-weight:400;margin-right:2mm}
p{margin-top:1.6mm}
p.lead{color:var(--ink);font-size:4mm;line-height:1.4;max-width:160mm;margin-top:4mm}
ul,ol{margin:1.6mm 0 0 5mm}li{margin-top:.8mm}
table{width:100%;border-collapse:collapse;color:var(--ink);font-size:2.9mm;margin-top:2mm;break-inside:avoid}
th{text-align:left;color:var(--muted);font-weight:400;font-size:2.7mm;padding:1.2mm 2mm 1.2mm 0;border-bottom:.25mm solid var(--ink);vertical-align:bottom}
td{padding:1.3mm 2mm 1.3mm 0;border-bottom:.15mm solid var(--line);vertical-align:top;line-height:1.3}
td.n,th.n{text-align:right;white-space:nowrap;padding-right:0;padding-left:2mm}
tr.total td{font-weight:700;border-bottom-color:var(--ink)}
tr.grupo td{padding-top:3.5mm;color:var(--ink);font-weight:600;border-bottom:.2mm solid var(--ink)}
.nota{margin-top:2mm;color:var(--muted);font-size:2.7mm;line-height:1.4}
.caixa{margin-top:3mm;padding:3mm 4mm;background:var(--concrete-100);color:var(--ink);break-inside:avoid}
.caixa b{font-weight:600}
.duas{columns:2;column-gap:8mm}.duas section{margin-top:0;margin-bottom:5mm}
dl.ficha{display:grid;grid-template-columns:48mm 1fr;gap:0;margin-top:2mm}
dl.ficha dt{color:var(--muted);padding:1.3mm 0;border-bottom:.15mm solid var(--line)}dl.ficha dd{color:var(--ink);padding:1.3mm 0;border-bottom:.15mm solid var(--line)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;margin-top:4mm}
.kpis div{border-top:.25mm solid var(--ink);padding-top:2mm}
.kpis b{display:block;color:var(--ink);font-size:8mm;font-weight:600;line-height:1;letter-spacing:-.03em}
.kpis span{display:block;margin-top:1.2mm;color:var(--muted);font-size:2.7mm;line-height:1.3}
/* etiqueta da classe energética */
.etiqueta{display:grid;grid-template-columns:1fr 1fr;gap:8mm;margin-top:4mm;break-inside:avoid}
.escala{list-style:none;margin:0}
.escala li{display:flex;align-items:center;gap:3mm;margin-top:1.2mm}
.escala i{display:block;height:6.2mm;line-height:6.2mm;padding-left:2.5mm;color:#fff;font-style:normal;font-weight:700;font-size:3.2mm;clip-path:polygon(0 0,calc(100% - 3.1mm) 0,100% 50%,calc(100% - 3.1mm) 100%,0 100%)}
.escala li.ativa i{outline:.5mm solid var(--ink);outline-offset:.5mm}
.escala span{color:var(--muted);font-size:2.7mm}
.escala li.ativa span{color:var(--ink);font-weight:600}
.resultado{border-top:.25mm solid var(--ink);padding-top:3mm}
.resultado b.classe{display:block;color:var(--ink);font-size:22mm;font-weight:700;line-height:1;letter-spacing:-.04em}
.resultado p{margin-top:2mm}
.assina{margin-top:8mm;padding-top:3mm;border-top:.25mm solid var(--ink);color:var(--muted);font-size:2.8mm;break-inside:avoid}
`;
const CORES = { 'A+': '#009640', A: '#52ae32', B: '#c8d400', 'B-': '#ffed00', C: '#fbba00', D: '#ec6608', E: '#e30613', F: '#9d0a0e' };

function documento({ titulo, tipo, sub, capaImg, campos, aviso, corpo, lang = 'pt-PT' }) {
  const img = capaImg && fs.existsSync(capaImg) ? `<div class="foto"><img src="data:image/webp;base64,${fs.readFileSync(capaImg).toString('base64')}" alt=""></div>` : '';
  const dl = campos ? `<dl>${campos.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>` : '';
  const capa = `<div class="capa"><p class="marca"><b>Poli</b><span>Living</span></p><p class="tipo">${tipo}</p><h1>${titulo}</h1><p class="sub">${sub}</p>${img}${dl}${aviso ? `<p class="aviso">${aviso}</p>` : ''}</div>`;
  return `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><title>${titulo}</title><style>${letra}\n${CSS}</style></head><body>${capa}${corpo}</body></html>`;
}
async function pdf(html, alvo, { rodape = 'PoliLiving' } = {}) {
  const { chromium } = require('playwright');
  const b = await chromium.launch(), p = await b.newPage();
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  fs.mkdirSync(path.dirname(alvo), { recursive: true });
  await p.pdf({ path: alvo, format: 'A4', printBackground: true, preferCSSPageSize: true, tagged: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: `<div style="width:100%;margin:0 18mm;display:flex;justify-content:space-between;font-family:Helvetica,Arial,sans-serif;font-size:7.5pt;color:#6a6866"><span>${rodape}</span><span><span class="pageNumber"></span> de <span class="totalPages"></span></span></div>` });
  await b.close();
  const n = (fs.readFileSync(alvo, 'latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
  return n;
}
const verificar = s => { s = s.replace(/<style>[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' '); const m = /[\u2013\u2014]|--|Vigobloco|Ballpanel|Valpanel/.exec(s); if (m) throw new Error('Carácter ou palavra fora das regras: ' + m[0]); };
const f0 = v => Math.round(v).toLocaleString('pt-PT').replace(/\u00a0/g, ' ');
const f1 = v => v.toLocaleString('pt-PT', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const f2 = v => v.toLocaleString('pt-PT', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
module.exports = { documento, pdf, verificar, CSS, CORES, f0, f1, f2, RAIZ };
