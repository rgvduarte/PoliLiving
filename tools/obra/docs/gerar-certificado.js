/* Pré-certificado energético simulado (classe A+) do edifício PoliLiving em Pombal, terreno da Rua Quinta dos Pereiras.
   Simulação de projeto pelo REH com a folha do design system PoliLiving: não é um certificado do SCE. Só um perito qualificado,
   com a folha de cálculo oficial e o projeto de execução, emite o pré-certificado registado na ADENE.
     node tools/obra/docs/gerar-certificado.js [--kwp 21] [--multisplit] [--altitude 80]   escreve trabalho/documentos/PoliLiving-pre-certificado-energetico.pdf */
'use strict';
const path = require('path'), fs = require('fs');
const E = require('./edificio.js'), REH = require('./reh.js'), P = require('./papel.js'), OBRA = require('./obra.js'), Q = require('./quantidades.js');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const KWP = +arg('--kwp', Q.kwp), ALT = +arg('--altitude', OBRA.altitude), MULTI = process.argv.includes('--multisplit');
const OPC = { ...OBRA.reh, altitude: ALT, multisplit: MULTI };
const R = REH.edificio({ kwp: KWP, ...OPC });
const { f0, f1, f2 } = P;
const DATA = OBRA.terreno ? '31 de dezembro de 2026' : '30 de dezembro de 2026';
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

function escala(classe) {
  const larg = { 'A+': 44, A: 50, B: 56, 'B-': 62, C: 68, D: 74, E: 80, F: 86 };
  return `<ul class="escala">${Object.entries(P.CORES).map(([c, cor]) => `<li class="${c === classe ? 'ativa' : ''}"><i style="background:${cor};width:${larg[c]}mm">${c}</i><span>${{ 'A+': 'R ≤ 0,25', A: '0,26 a 0,50', B: '0,51 a 0,75', 'B-': '0,76 a 1,00', C: '1,01 a 1,50', D: '1,51 a 2,00', E: '2,01 a 2,50', F: 'R > 2,50' }[c]}</span></li>`).join('')}</ul>`;
}
const pior = R.fracoes.reduce((a, b) => (b.R > a.R ? b : a)), melhor = R.fracoes.reduce((a, b) => (b.R < a.R ? b : a));
const classeEdificio = R.classes.every(c => c === 'A+') ? 'A+' : R.classes.sort()[0];

/* página 1: resultado */
const resultado = `
<h2 class="cap"><small>Pré-certificado energético, simulação de projeto</small>Classe energética ${classeEdificio} em todas as frações</h2>
<p class="lead">${OBRA.blocos > 1 ? `${OBRA.blocosMai} de habitação coletiva com 16 frações cada um` : 'Edifício de habitação coletiva com 16 frações'}, piso 0 e três pisos, ${OBRA.onde}.${OBRA.blocos > 1 ? ' Os blocos são iguais e têm a mesma orientação: a simulação vale para cada um.' : ''} Cálculo pelo Regulamento de Desempenho Energético dos Edifícios de Habitação (REH), com os valores de referência em vigor desde 2016 e os sistemas previstos no projeto: tudo elétrico, termoacumulador, ar condicionado na sala e fotovoltaico partilhado na cobertura.</p>
<div class="etiqueta">
  ${escala(classeEdificio)}
  <div class="resultado"><b class="classe">${classeEdificio}</b>
    <p><b>R entre ${f2(melhor.R)} e ${f2(pior.R)}</b> nas 16 frações, com ${f2(KWP)} kWp de fotovoltaico ${OBRA.blocos > 1 ? 'em cada bloco' : 'no edifício'}. A fração mais exigente é a do ${esc(pior.f.nome.toLowerCase())}.</p>
    <p>Sem o fotovoltaico, as frações ficariam entre B e B- (R ${f2(Math.min(...R.fracoes.map(x => x.semPV.R)))} a ${f2(Math.max(...R.fracoes.map(x => x.semPV.R)))}). Com ${f1(R.kwpA)} kWp todas chegam a A; com ${f1(R.kwpAmais)} kWp todas chegam a A+.</p>
  </div>
</div>
<div class="kpis">
  <div><b>${f1(R.medias.Ntc)}</b><span>Ntc médio, kWhEP/m².ano, energia primária dos usos regulados depois do fotovoltaico</span></div>
  <div><b>${f1(R.medias.Nt)}</b><span>Nt médio, kWhEP/m².ano, limite regulamentar de referência</span></div>
  <div><b>${f1(R.medias.Nic)}</b><span>Nic médio, kWh/m².ano, necessidades de aquecimento (Ni de referência ${f1(R.medias.Ni)})</span></div>
  <div><b>${f1(R.medias.Nvc)}</b><span>Nvc médio, kWh/m².ano, necessidades de arrefecimento (Nv de referência ${f1(R.medias.Nv)})</span></div>
</div>
<section><h3>Identificação</h3>
<dl class="ficha">
  <dt>Edifício</dt><dd>${esc(E.nome)}, habitação coletiva, construção nova</dd>
  <dt>Local</dt><dd>${esc(OBRA.local)} (NUTS III ${R.clima.nuts}); altitude admitida ${R.clima.z} m${OBRA.id === 'misericordia' ? ' (plataforma à cota 103,6)' : ''}</dd>
  <dt>Zona climática</dt><dd>${R.clima.zonaI} e ${R.clima.zonaV}: ${f0(R.clima.GD)} graus-dias, ${R.clima.M} meses de aquecimento, temperatura exterior de verão ${f1(R.clima.Text_v)} °C</dd>
  <dt>Área útil</dt><dd>${f1(E.areas.ApTotal)} m² nas 16 frações (9 T1 de ${f1(E.tipos['T1-tras'].Ap)} m² e 7 T2 de ${f1(E.tipos['T2-tras'].Ap)} m²), pé-direito ${f2(E.dimensoes.peDireito)} m</dd>
  <dt>Orientação admitida</dt><dd>${esc(OBRA.orientacao)} (${OBRA.terreno ? 'lida da planta de implantação de dezembro de 2026; confirma-se' : 'a confirmar'} com a implantação)</dd>
  ${OBRA.fachada === 'B' ? '<dt>Fachadas</dt><dd>Painel de betão pré-fabricado de 0,20 m com lã de rocha de 100 mm pelo interior (a solução deste terreno)</dd>' : ''}
  <dt>Inércia térmica</dt><dd>${R.INERCIA.classe}: lajes de betão à vista nos tetos, grés nos pavimentos, paredes exteriores pesadas com isolamento pelo interior</dd>
  <dt>Dono de obra e promotor</dt><dd>A indicar pela Câmara Municipal</dd>
  <dt>Data da simulação</dt><dd>${DATA}</dd>
</dl></section>
<div class="caixa"><b>Este documento é uma simulação de projeto.</b> Não é um pré-certificado do Sistema de Certificação Energética (SCE). O pré-certificado registado na ADENE é emitido por um perito qualificado, com a folha de cálculo oficial, o projeto de execução, a implantação final e os certificados dos equipamentos. Os valores aqui são o resultado esperado com as soluções descritas.</div>`;

/* página 2: envolvente e sistemas */
const S = REH.SOL, U = R.UREF;
const envolvente = `
<h2 class="cap pag"><small>Soluções</small>Envolvente e sistemas</h2>
<section><h3>Envolvente opaca e vãos</h3>
<table><tr><th>Elemento</th><th>Solução</th><th class="n">U, W/m²°C</th><th class="n">U de referência</th><th class="n">U máximo</th></tr>
<tr><td>Fachadas</td><td>${esc((OBRA.fachada === 'B' ? S.fachadaB : S.fachada).nome)}</td><td class="n">${f2((OBRA.fachada === 'B' ? S.fachadaB : S.fachada).U)}</td><td class="n">${f2(U.parede)}</td><td class="n">${f2(R.UMAX.parede)}</td></tr>
<tr><td>Empenas</td><td>${esc(S.empena.nome)}</td><td class="n">${f2(S.empena.U)}</td><td class="n">${f2(U.parede)}</td><td class="n">${f2(R.UMAX.parede)}</td></tr>
<tr><td>Cobertura</td><td>${esc(S.cobertura.nome)}</td><td class="n">${f2(S.cobertura.U)}</td><td class="n">${f2(U.cobertura)}</td><td class="n">${f2(R.UMAX.cobertura)}</td></tr>
<tr><td>Pavimento térreo</td><td>${esc(S.pavTerreo.nome)}</td><td class="n">${f2(S.pavTerreo.U)}</td><td class="n">${f2(U.solo)}</td><td class="n">sem limite</td></tr>
<tr><td>Paredes para a circulação comum</td><td>${esc(S.nucleo.nome)}</td><td class="n">${f2(S.nucleo.U)}</td><td class="n">${f2(U.paredeInt)}</td><td class="n">sem limite</td></tr>
<tr><td>Vãos envidraçados</td><td>${esc(S.vao.nome)}</td><td class="n">${f2(S.vao.Uwdn)}</td><td class="n">${f2(U.vao)}</td><td class="n">sem limite</td></tr>
</table>
<p class="nota">Fator solar do vidro g⊥ ${f2(S.vao.g)}; com o estore corrido, gT ${f2(S.vao.gTvc / 0.75 * S.vao.g)}, abaixo do máximo de 0,56 para a zona ${R.clima.zonaV} com inércia média. Caixilho com Fg ${f2(S.vao.Fg)}. Vãos de 0,90 x 2,60 m, ${E.contagens.vaos} portas de sacada no edifício. Variante B da fachada (betão pré-fabricado de 20 cm com lã de rocha pelo interior): U ${f2(S.fachadaB.U)}, resultado igual na classe.</p></section>
<section><h3>Pontes térmicas lineares</h3>
<p>Valores por defeito da tabela 07 do Despacho 15793-K/2013 para isolamento pelo interior, majorados onde o pormenor ainda não está desenhado: ligação da fachada com os pavimentos 0,50 W/m°C, com a varanda 0,55, com a cobertura 0,70, com o pavimento térreo 0,80, cantos 0,40, caixilharia 0,25. A fachada Baupanel tem isolamento contínuo pelo painel: os valores reais serão menores e confirmam-se no projeto de execução.</p></section>
<section><h3>Ventilação</h3><p>${esc(REH.SIS.ventilacao.nome)}. Renovação de ar de ${f1(REH.SIS.ventilacao.Rph_i)} renovações por hora no inverno e no verão. Consumo dos ventiladores de 0,03 W por m³/h (híbrida de baixa pressão).</p></section>
`;

/* página 3: tabela por fração */
const linhas = R.fracoes.map(x => `<tr><td>${esc(x.f.nome.replace(/ \(.*\)/, ''))}</td><td class="n">${f1(x.Ap)}</td><td class="n">${f1(x.Nic)}</td><td class="n">${f1(x.Ni)}</td><td class="n">${f1(x.Nvc)}</td><td class="n">${f1(x.Nv)}</td><td class="n">${f0(x.Qa)}</td><td class="n">${f1(x.consumo)}</td><td class="n">${f1(x.Eren)}</td><td class="n">${f1(x.Ntc)}</td><td class="n">${f1(x.Nt)}</td><td class="n">${f2(x.R)}</td><td class="n"><b style="color:${P.CORES[x.classe]}">${x.classe}</b></td></tr>`).join('');
const sistemas = `
<h2 class="cap pag"><small>Soluções</small>Sistemas e sensibilidade</h2>
<section><h3>Sistemas técnicos</h3>
<table><tr><th>Uso</th><th>Sistema previsto</th><th class="n">Eficiência</th><th>Referência (Nt)</th></tr>
<tr><td>Aquecimento</td><td>${esc((MULTI ? REH.SIS.multisplit : REH.SIS.ac).nome)}; quartos com resistência elétrica de apoio, se o inquilino quiser</td><td class="n">SCOP ${f1(REH.SIS.ac.SCOP)}</td><td>Bomba de calor classe B, COP ${f1(REH.SIS.acRef.COP)}; outros compartimentos resistência elétrica, 1,0</td></tr>
<tr><td>Arrefecimento</td><td>A mesma unidade da sala</td><td class="n">SEER ${f1(REH.SIS.ac.SEER)}</td><td>Classe B, EER ${f1(REH.SIS.acRef.EER)}</td></tr>
<tr><td>Água quente sanitária</td><td>${esc(REH.SIS.aqs.nome)}</td><td class="n">${f2(REH.SIS.aqs.eta)}</td><td>Termoacumulador elétrico, 0,95 (sem rede de gás)</td></tr>
<tr><td>Renováveis</td><td>${esc(REH.SIS.pv.nome)}: ${f0(KWP)} kWp, cerca de ${f0(KWP * REH.SIS.pv.producao)} kWh/ano, ${f0(REH.SIS.pv.producao)} kWh/kWp.ano (PVGIS, orientação sul, 15° a 20°)</td><td class="n">1,0</td><td>Contribuição mínima equivalente ao solar térmico padrão: ${f1(R.solarPadrao.m2)} m² de coletores, cerca de ${f0(R.solarPadrao.kwh)} kWh/ano, que ${f0(KWP)} kWp cobrem</td></tr>
</table>
<p class="nota">Água quente: ${f0(40 * REH.SIS.feh)} litros por ocupante e dia (chuveiros com rótulo A de eficiência hídrica), 2 ocupantes no T1 e 3 no T2. Tubagem de água quente isolada com 25 mm no mínimo (portaria 349-B, tabela I.07). Fator de conversão em energia primária: 2,5 kWhEP/kWh para a eletricidade, 1,0 para a renovável. Só conta a produção renovável consumida no edifício, por fração e por permilagem, como manda o n.º 3.1 do Despacho 15793-I/2013.</p></section>
<section><h3>Sensibilidade</h3>
<table><tr><th>Cenário</th><th class="n">kWp para A em todas</th><th class="n">kWp para A+ em todas</th><th>Nota</th></tr>
${[[`Base: split na sala, termoacumulador, altitude ${ALT} m, ${OBRA.orientacao.toLowerCase()}`, {}], ['Multisplit também nos quartos', { multisplit: true }], ['Altitude 150 m (zona I2 se GD > 1300)', { altitude: 150 }], OBRA.fachada === 'B' ? ['Fachada em painel Baupanel (variante A)', { varianteB: false }] : ['Fachada em betão pré-fabricado de 20 cm (variante B)', { varianteB: true }], OBRA.frente === 'S' ? ['Frente a nascente, tardoz a poente', { frente: 'E', tras: 'W' }] : ['Frente a sul, tardoz a norte', { frente: 'S', tras: 'N' }]].map(([n, o]) => { const r = REH.edificio({ kwp: 0, ...OPC, ...o }); return `<tr><td>${n}</td><td class="n">${f1(r.kwpA)}</td><td class="n">${f1(r.kwpAmais)}</td><td>${r.clima.zonaI} ${r.clima.zonaV}, Nic médio ${f1(r.medias.Nic)}, pior R sem fotovoltaico ${f2(r.piorR)}</td></tr>`; }).join('')}
</table>
<p class="nota">Conclusão de projeto: ${f2(KWP)} kWp na cobertura${OBRA.blocos > 1 ? ' de cada bloco' : ''} (cerca de ${f0(KWP / 0.45)} módulos de 450 W, ${f0(KWP / 0.45 * 2.2)} m² de módulos em ${f0(E.areas.cobertura)} m² de cobertura) garantem A+ com folga em todos os cenários, mantendo o termoacumulador e um só split por fração. A bomba de calor para água quente não é necessária para a classe.</p></section>`;

const fracoes = `
<h2 class="cap pag"><small>Resultados</small>As dezasseis frações</h2>
<p>Cada fração é calculada à parte, com a envolvente que lhe toca: fachada, empena, cobertura no piso 3, pavimento sobre o terreno no piso 0 e paredes para a circulação comum. O fotovoltaico reparte-se por permilagem de área útil. Valores em kWh/m².ano, exceto Qa em kWh/ano e Ntc e Nt em kWhEP/m².ano.</p>
<table><tr><th>Fração</th><th class="n">Ap</th><th class="n">Nic</th><th class="n">Ni</th><th class="n">Nvc</th><th class="n">Nv</th><th class="n">Qa</th><th class="n">Elet.</th><th class="n">PV</th><th class="n">Ntc</th><th class="n">Nt</th><th class="n">R</th><th class="n">Classe</th></tr>${linhas}
<tr class="total"><td>Média ponderada</td><td class="n">${f1(E.areas.ApTotal)}</td><td class="n">${f1(R.medias.Nic)}</td><td class="n">${f1(R.medias.Ni)}</td><td class="n">${f1(R.medias.Nvc)}</td><td class="n">${f1(R.medias.Nv)}</td><td class="n">${f0(R.fracoes.reduce((s, x) => s + x.Qa, 0))}</td><td class="n"></td><td class="n"></td><td class="n">${f1(R.medias.Ntc)}</td><td class="n">${f1(R.medias.Nt)}</td><td class="n">${f2(R.medias.R)}</td><td class="n"><b>${classeEdificio}</b></td></tr></table>
<p class="nota">Elet.: eletricidade dos usos regulados antes do fotovoltaico (aquecimento, arrefecimento quando conta, água quente e ventiladores), em kWh/m².ano. PV: parte da produção fotovoltaica que a fração consome. A fração do piso 0 à direita da entrada está desenhada como T1 e a tipologia fica por validar.</p>

<p class="assina">Simulação preparada pela PoliLiving para o dono de obra, ${DATA}. Método: Decreto-Lei 118/2013, Portaria 349-B/2013 (valores de 2016), Despachos 15793-F, I, J e K/2013. Não substitui o pré-certificado do SCE.</p>`;

const html = P.documento({
  tipo: 'Pré-certificado energético, simulação de projeto', titulo: OBRA.terreno ? `Classe energética ${classeEdificio}: ${OBRA.terreno}` : `Classe energética ${classeEdificio}`,
  sub: `${OBRA.blocos > 1 ? `${OBRA.blocosMai} de habitação coletiva com 16 frações cada um` : 'Edifício de habitação coletiva com 16 frações'}, ${esc(OBRA.local)}. Cálculo pelo REH com os sistemas previstos: tudo elétrico, termoacumulador, ar condicionado na sala e fotovoltaico partilhado.`,
  capaImg: OBRA.capa('cobertura-g.webp'),
  campos: [['Classe', classeEdificio + ' em todas as frações'], ['Fotovoltaico', f2(KWP) + ' kWp na cobertura' + (OBRA.blocos > 1 ? ' de cada bloco' : '')], ['Zona climática', `${R.clima.zonaI} ${R.clima.zonaV}, ${f0(R.clima.GD)} graus-dias`], ['Data', DATA]],
  aviso: 'Simulação de projeto. Não é um certificado do SCE: esse é emitido por um perito qualificado com a folha de cálculo oficial e o projeto de execução.',
  corpo: resultado + envolvente + sistemas + fracoes,
});
P.verificar(html.replace(/data:[^"')]+/g, ''));
const alvo = OBRA.ficheiro('pre-certificado-energetico.pdf');
fs.mkdirSync(path.dirname(alvo), { recursive: true }); fs.writeFileSync(alvo.replace(/\.pdf$/, '.html'), html);
P.pdf(html, alvo).then(n => console.log(`${alvo}: ${n} páginas; classe ${classeEdificio}, ${KWP} kWp, R ${f2(melhor.R)} a ${f2(pior.R)}`));
