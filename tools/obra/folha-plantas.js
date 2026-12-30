/* A folha de desenho PoliLiving em A3 ao baixo: o desenho à esquerda e o cartucho à direita. Usada por gerar-plantas.js.
   Medidas em milímetros. O desenho sai à escala certa quando se imprime em A3 sem ajustar à página.
   Cada folha traz o desenho em metros (svg), os rótulos e as cotas em coordenadas do desenho (x para a direita, z para baixo), o quadro e as
   notas do cartucho. As folhas de implantação, corte e alçados (folhas-obra.js) usam os mesmos ganchos, com z = -altura nos cortes e alçados,
   e podem trazer legenda própria, régua própria (regua: passo e segmentos) e um desenho extra em milímetros (extra). */
'use strict';
const fs = require('fs'), path = require('path');
const CART = 76, CORPO = 420 - CART, ALTO = 297;

const CSS = `
@page{size:420mm 297mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--surface:#fff;--concrete-100:#f1efeb;--concrete-300:#d8d5cf;--concrete-600:#8e8a84;--ink:#141414;--steel:#4c4b4b;--muted:#6a6866;--orange:#cd500e;--line:rgba(20,20,20,.12)}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{background:var(--surface);color:var(--steel);font-family:"Aileron";font-size:2.9mm;line-height:1.4;font-variant-numeric:tabular-nums lining-nums}
.folha{position:relative;width:420mm;height:297mm;overflow:hidden;break-after:page;break-inside:avoid;background:var(--surface)}
.folha:last-child{break-after:auto}
.desenho{position:absolute;left:0;top:0;width:${CORPO}mm;height:297mm}
.titulo{position:absolute;left:16mm;top:14mm}
h1{color:var(--ink);font-size:12mm;font-weight:600;line-height:1;letter-spacing:-.025em}
.resumo{margin-top:2.6mm;font-size:4.6mm;line-height:1.3}
.corpo{position:absolute;left:0;top:0;width:${CORPO}mm;height:297mm}
.cart{position:absolute;right:0;top:0;width:${CART}mm;height:297mm;display:flex;flex-direction:column;padding:14mm 10mm 12mm;border-left:.2mm solid var(--line);background:var(--concrete-100)}
.marca{color:var(--ink);font-size:7.2mm;line-height:1;letter-spacing:-.01em;white-space:nowrap}
.marca::before{content:"";display:inline-block;width:.66em;height:.66em;margin-right:.4em;vertical-align:baseline;background:url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22%3E%3Crect x=%220%22 y=%2222%22 width=%2278%22 height=%2278%22 fill=%22%23cd500e%22/%3E%3Cpath fill=%22%23141414%22 fill-rule=%22evenodd%22 d=%22M22 0h78v78H22zM30 8v62h62V8z%22/%3E%3C/svg%3E") no-repeat center/contain}
.marca b{font-weight:700}
.marca span{font-weight:400}
.numero{display:flex;align-items:baseline;gap:2mm;margin-top:10mm;color:var(--muted);font-size:3.2mm}
.numero b{color:var(--ink);font-size:16mm;font-weight:600;line-height:.8;letter-spacing:-.03em}
h2{margin-top:8mm;padding-bottom:1.6mm;border-bottom:.25mm solid var(--ink);color:var(--muted);font-size:2.7mm;font-weight:400;line-height:1.3}
table{width:100%;border-collapse:collapse;color:var(--ink);font-size:3.1mm}
td{padding:1.45mm 0;border-bottom:.15mm solid var(--line);line-height:1.25;vertical-align:baseline}
td:last-child{padding-left:3mm;text-align:right;white-space:nowrap}
.total td{font-weight:700;border-bottom-color:var(--ink)}
sup{font-size:.62em;line-height:0;vertical-align:.5em}
.legenda{display:grid;grid-template-columns:9mm 1fr;align-items:center;gap:1.5mm 3mm;margin-top:2.4mm;font-size:2.8mm;line-height:1.25}
.legenda svg{display:block;width:9mm;height:4mm;overflow:visible}
.notas{margin-top:3mm;font-size:2.8mm;line-height:1.4}
.notas p+p{margin-top:1mm}
.onde{position:absolute;right:16mm;bottom:16.4mm;width:30mm;font-size:2.7mm;line-height:1.3}
.onde svg{display:block;width:100%;margin-top:2mm}
.campos{margin-top:auto;border-top:.25mm solid var(--ink)}
.campos div{display:flex;gap:3mm;padding:1.5mm 0;border-bottom:.15mm solid var(--line);line-height:1.3}
.campos dt{width:17mm;flex:none;color:var(--muted);font-size:2.7mm;line-height:1.48}
.campos dd{color:var(--ink);font-size:3.1mm}
.fecho{margin-top:4mm;color:var(--ink);font-size:2.8mm;font-weight:600;line-height:1.4}
/* Traço: em milímetros na folha. --e desfaz a escala do desenho */
.vp path{fill:none;stroke:none;stroke-linejoin:miter;stroke-width:calc(var(--t,.13) * var(--e) * 1px)}
.vp .vp-chao{fill:var(--surface)}
.vp .vp-varanda,.vp .vp-comum{fill:var(--concrete-100)}
.vp .vp-exterior{fill:var(--concrete-300);stroke:var(--steel);--t:.13}
.vp .vp-estrutura{fill:var(--ink)}
.vp .vp-leve{fill:var(--concrete-600);stroke:var(--ink);--t:.2}
.vp .vp-junta{stroke:var(--surface);--t:.25}
.vp .vp-caixilho{fill:var(--surface);stroke:var(--ink);--t:.18}
.vp .vp-porta{fill:var(--surface);stroke:var(--ink);--t:.18}
.vp .vp-arco{stroke:var(--steel);--t:.1}
.vp .vp-fino{stroke:var(--steel);--t:.13}
.vp .vp-tracejado{stroke:var(--steel);--t:.13;stroke-dasharray:calc(1px * var(--e)) calc(.8px * var(--e))}
.vp .vp-peca{fill:var(--surface);stroke:var(--steel);--t:.13}
.vp .vp-vazio,.vp .vp-rotacao{stroke:var(--concrete-600);--t:.13;stroke-dasharray:calc(.9px * var(--e)) calc(.7px * var(--e))}
.vp .vp-vazio{stroke:var(--steel)}
.vp .vp-movel{fill:var(--surface);stroke:var(--concrete-600);--t:.13}
.vp .vp-varanda~g .vp-movel{fill:var(--surface)}
.vp .vp-rede{fill:var(--concrete-600)}
.vp .vp-poste,.vp .vp-acesso{fill:var(--ink)}
.vp .vp-entrada{fill:var(--orange)}
.sem-moveis .vp-mobilia{display:none}
/* Implantação (folha 05): o traço de atelier do estudo do terreno, em milímetros na folha */
.vp .vp-nivel{stroke:#e6e4df;--t:.12}
.vp .vp-berma{stroke:#b9b6b0;--t:.16}
.vp .vp-casa{fill:#e9e7e2}
.vp .vp-arvore{stroke:#d3cfc7;--t:.14}
.vp .vp-verde{fill:url(#trama-verde)}
.vp .vp-verde-borda{stroke:#b9c8ab;--t:.16}
.vp .vp-terreno{stroke:var(--orange);--t:.3;stroke-dasharray:calc(1.8px * var(--e)) calc(.9px * var(--e))}
.vp .vp-bloco{fill:var(--ink);stroke:var(--surface);--t:.3}
.vp .vp-lugar{fill:#f6dccd;stroke:var(--orange);--t:.14}
.vp .vp-linha-at{stroke:#8a8780;--t:.2;stroke-dasharray:calc(1.6px * var(--e)) calc(1.1px * var(--e))}
.vp .vp-linha-mt{stroke:#8a8780;--t:.16;stroke-dasharray:calc(.55px * var(--e)) calc(1.1px * var(--e))}
/* Corte e alçados (folhas 06 e 07) */
.vp .vp-terra{stroke:var(--ink);--t:.3}
.vp .vp-contorno{fill:var(--surface);stroke:var(--ink);--t:.18}
.vp .vp-painel{fill:var(--concrete-600)}
.vp .vp-malha{fill:var(--concrete-300)}
.vp .vp-vidro{fill:var(--concrete-100);stroke:var(--ink);--t:.18}
.letra .ctx{fill:#8a8780;letter-spacing:.16em;text-transform:uppercase}
.letra text{fill:var(--ink);text-anchor:middle;font-family:"Aileron"}
.letra .casa1{font-size:9mm}
.cotas path{fill:none;stroke:var(--steel);stroke-width:.13}
.cotas .risco{stroke:var(--ink);stroke-width:.3}
`;

/* m² com o 2 levantado: a letra da marca não tem esse carácter */
const M2 = 'm<sup>2</sup>';
const m2 = t => `<tspan>${t} m</tspan><tspan class="alto" dy="-.38em" font-size="62%">2</tspan>`;
const f2 = v => String(Math.round(v * 100) / 100);

module.exports = ({ folhas, nota, projeto, local, data, fontes, chave }) => {
  const letra = [400, 600, 700].map(w => `@font-face{font-family:"Aileron";font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(fontes, `Aileron-${w}.woff2`)).toString('base64')}) format("woff2")}`).join('\n');
  const paginas = folhas.map(f => {
    const mm = 1000 / f.escala, tipo = !!f.casa, [x0, z0, x1, z1] = f.caixa;
    /* O desenho fica ao centro do corpo, abaixo do título */
    const cx = CORPO / 2 + 2, cy = (tipo ? 158 : 160);
    const X = x => cx + (x - (x0 + x1) / 2) * mm, Z = z => cy + (z - (z0 + z1) / 2) * mm;
    /* cor: nome de uma variável do design system (steel) ou uma cor direta (#fff) */
    const T = (x, y, t, s, w = 400, cor) => `<text x="${f2(x)}" y="${f2(y)}" font-size="${s}" font-weight="${w}"${cor ? ` style="fill:${cor[0] === '#' ? cor : `var(--${cor})`}"` : ''}>${t}</text>`;
    const rotulo = r => {
      const x = X(tipo || r.x2 == null ? r.x : r.x2), y = Z(tipo || r.z2 == null ? r.z : r.z2);
      if (r.k === 'casa') return T(x, y - 1.2, r.l[0], 11, 600) + `<text x="${f2(x)}" y="${f2(y + 5.6)}" font-size="4.6">${m2(r.a)}</text>`;
      const s = r.s || (tipo ? 3.1 : r.k === 'mini' || r.k === 'duche' ? 1.9 : r.k === 'lado' ? 2.9 : r.k === 'ctx' ? 2.2 : 2.3), e = 1.22, forte = r.k === 'div' || r.k === 'duche';
      /* No piso inteiro as áreas de cada divisão ficam para as folhas das casas. Uma linha pode trazer o peso: ['Bloco 1', 600] */
      const linhas = r.l.map(t => Array.isArray(t) ? t : [t, forte ? 600 : 400]).concat(r.a && tipo ? [[m2(r.a), 400]] : []);
      const alto = linhas.length * s * e, b = y - alto / 2 + s * .93;
      const estilo = r.anc ? `text-anchor:${r.anc};` : '';
      const g = linhas.map(([t, w], i) => T(x, b + i * s * e, t, s, w, r.cor || (w === 400 ? 'steel' : ''))).join('');
      const h = (r.k === 'ctx' || estilo) ? `<g${r.k === 'ctx' ? ' class="ctx"' : ''}${estilo ? ` style="${estilo}"` : ''}>${g}</g>` : g;
      return r.r ? `<g transform="rotate(${r.r} ${f2(x)} ${f2(y)})">${h}</g>` : h;
    };
    const cotas = f.cotas.map(c => {
      const ax = X(c.a[0]), ay = Z(c.a[1]), bx = X(c.b[0]), by = Z(c.b[1]), h = Math.abs(ay - by) < .01, k = 1.1, s = tipo ? 2.7 : 2.6;
      const r = (x, y) => `<path class="risco" d="M${f2(x - k * .7)} ${f2(y + k * .7)}L${f2(x + k * .7)} ${f2(y - k * .7)}"/>`;
      const tx = (ax + bx) / 2, ty = (ay + by) / 2;
      const linha = h ? `M${f2(ax - 1)} ${f2(ay)}H${f2(bx + 1)}M${f2(ax)} ${f2(ay - 1.6)}v3.2M${f2(bx)} ${f2(ay - 1.6)}v3.2` : `M${f2(ax)} ${f2(ay - 1)}V${f2(by + 1)}M${f2(ax - 1.6)} ${f2(ay)}h3.2M${f2(ax - 1.6)} ${f2(by)}h3.2`;
      return `<path d="${linha}"/>${r(ax, ay)}${r(bx, by)}` + (h ? T(tx, ty - 1.3, c.t, s) : `<g transform="rotate(-90 ${f2(tx)} ${f2(ty)})">${T(tx, ty - 1.3, c.t, s)}</g>`);
    }).join('');
    /* Escala gráfica */
    const metros = f.regua ? f.regua.segmentos : tipo ? 3 : 5, passo = f.regua ? f.regua.passo : 1, seg = passo * mm, bx = 16, by = 279;
    let regua = '';
    for (let i = 0; i < metros; i++) regua += `<rect x="${f2(bx + i * seg)}" y="${by}" width="${f2(seg)}" height="1.6" fill="${i % 2 ? '#fff' : '#141414'}" stroke="#141414" stroke-width=".15"/>`;
    for (let i = 0; i <= metros; i++) regua += T(bx + i * seg, by - 1.8, i === metros ? `${i * passo} m` : i * passo, 2.7, 400, 'steel');
    /* Cada linha do quadro: [nome, valor, unidade]; sem unidade são metros quadrados, '' é sem unidade */
    const linha = (q, c) => `<tr${c ? ` class="${c}"` : ''}><td>${q[0]}</td><td>${q[1]}${q[2] === '' ? '' : ' ' + (q[2] || M2)}</td></tr>`, q = f.quadro;
    const leg = (s, t) => `<svg viewBox="0 0 9 4" aria-hidden="true">${s}</svg><span>${t}</span>`;
    const legenda = f.legenda ? f.legenda.map(l => leg(l[0], l[1])).join('') : leg('<rect width="9" height="4" fill="#141414"/>', 'Betão pré-fabricado') + leg('<rect x=".1" y=".1" width="8.8" height="3.8" fill="#8e8a84" stroke="#141414" stroke-width=".2"/>', 'Fachada e paredes interiores') +
      leg('<rect y="1.7" width="9" height=".45" fill="#8e8a84"/><rect x="1.4" y="1.15" width=".8" height=".8" fill="#141414"/><rect x="6.8" y="1.15" width=".8" height=".8" fill="#141414"/>', 'Rede e postes de alumínio') +
      (tipo ? leg('<rect x=".2" y=".2" width="8.6" height="3.6" fill="#fff" stroke="#8e8a84" stroke-width=".15"/>', 'Mobiliário indicativo') : '') +
      leg('<rect x=".2" y=".2" width="8.6" height="3.6" fill="none" stroke="#4c4b4b" stroke-width=".15" stroke-dasharray=".9 .7"/>', 'Espaço livre para eletrodoméstico') +
      leg('<circle cx="4.5" cy="2" r="1.9" fill="none" stroke="#8e8a84" stroke-width=".15" stroke-dasharray=".7 .5"/>', 'Círculo de rotação de 1,50 m') +
      (f.id === 'pisos-1-a-3' ? '' : leg('<path d="M3 .3L6.4 2L3 3.7Z" fill="#cd500e"/>', tipo ? 'Entrada da casa' : 'Entrada do edifício'));
    const mapa = !tipo ? '' : `<div class="onde">Nos pisos 1 a 3<svg viewBox="-9.9 -8.9 19.8 17.8" aria-hidden="true"><path d="M-9.8 -8.8H9.8V8.8H-9.8Z" fill="#fff" stroke="#141414" stroke-width=".18"/>${chave.map(c => `<path d="${c.d}" fill="${c.id === f.casa ? '#141414' : c.tipo === f.titulo ? '#8e8a84' : '#fff'}" stroke="#141414" stroke-width=".12"/>`).join('')}</svg></div>`;
    const campo = (k, v) => `<div><dt>${k}</dt><dd>${v}</dd></div>`;
    return `<section class="folha${tipo ? '' : ' sem-moveis'}">
<div class="titulo"><h1>${f.titulo}</h1><p class="resumo">${f.resumo}</p></div>
<svg class="desenho" viewBox="0 0 ${CORPO} ${ALTO}" role="img" aria-label="${f.desenho}, à escala 1:${f.escala}"><g class="vp" style="--e:${1 / mm}" transform="translate(${f2(X(0))} ${f2(Z(0))}) scale(${mm})">${f.svg}</g><g class="letra">${f.rotulos.map(rotulo).join('')}</g><g class="letra cotas">${cotas}${regua}</g>${f.extra ? f.extra({ X, Z, T, mm, f2 }) : ''}</svg>
${mapa && `<div class="corpo">${mapa}</div>`}
<aside class="cart">
<p class="marca"><b>Poli</b><span>Living</span></p>
<p class="numero"><b>${f.n}</b> de 0${folhas.length}</p>
<h2>${q.titulo}</h2><table>${q.linhas.map(l => linha(l)).join('')}${q.total ? linha(q.total, 'total') + (q.varanda ? linha(q.varanda) : '') + (q.bruta ? linha(q.bruta) : '') : ''}</table>
<h2>Legenda</h2><div class="legenda">${legenda}</div>
<div class="notas">${f.notas.concat('Cotas em metros, a confirmar no projeto de execução.').map(t => `<p>${t}</p>`).join('')}</div>
<dl class="campos">${campo('Projeto', projeto)}${local ? campo('Local', local) : ''}${campo('Desenho', f.desenho)}${campo('Escala', `1:${f.escala} em A3`)}${campo('Data', data)}</dl>
<p class="fecho">${nota}</p>
</aside>
</section>`;
  }).join('\n');
  return `<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>PoliLiving. Plantas</title><style>${letra}\n${CSS}</style></head><body>${paginas}</body></html>`;
};

/* O mesmo papel serve as folhas de acabamentos (gerar-acabamentos.js) */
module.exports.CSS = CSS;
module.exports.CORPO = CORPO;
