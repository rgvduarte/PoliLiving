/* Mapa de quantidades em PDF (A4) e em JSON para o Excel. Sem preços: colunas em branco para o concorrente.
     node tools/obra/docs/gerar-mapa.js   escreve trabalho/documentos/PoliLiving-mapa-de-quantidades.pdf e .json */
'use strict';
const path = require('path'), fs = require('fs');
const E = require('./edificio.js'), Q = require('./quantidades.js'), P = require('./papel.js'), OBRA = require('./obra.js');
const ESP = process.argv.includes('--especialidades');       /* só os capítulos das especialidades, para o subempreiteiro */
const CAPS = ESP ? Q.capitulos.filter(c => +c.n >= 11 && +c.n <= 16) : Q.capitulos;
const NB = OBRA.blocos, multi = NB > 1;
const { f0, f1 } = P, esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const DATA = OBRA.terreno ? '31 de dezembro de 2026' : '30 de dezembro de 2026';
const q = v => Number.isInteger(v) ? f0(v) : f1(v);
const quadro = c => `<table class="mapa"><colgroup><col style="width:12mm"><col><col style="width:9mm"><col style="width:${multi ? 14 : 16}mm">${multi ? '<col style="width:14mm">' : ''}<col style="width:${multi ? 18 : 20}mm"><col style="width:${multi ? 20 : 22}mm"></colgroup>
<tr><th>Art.</th><th>Designação</th><th>Un.</th><th class="n">${multi ? 'Por bloco' : 'Quantidade'}</th>${multi ? `<th class="n">${NB} blocos</th>` : ''}<th class="n">Preço unitário</th><th class="n">Total${multi ? ` ${NB} blocos` : ''}</th></tr>
${c.itens.map((i, k) => `${k === c.itens.length - 1 ? '<tbody class="fim">' : '<tbody>'}<tr class="${i.alternativa ? 'alt' : ''}"><td>${i.n}</td><td>${esc(i.desc)}</td><td>${i.um}</td><td class="n">${q(i.q)}</td>${multi ? `<td class="n">${q(Math.round(i.q * NB * 10) / 10)}</td>` : ''}<td class="n"></td><td class="n"></td></tr>${k === c.itens.length - 1 ? `<tr class="total"><td></td><td>Total do capítulo ${c.n}</td><td></td><td></td>${multi ? '<td></td>' : ''}<td></td><td class="n"></td></tr></tbody>` : '</tbody>'}`).join('')}</table>`;
const resumo = `<section><h3>Resumo dos capítulos</h3><table><colgroup><col style="width:12mm"><col><col style="width:26mm"><col style="width:30mm"></colgroup><tr><th>Cap.</th><th>Designação</th><th class="n">Artigos</th><th class="n">Total</th></tr>
${CAPS.map(c => `<tr><td>${c.n}</td><td>${esc(c.nome)}</td><td class="n">${c.itens.length}</td><td class="n"></td></tr>`).join('')}
<tr class="total"><td></td><td>${multi ? `Total dos ${NB} blocos` : 'Total do edifício'}${ESP ? ', especialidades' : ''}, sem IVA</td><td class="n">${CAPS.reduce((s, c) => s + c.itens.length, 0)}</td><td class="n"></td></tr></table></section>`;
const corpo = `
<h2 class="cap"><small>Mapa de quantidades${ESP ? ' das especialidades' : ''}</small>${multi ? `${OBRA.blocosMai}, ${OBRA.casas} habitações` : 'Um edifício, dezasseis habitações'}</h2>
<p class="lead">Medições sobre a geometria do projeto${multi ? `, por bloco e para os ${NB} blocos iguais ${OBRA.onde}` : ''}: piso 0 e três pisos, ${E.contagens.T1} T1 e ${E.contagens.T2} T2${OBRA.porBloco}, ${f1(E.areas.ApTotal)} m² de área útil e ${f1(E.areas.brutaTotal)} m² de área bruta${OBRA.porBloco}. ${ESP ? 'Só os capítulos 11 a 16, as especialidades: redes de águas e esgotos, eletricidade e telecomunicações, climatização e ventilação, fotovoltaico, elevador, plataforma e sensores. ' : ''}Só ${multi ? 'os blocos e as suas rampas' : 'o edifício e a sua rampa'} de acesso. Preços a preencher pelo concorrente, sem IVA.</p>
<section><h3>Condições de medição</h3><ul>
<li>Fundações superficiais com escavação máxima de 0,70 m, em terreno com capacidade para fundações superficiais. Infraestruturas à porta do lote. Sem ramais, taxas, licenças, arruamentos, passeio nem estacionamento.</li>
${OBRA.fachada === 'B' ? `<li>Fachadas em painel de betão pré-fabricado de 0,20 m com lã de rocha de 100 mm pelo interior (capítulos 04 e 06), a solução deste terreno. Sem artigos alternativos.</li>` : '<li>Os artigos marcados como alternativa (variante B: fachada em betão pré-fabricado de 20 cm com isolamento pelo interior) não somam ao total; apresentam-se para preço comparativo.</li>'}${multi ? `<li>Os ${NB} blocos são iguais: a coluna "Por bloco" é a medição de um bloco e a coluna "${NB} blocos" o total da obra. O preço unitário é o mesmo nas duas; o total pede-se para os ${NB} blocos. Arruamento, pátio, estacionamento, taludes e redes exteriores entre blocos não estão medidos.</li>` : ''}${ESP ? '<li>Os capítulos 01 a 10 e 17 (estrutura, envolvente, acabamentos, cozinhas e instalações sanitárias, limpeza) estão no mapa de quantidades completo da mesma data.</li>' : ''}
<li>Quantidades de painéis, lajes, revestimentos e pinturas medidas em projeção, sem desperdícios: o preço unitário inclui cortes, sobras, remates, andaimes e meios de elevação.</li>
<li>Equipamentos como na folha de equipamentos de dezembro de 2026. As máquinas de lavar loiça e roupa são da linha Candy, Hisense ou Jocel, a definir; os outros aparelhos não têm marca definida.</li>
<li>vg: valor global. As divisórias interiores e a aparelhagem elétrica são estimativas a partir das plantas; o projeto de execução fixa-as.</li>
<li>PoliLiving, ${DATA}. Medições sobre a geometria mestre do projeto (versão 1.0, derivada do projeto de arquitetura). Acresce IVA à taxa em vigor.</li>
</ul></section>
${resumo}
${CAPS.map(c => `<section class="cap-q"><h3><i>${c.n}</i>${esc(c.nome)}</h3>${quadro(c)}</section>`).join('')}
`;
const html = P.documento({
  tipo: ESP ? 'Mapa de quantidades das especialidades' : 'Mapa de quantidades', titulo: OBRA.titulo(ESP ? 'Especialidades, quantidades' : 'Mapa de quantidades'),
  sub: `${multi ? `${OBRA.blocosMai} de dezasseis habitações ${OBRA.onde}` : 'Dezasseis habitações'}, piso 0 e três pisos${OBRA.fachada === 'B' ? ', fachadas em betão pré-fabricado' : ''}. ${CAPS.reduce((s, c) => s + c.itens.length, 0)} artigos em ${CAPS.length} capítulos${ESP ? ' (11 a 16, as especialidades)' : ''}, sem preços, para o concorrente preencher${multi ? ', por bloco e para os ' + NB + ' blocos' : ''}.`,
  capaImg: OBRA.capa(ESP ? 'cobertura-g.webp' : 'corte-g.webp'),
  campos: [['Área útil' + OBRA.porBloco, f1(E.areas.ApTotal) + ' m²'], multi ? ['Casas', `${OBRA.casas} em ${OBRA.nBlocos}`] : ['Frações', `${E.contagens.T1} T1 e ${E.contagens.T2} T2`], ['Fotovoltaico', Q.kwp + ' kWp'], ['Data', DATA]],
  aviso: 'Preços sem IVA, a preencher. Fundações superficiais até 0,70 m, infraestruturas à porta do lote; sem ramais, taxas, licenças nem arruamentos.',
  corpo,
}).replace('</style>', 'section.cap-q{break-inside:auto;margin-top:4mm}table.mapa td{padding:1mm 2mm 1mm 0}section.cap-q h3{break-after:avoid}table.mapa{break-inside:auto}table.mapa tr{break-inside:avoid}table.mapa tbody.fim{break-inside:avoid}table.mapa tr.alt td{color:var(--muted);font-style:italic}table.mapa td{font-size:2.75mm}table.mapa tr.total td{border-top:.25mm solid var(--ink)}thead{display:table-header-group}</style>');
P.verificar(html.replace(/data:[^"')]+/g, ''));
const alvo = OBRA.ficheiro(ESP ? 'mapa-de-quantidades-especialidades.pdf' : 'mapa-de-quantidades.pdf');
fs.mkdirSync(path.dirname(alvo), { recursive: true });
fs.writeFileSync(alvo.replace(/\.pdf$/, '.json'), JSON.stringify({ data: DATA, obra: { id: OBRA.id, terreno: OBRA.terreno, blocos: NB, casas: OBRA.casas, T1: OBRA.T1, T2: OBRA.T2, fachada: OBRA.fachada, especialidades: ESP }, edificio: { Ap: E.areas.ApTotal, bruta: E.areas.brutaTotal, T1: E.contagens.T1, T2: E.contagens.T2, kwp: Q.kwp }, capitulos: CAPS }, null, 1));
P.pdf(html, alvo).then(n => console.log(`${alvo}: ${n} páginas`));
