/* Caderno de encargos técnico de um edifício PoliLiving, em PDF A4 do design system.
     node tools/obra/docs/gerar-caderno.js   escreve trabalho/documentos/PoliLiving-caderno-de-encargos.pdf */
'use strict';
const path = require('path'), fs = require('fs');
const E = require('./edificio.js'), Q = require('./quantidades.js'), P = require('./papel.js'), T = require('./caderno-texto.js'), OBRA = require('./obra.js');
const { f0, f1 } = P, esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const DATA = OBRA.terreno ? '31 de dezembro de 2026' : '30 de dezembro de 2026';
const lista = a => `<ul>${a.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
const G = T.geral;
const geral = `
<h2 class="cap"><small>Cláusulas técnicas gerais</small>O que se constrói e como se verifica</h2>
<p class="lead">${esc(G.objeto)}</p>
<section><h3>Condições da empreitada</h3>${lista(G.condicoes)}</section>
<section><h3>Regulamentos e normas aplicáveis</h3><table><colgroup><col style="width:34mm"><col></colgroup>${G.normas.map(([a, b]) => `<tr><td>${esc(a)}</td><td>${esc(b)}</td></tr>`).join('')}</table></section>
<section><h3>Gestão da obra, amostras e garantias</h3>${lista(G.gestao)}</section>
<section><h3>Notas sobre o procedimento de contratação</h3>${lista(G.legal)}<p class="nota">Estas notas não substituem o parecer dos serviços jurídicos da Câmara Municipal.</p></section>
<section><h3>O edifício em números</h3><div class="kpis">
<div><b>${f1(E.areas.ApTotal)}</b><span>m² de área útil nas 16 frações${OBRA.porBloco}</span></div>
<div><b>${E.contagens.T1} + ${E.contagens.T2}</b><span>T1 e T2, piso 0 e três pisos</span></div>
<div><b>${f1(E.dimensoes.exterior.x)} x ${f1(E.dimensoes.exterior.z)}</b><span>m de implantação, mais ${f2v(E.dimensoes.varanda)} m de varandas em cada fachada</span></div>
<div><b>${f2v(Q.kwp)}</b><span>kWp de fotovoltaico para a classe A+</span></div></div></section>`;
function f2v(v) { return v.toLocaleString('pt-PT', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
const caps = T.capitulos.map(c => `
<h2 class="cap seg"><small>Capítulo ${c.n}</small>${esc(c.nome)}</h2>
<p class="lead">${esc(c.ambito)}</p>
<section><h3>Materiais</h3>${lista(c.materiais)}</section>
<section><h3>Execução</h3>${lista(c.execucao)}</section>
<section><h3>Receção e ensaios</h3>${lista(c.recepcao)}</section>
<p class="nota">Artigos do mapa de quantidades: ${Q.capitulos.find(q => q.n === c.n).itens.map(i => i.n).join(', ')}.</p>`).join('');
const html = P.documento({
  tipo: 'Caderno de encargos técnico', titulo: OBRA.titulo('Caderno de encargos'),
  sub: OBRA.terreno ? `Cláusulas técnicas gerais e especiais para a construção de ${OBRA.blocosTexto} PoliLiving com dezasseis habitações cada um, ${OBRA.onde}: ${OBRA.casas} casas, ${OBRA.T1} T1 e ${OBRA.T2} T2, fachadas em ${OBRA.fachadaNome}. Acompanha o mapa de quantidades e o projeto de execução.` : 'Cláusulas técnicas gerais e especiais para a construção de um edifício PoliLiving com dezasseis habitações. Acompanha o mapa de quantidades e o projeto de execução.',
  capaImg: OBRA.capa(OBRA.imgTerreno || 'capa-g.webp'),
  campos: [OBRA.terreno ? ['Casas', `${OBRA.casas} em ${OBRA.nBlocos}: ${OBRA.T1} T1 e ${OBRA.T2} T2`] : ['Frações', `${E.contagens.T1} T1 e ${E.contagens.T2} T2`], ['Classe energética', 'A+ em todas as frações'], ['Capítulos', String(T.capitulos.length)], ['Data', DATA]],
  aviso: 'Fundações superficiais até 0,70 m, infraestruturas à porta do lote; sem ramais, taxas, licenças nem arruamentos. Preços sem IVA.',
  corpo: geral + caps,
}).replace('</style>', 'h2.cap.seg{margin-top:10mm;break-after:avoid}h2.cap.seg+p.lead{break-after:avoid}section{margin-top:4.5mm}li{margin-top:1mm}</style>');
P.verificar(html.replace(/data:[^"')]+/g, ''));
const alvo = OBRA.ficheiro('caderno-de-encargos.pdf');
fs.mkdirSync(path.dirname(alvo), { recursive: true });
P.pdf(html, alvo).then(n => console.log(`${alvo}: ${n} páginas`));
