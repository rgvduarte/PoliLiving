/* Nota de atualização aos seis pré-estudos de especialidades de 28 de dezembro de 2026. Os pré-estudos ficam como estão
   (ficheiros originais em trabalho/documentos/pre-estudos-28dez); esta nota, na marca atual, diz em que pontos as decisões
   e os documentos de 30 e 31 de dezembro divergem deles, para quem os lê saber o que prevalece e o que falta decidir.
     node tools/obra/docs/gerar-nota-pre-estudos.js   escreve trabalho/documentos/PoliLiving-pre-estudos-nota-de-atualizacao.pdf */
'use strict';
const path = require('path');
const E = require('./edificio.js'), Q = require('./quantidades.js'), P = require('./papel.js');
const { f2 } = P, esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const DATA = '31 de dezembro de 2026';
const lista = a => `<ul>${a.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
const tabela = (cab, linhas) => `<table><tr>${cab.map(c => `<th>${esc(c)}</th>`).join('')}</tr>${linhas.map(l => `<tr>${l.map(c => `<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</table>`;
const cap = (n, nome, lead, corpo) => `<h2 class="cap ${n ? 'seg' : ''}"><small>${n ? 'Pré-estudo ' + n : 'Enquadramento'}</small>${esc(nome)}</h2><p class="lead">${esc(lead)}</p>${corpo}`;
const est = (mantem, diverge, decidir) => `<section><h3>O que se mantém</h3>${lista(mantem)}</section><section><h3>Onde os documentos de 30 de dezembro divergem</h3>${tabela(['Ponto', 'Pré-estudo de 28 de dezembro', 'Documentos de 30 de dezembro'], diverge)}</section>` + (decidir ? `<div class="caixa"><b>A decidir pelo promotor</b>${lista(decidir)}</div>` : '');

const enq = cap(0, 'Para que serve esta nota', 'Os seis pré-estudos de 28 de dezembro de 2026 servem para pedir orçamento e proposta de projeto às especialidades, pelo critério da solução mais económica que cumpre a regulamentação. Dois dias depois, o caderno de encargos, o mapa de quantidades, o pack de especialidades e o pré-certificado energético fixaram algumas opções de outra forma. Esta nota lista as diferenças, para que os dois conjuntos se leiam juntos sem contradição.',
  `<section><h3>Como ler</h3>${lista(['Os pré-estudos ficam válidos como pedido de orçamento: a solução base e as opções em linha separada continuam a ser o que se pede ao projetista.',
    'Onde esta nota diz que um documento de 30 de dezembro diverge, prevalece o que o promotor decidir na coluna "A decidir"; até lá, o projetista orça a base do pré-estudo e a alternativa em linha separada.',
    `Dados comuns a tudo: bloco de ${E.contagens.T1 + E.contagens.T2} frações (${E.contagens.T1} T1 e ${E.contagens.T2} T2), piso 0 e três pisos, dois blocos iguais em Pombal, tudo elétrico, sem gás, fotovoltaico partilhado, plataforma com servidor local e sensores por cabo, sem câmaras nem sensores de presença.`,
    'Marca: os pré-estudos foram emitidos com a marca anterior. Os ficheiros originais mantêm-se; a marca atual aplica-se aos documentos novos e a futuras revisões.'])}</section>`);

const e1 = cap(1, 'Arquitetura', 'Base económica para as especialidades e mapa de quantidades.',
  est(['Fogos-tipo, núcleo central, courettes junto ao núcleo, parede central dupla de 0,21 m, empenas em betão à vista, estores exteriores, rampa e escada.', 'Compartimento técnico no átrio com contadores, ATE, bastidor e central do elevador.'],
    [['Cobertura', 'Telas autoprotegidas sobre 80 mm de isolamento (U 0,35), sem godo', 'Cobertura invertida: XPS de 120 mm sobre tela asfáltica de xisto branco, sem gravilha; é a base do pré-certificado A+'],
     ['Isolamento das paredes', 'Mínimo do REH com pequena margem (U 0,40)', 'Lã de rocha de 100 mm pelo interior dos painéis de betão; fachadas em Baupanel (variante A) ou betão de 0,20 m (variante B)'],
     ['Elevador', 'Plataforma elevatória tipo homelift, hidráulica, 450 kg, 0,15 m/s, do tipo que o cliente vai instalar', 'Ascensor elétrico sem casa das máquinas, 630 kg, 1,0 m/s, EN 81-20/50, 4 paragens'],
     ['Área', '921,6 m² úteis e 1 198,9 m² brutos por bloco', `${P.f1(E.areas.ApTotal)} m² úteis e ${P.f1(E.areas.brutaTotal)} m² brutos na geometria mestre`]],
    ['Elevador: confirmar que a plataforma elevatória é aceite no licenciamento e na acessibilidade; se for, corrigir o caderno de encargos e o mapa de quantidades; se não, o pré-estudo passa a orçar o ascensor como base.',
     'Isolamento: manter as espessuras do pré-certificado (A+) ou aceitar a redução do pré-estudo e perder classe. O briefing de 31 de dezembro pede ao projetista a simulação antes de reduzir.']));

const e2 = cap(2, 'Renovação de ar', 'Extração mecânica coletiva por coluna, com entradas de ar não temperado.',
  est(['Quatro colunas de extração, um ventilador por coluna na cobertura, bocas na cozinha e na instalação sanitária, entradas de ar nos caixilhos, exaustor sem conduta própria, manutenção sem entrar nas casas.', 'Duplo fluxo com recuperação de calor só como opção.'],
    [['Ventiladores', 'Ventiladores mecânicos de cobertura, contínuos, 4 por bloco', 'Ventiladores híbridos de baixa pressão, até 0,03 W por m³/h, 4 colunas Ø 160'],
     ['Bocas', 'Autorreguláveis na base; higrorreguláveis em opção', 'Higrorreguláveis na base: IS 15 a 45 m³/h, cozinha 20 a 75 m³/h'],
     ['Caudal', '0,50 renovações por hora (mínimo regulamentar): 75 m³/h no T1 e 95 m³/h no T2', '0,6 renovações por hora, base do pré-certificado A+'],
     ['Conduta', 'Coluna coletiva Ø 200, cerca de 210 m por bloco', 'Coluna Ø 160, com grelhas autorreguláveis de 30 m³/h nos caixilhos']],
    ['Caudal e bocas: o pré-estudo poupa; o pré-certificado assume mais. Pedir ao projetista as duas simulações e escolher com o custo e a classe ao lado.']));

const e3 = cap(3, 'ITED e rede da plataforma', 'Manual ITED 4 no mínimo, mais a rede técnica por cabo com um mini computador no átrio.',
  est(['Sensores das casas por cabo RJ45 com PoE, de ligar e usar; sensores do edifício em RS485; dois barramentos Modbus; mini computador industrial com UPS; sem câmaras nem sensores de presença; internet a cargo do condomínio.', 'Lista de pontos e comprimentos de cabo por bloco (23 sensores, 635 m de categoria 6, 200 m de RS485).'],
    [['Onde ficam os sensores das casas', 'Um sensor de temperatura e humidade por quarto (23 por bloco); sala, fuga de água e CO2 em opção', 'Humidade e temperatura na instalação sanitária e na cozinha de cada fração (32 por bloco)'],
     ['Servidor', 'Mini computador industrial sem ventoinha, UPS de 650 VA, bastidor de 9 U', 'Servidor local com UPS de 30 minutos no armário do átrio'],
     ['Cabo', 'Categoria 6 com PoE', 'Categoria 6 blindado em tubo próprio']],
    ['Posição dos sensores: quartos (bolores, pré-estudo) ou zonas húmidas (caderno de encargos). O documento de requisitos e controladores de 31 de dezembro segue o pré-estudo, um por quarto, porque é onde o bolor aparece primeiro e onde há menos vapor pontual. Confirmar.']));

const e4 = cap(4, 'Eletricidade', 'RTIEBT e regras da E-REDES, monofásico por fração.',
  est(['6,9 kVA contratados e 10,35 kVA de instalação por fração, quadros a 45 A; ramal trifásico por bloco; quadro de colunas de 160 A e 18 contadores; serviços comuns num só contador; termoacumulador de 80 l (T1) e 100 l (T2), 1,5 a 2,0 kW; reserva para splits de 2,0 kW nos quartos; placa limitada a 3,7 kW com gestão pela plataforma.'],
    [['Ventilação no quadro comum', '4 circuitos para os 4 ventiladores da extração coletiva', 'Igual: 4 ventiladores híbridos no quadro de serviços comuns'],
     ['Pontos de ligação à plataforma', 'Leitura de energia em cada casa, contactor do termoacumulador, bastidor com UPS', 'Igual; o caderno de encargos acrescenta os contadores de água com leitura remota']],
    null));

const e5 = cap(5, 'Ar condicionado', 'Cargas, unidades justas e pré-instalação.',
  est(['Split na sala de cada fração, pré-instalação nos quartos, unidades exteriores na varanda ou na cobertura, condensados à rede com sifão.'],
    [['Unidade da sala', 'Dimensionada pela carga, com a opção mais barata que cumpre', 'Split de 3,5 kW de frio e 4,0 kW de calor, classe A++, na folha de equipamentos'],
     ['Quartos', 'Pré-instalação para mono splits de 2,0 kW', 'Igual: pré-instalação, sem unidade']],
    null));

const e6 = cap(6, 'Solar fotovoltaico', 'UPAC partilhada pelas dezasseis casas, com a dimensão mais económica por kWh evitado.',
  est(['Autoconsumo coletivo pelo Decreto-Lei 15/2022, repartição por permilagem gerida pela plataforma, excedente para o fundo do edifício, estrutura lastrada sem furar a tela, sem otimizadores nem bateria, comando dos termoacumuladores nas horas de sol (autoconsumo de cerca de 53 % para cerca de 81 %).'],
    [['Potência', '27,5 kWp, 64 módulos de 430 Wp, ótimo económico por kWh evitado', `${f2(Q.kwp)} kWp, ${Q.modulos} módulos de 450 W: o mínimo que dá classe A+ a todas as frações (20,4 kWp) com margem; 12,8 kWp bastariam para a classe A`],
     ['Inversor', 'Um trifásico de 25 kW na cobertura, comunicação prévia na DGEG', 'Um trifásico de 20 kW; estrutura lastrada a 15°'],
     ['Inclinação', '10°, estrutura lastrada simples', '15°'],
     ['Produção', '37 150 a 39 900 kWh por ano e por bloco', '1 400 kWh por kWp e por ano, cerca de 29 600 kWh']],
    ['Potência: 21,15 kWp fecham a classe A+ com o custo mais baixo; 27,5 kWp evitam mais compra à rede e mantêm a comunicação prévia na DGEG (até 30 kW). Decidir pelo retorno: pedir ao projetista as duas versões com preço.',
     'Inclinação: 15° produz mais no inverno e empurra as filas; 10° cabe mais módulos. Depende da potência escolhida.']));

const html = P.documento({
  tipo: 'Nota de atualização', titulo: 'Pré-estudos de especialidades: o que mudou desde 28 de dezembro',
  sub: 'Lista das diferenças entre os seis pré-estudos para orçamentação (28 de dezembro de 2026) e o caderno de encargos, o mapa de quantidades, o pack de especialidades e o pré-certificado energético (30 de dezembro de 2026), com os pontos que o promotor tem de decidir.',
  capaImg: path.join(P.RAIZ, 'docs/media/cobertura-g.webp'),
  campos: [['Pré-estudos', 'Seis, 92 páginas, 28 de dezembro de 2026'], ['Documentos de referência', 'Quatro, 30 de dezembro de 2026'], ['Decisões em aberto', 'Elevador, isolamento, caudal de ventilação, sensores, potência fotovoltaica'], ['Data', DATA]],
  aviso: 'Nota interna. Não substitui os pré-estudos nem os documentos de 30 de dezembro: diz onde divergem e o que falta decidir.',
  corpo: enq + e1 + e2 + e3 + e4 + e5 + e6 + `<p class="assina">PoliLiving, ${DATA}. Fontes: os seis pré-estudos de 28 de dezembro de 2026, caderno de encargos, mapa de quantidades, pack de especialidades e pré-certificado energético de 30 de dezembro de 2026, geometria mestre do projeto.</p>`,
}).replace('</style>', 'h2.cap.seg{margin-top:9mm;break-after:avoid}section{margin-top:4.5mm}td,th{font-size:2.7mm}td:first-child{font-weight:600;width:26mm}</style>');
P.verificar(html.replace(/data:[^"')]+/g, ''));
const alvo = path.join(P.RAIZ, 'trabalho/documentos/PoliLiving-pre-estudos-nota-de-atualizacao.pdf');
P.pdf(html, alvo).then(n => console.log(`${alvo}: ${n} páginas`));
