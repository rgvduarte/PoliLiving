/* Mapa de quantidades em PDF (A4) e em JSON para o Excel. Sem preços: colunas em branco para o concorrente.
     node tools/obra/docs/gerar-mapa.js   escreve trabalho/documentos/PoliLiving-mapa-de-quantidades.pdf e .json */
'use strict';
const path = require('path'), fs = require('fs');
const E = require('./edificio.js'), Q = require('./quantidades.js'), P = require('./papel.js');
const { f0, f1 } = P, esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const DATA = '30 de dezembro de 2026';
const q = v => Number.isInteger(v) ? f0(v) : f1(v);
const quadro = c => `<table class="mapa"><colgroup><col style="width:12mm"><col><col style="width:9mm"><col style="width:16mm"><col style="width:20mm"><col style="width:22mm"></colgroup>
<tr><th>Art.</th><th>Designação</th><th>Un.</th><th class="n">Quantidade</th><th class="n">Preço unitário</th><th class="n">Total</th></tr>
${c.itens.map((i, k) => `${k === c.itens.length - 1 ? '<tbody class="fim">' : '<tbody>'}<tr class="${i.alternativa ? 'alt' : ''}"><td>${i.n}</td><td>${esc(i.desc)}</td><td>${i.um}</td><td class="n">${q(i.q)}</td><td class="n"></td><td class="n"></td></tr>${k === c.itens.length - 1 ? `<tr class="total"><td></td><td>Total do capítulo ${c.n}</td><td></td><td></td><td></td><td class="n"></td></tr></tbody>` : '</tbody>'}`).join('')}</table>`;
const resumo = `<section><h3>Resumo dos capítulos</h3><table><colgroup><col style="width:12mm"><col><col style="width:26mm"><col style="width:30mm"></colgroup><tr><th>Cap.</th><th>Designação</th><th class="n">Artigos</th><th class="n">Total</th></tr>
${Q.capitulos.map(c => `<tr><td>${c.n}</td><td>${esc(c.nome)}</td><td class="n">${c.itens.length}</td><td class="n"></td></tr>`).join('')}
<tr class="total"><td></td><td>Total do edifício, sem IVA</td><td class="n">${Q.totais.itens}</td><td class="n"></td></tr></table></section>`;
const corpo = `
<h2 class="cap"><small>Mapa de quantidades</small>Um edifício, dezasseis habitações</h2>
<p class="lead">Medições sobre a geometria do projeto: piso 0 e três pisos, ${E.contagens.T1} T1 e ${E.contagens.T2} T2, ${f1(E.areas.ApTotal)} m² de área útil e ${f1(E.areas.brutaTotal)} m² de área bruta. Só o edifício e a sua rampa de acesso. Preços a preencher pelo concorrente, sem IVA.</p>
<section><h3>Condições de medição</h3><ul>
<li>Fundações superficiais com escavação máxima de 0,70 m, em terreno com capacidade para fundações superficiais. Infraestruturas à porta do lote. Sem ramais, taxas, licenças, arruamentos, passeio nem estacionamento.</li>
<li>Os artigos marcados como alternativa (variante B: fachada em betão pré-fabricado de 20 cm com isolamento pelo interior) não somam ao total; apresentam-se para preço comparativo.</li>
<li>Quantidades de painéis, lajes, revestimentos e pinturas medidas em projeção, sem desperdícios: o preço unitário inclui cortes, sobras, remates, andaimes e meios de elevação.</li>
<li>Equipamentos como na folha de equipamentos de dezembro de 2026. As máquinas de lavar loiça e roupa são da linha Candy, Hisense ou Jocel, a definir; os outros aparelhos não têm marca definida.</li>
<li>vg: valor global. As divisórias interiores e a aparelhagem elétrica são estimativas a partir das plantas; o projeto de execução fixa-as.</li>
<li>PoliLiving, ${DATA}. Medições sobre a geometria mestre do projeto (versão 1.0, derivada do projeto de arquitetura). Acresce IVA à taxa em vigor.</li>
</ul></section>
${resumo}
${Q.capitulos.map(c => `<section class="cap-q"><h3><i>${c.n}</i>${esc(c.nome)}</h3>${quadro(c)}</section>`).join('')}
`;
const html = P.documento({
  tipo: 'Mapa de quantidades', titulo: 'Mapa de quantidades de um edifício',
  sub: `Dezasseis habitações, piso 0 e três pisos. ${Q.totais.itens} artigos em ${Q.totais.capitulos} capítulos, sem preços, para o concorrente preencher.`,
  capaImg: path.join(P.RAIZ, 'docs/obra-pombal-7f3k/media/corte-g.webp'),
  campos: [['Área útil', f1(E.areas.ApTotal) + ' m²'], ['Frações', `${E.contagens.T1} T1 e ${E.contagens.T2} T2`], ['Fotovoltaico', Q.kwp + ' kWp'], ['Data', DATA]],
  aviso: 'Preços sem IVA, a preencher. Fundações superficiais até 0,70 m, infraestruturas à porta do lote; sem ramais, taxas, licenças nem arruamentos.',
  corpo,
}).replace('</style>', 'section.cap-q{break-inside:auto;margin-top:4mm}table.mapa td{padding:1mm 2mm 1mm 0}section.cap-q h3{break-after:avoid}table.mapa{break-inside:auto}table.mapa tr{break-inside:avoid}table.mapa tbody.fim{break-inside:avoid}table.mapa tr.alt td{color:var(--muted);font-style:italic}table.mapa td{font-size:2.75mm}table.mapa tr.total td{border-top:.25mm solid var(--ink)}thead{display:table-header-group}</style>');
P.verificar(html.replace(/data:[^"')]+/g, ''));
const alvo = path.join(P.RAIZ, 'trabalho/documentos/PoliLiving-mapa-de-quantidades.pdf');
fs.mkdirSync(path.dirname(alvo), { recursive: true });
fs.writeFileSync(alvo.replace(/\.pdf$/, '.json'), JSON.stringify({ data: DATA, edificio: { Ap: E.areas.ApTotal, bruta: E.areas.brutaTotal, T1: E.contagens.T1, T2: E.contagens.T2, kwp: Q.kwp }, capitulos: Q.capitulos }, null, 1));
P.pdf(html, alvo).then(n => console.log(`${alvo}: ${n} páginas`));
