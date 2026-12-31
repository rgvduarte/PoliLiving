/* Requisitos de projeto e lista de controladores de um edifício PoliLiving: o que cada especialidade deve prever para ligar o
   edifício à plataforma e o que o promotor compra para isso. Quantidades por bloco, derivadas dos dados do edifício e do
   pré-estudo 3 (ITED e rede da plataforma) de 28 de dezembro de 2026. Substitui a versão de 1 de dezembro de 2026.
     node tools/obra/docs/gerar-controladores.js   escreve trabalho/documentos/PoliLiving-especialidades-e-controladores.pdf */
'use strict';
const path = require('path'), fs = require('fs');
const E = require('./edificio.js'), Q = require('./quantidades.js'), P = require('./papel.js');
const { f2 } = P, esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const DATA = '31 de dezembro de 2026';
const lista = a => `<ul>${a.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
const tabela = (cab, linhas, num = []) => `<table><tr>${cab.map((c, i) => `<th class="${num.includes(i) ? 'n' : ''}">${esc(c)}</th>`).join('')}</tr>${linhas.map(l => `<tr>${l.map((c, i) => `<td class="${num.includes(i) ? 'n' : ''}">${esc(c)}</td>`).join('')}</tr>`).join('')}</table>`;
const cap = (n, nome, lead, corpo) => `<h2 class="cap ${n ? 'seg' : ''}"><small>${n ? 'Secção ' + n : 'Pressupostos'}</small>${esc(nome)}</h2><p class="lead">${esc(lead)}</p>${corpo}`;
const plat = a => `<div class="caixa"><b>Para a plataforma</b>${lista(a)}</div>`;
const T1 = E.contagens.T1, T2 = E.contagens.T2, N = T1 + T2, QUARTOS = T1 + 2 * T2;

const pres = cap(0, 'O que está decidido antes das especialidades', 'Este documento é o requisito de base para os projetistas e a lista de compras do promotor. As soluções definem a PoliLiving; se o projeto mudar uma, a plataforma ajusta-se.',
  `<section><h3>Pressupostos</h3><dl class="ficha">
  <dt>Edifício</dt><dd>Piso 0 e três pisos, ${N} frações: ${T1} T1 e ${T2} T2. Dois blocos iguais em Pombal; quantidades por bloco.</dd>
  <dt>Modelo</dt><dd>Renda acessível. Cada inquilino paga a sua energia; o fotovoltaico reparte-se por permilagem através da plataforma e baixa a fatura.</dd>
  <dt>Envolvente</dt><dd>Painéis pré-fabricados de betão de 0,20 m com lã de rocha de 100 mm pelo interior; fachadas em Baupanel (variante A) ou betão de 0,20 m (variante B); XPS de 120 mm na cobertura; vidro duplo e estores exteriores. Classe A+ no pré-certificado simulado.</dd>
  <dt>Energia</dt><dd>Tudo elétrico, sem gás: termoacumulador por fração, split na sala, indução, fotovoltaico de ${f2(Q.kwp)} kWp de referência.</dd>
  <dt>Privacidade</dt><dd>Decisão de 6 de dezembro de 2026: as leituras do interior servem só para manutenção e segurança, nunca para ocupação ou hábitos. Sem câmaras, microfones nem sensores de presença. O detalhe de uma fração só abre com alerta ativo ou pedido de manutenção, com motivo escrito, prazo limitado e registo visível ao inquilino.</dd>
  <dt>Regra de ouro</dt><dd>Só protocolos abertos e locais: Modbus RTU e TCP, SunSpec, contactos secos, rede IP do edifício. Nenhum sistema depende da nuvem do fabricante para funcionar ou para ser lido.</dd>
  </dl></section>`);

const term = cap(1, 'Térmica (REH e SCE)', 'Classe A+ confirmada por simulação antes de fixar o fotovoltaico.',
  `<section><h3>Requisitos</h3>${lista(['Classe A+ em todas as frações: é o resultado do pré-certificado simulado de 30 de dezembro com a envolvente dos pressupostos e ' + f2(Q.kwp) + ' kWp. Correr a simulação do projeto antes de fixar a potência e as espessuras.',
    'Estores exteriores nos vãos: com este isolamento o risco real é o sobreaquecimento de verão.', 'Pontes térmicas tratadas: varandas, ligações painel/laje, caixas de estore e ombreiras.',
    'Espaço para o termoacumulador (80 l no T1, 100 l no T2) junto às zonas húmidas, com tabuleiro e esgoto.'])}</section>` +
  plat(['Carregar as necessidades nominais e a classe do pré-certificado como referência para comparar com o consumo real de cada fração.']));

const agua = cap(2, 'Redes de água e drenagem', 'Contadores individuais com leitura remota, termoacumulador por fração e deteção de fugas onde a água está parada.',
  `<section><h3>Requisitos</h3>${lista(['Contador de água individual por fração com saída de impulsos ou rádio, e contador dos serviços comuns.',
    'Termoacumulador elétrico vertical com válvula de segurança, vaso de expansão e tabuleiro com ponto de esgoto; acesso para substituição sem obras.',
    'Drenagem de condensados dos splits ligada à rede com sifão.', 'Cobertura: duas caleiras e tubos de queda acessíveis; pontos para sondas de humidade junto aos ralos e remates.',
    'Opcional, a decidir em projeto: válvula de corte motorizada por fração, comandada pelo alarme de fuga.'])}</section>` +
  plat(['Alarme de fuga imediato ao administrador e ao inquilino (sensor junto ao termoacumulador; segundo sensor sob o lava-loiça em opção).', 'Consumo de água por fração, só em totais, para detetar fugas lentas.']));

const vent = cap(3, 'Ventilação', 'Extração coletiva por coluna, quatro ventiladores na cobertura, nada a trocar dentro das casas.',
  `<section><h3>Requisitos</h3>${lista(['Extração mecânica coletiva: uma coluna por courette, quatro ventiladores de baixa pressão na cobertura, um por coluna de quatro frações, com saída de estado (contacto seco ou Modbus).',
    'Bocas higrorreguláveis na instalação sanitária e na cozinha; entradas de ar autorreguláveis nos caixilhos da sala e dos quartos; ramal individual com válvula antirretorno por fração.',
    'Exaustor de cozinha em recirculação, para não desequilibrar a extração.', 'Registos corta-fogo só onde o projeto de SCIE os exigir.',
    'Sem duplo fluxo com recuperação de calor na base: fica como opção em linha separada; depende de filtros que os inquilinos não trocam.'])}</section>` +
  plat(['Estado de cada ventilador, cruzado com a humidade dos quartos: humidade alta durante várias noites sem extração gera alerta de manutenção.', 'A manutenção faz-se na cobertura; a tarefa da plataforma passa a "Ventiladores e bocas da extração", sem filtros nas casas.']));

const clim = cap(4, 'Climatização', 'Um split na sala, pré-instalação nos quartos, consumo medido.',
  `<section><h3>Requisitos</h3>${lista(['Split mural inverter de cerca de 3,5 kW na sala, classe A++.', 'Pré-instalação nos quartos: tubagem frigorífica, dreno, alimentação e tampa de acabamento; unidade só se a simulação o exigir.',
    'Unidades exteriores na varanda ou na cobertura, com apoios antivibráticos e ruído pelo RRAE.', 'Circuito elétrico dedicado.'])}</section>` +
  plat(['Sem controlo dos splits. Só a leitura do consumo da fração, para detetar avarias e consumos anómalos.']));

const ele = cap(5, 'Instalações elétricas e fotovoltaico', 'Um contador Modbus e um contactor por fração; um barramento RS485 pela coluna; o inversor lido por rede.',
  `<section><h3>Instalação elétrica</h3>${lista(['6,9 kVA monofásicos por fração, quadro e coluna para 10,35 kVA (45 A); circuitos dedicados para termoacumulador, split, placa, forno e máquinas.',
    'No quadro de cada fração: contador de energia Modbus RTU e contactor do termoacumulador comandado pela plataforma. Reservar 6 módulos DIN.',
    'Barramento RS485 (par trançado blindado) em tubo próprio na coluna montante, do quadro de cada fração ao compartimento técnico do átrio.',
    'Quadro de serviços comuns com contador trifásico Modbus e módulo de 8 entradas digitais (elevador, ventiladores, iluminação); descarregadores de sobretensões.',
    'Bastidor técnico no compartimento do átrio com UPS para o mini computador, o switch, o router e o gateway.', 'Se houver estacionamento, verificar a pré-instalação obrigatória para carregamento de veículos elétricos.'])}</section>
  <section><h3>Fotovoltaico</h3>${lista([`Autoconsumo coletivo (Decreto-Lei 15/2022), com comunicação prévia ou registo na DGEG conforme a potência; a entidade gestora pode ser a Poliune ou o condomínio.`,
    'Repartição por permilagem com coeficientes fixos comunicados à E-REDES; a plataforma aplica os mesmos coeficientes em tempo real.',
    `Potência por simulação: ${f2(Q.kwp)} kWp (${Q.modulos} módulos de 450 W) para A+ em todas as frações; até 27,5 kWp pelo ótimo económico do pré-estudo de 28 de dezembro, com um inversor de 25 kW.`,
    'Inversor com Modbus TCP ou SunSpec local; sem baterias na fase 1, com espaço e caminho de cabos reservados.', 'Estrutura lastrada sobre proteção da tela, cálculo ao vento do local, linha de vida na cobertura.'])}</section>` +
  plat(['Os contadores próprios dão os dados em tempo real; a E-REDES só disponibiliza os de 15 minutos no dia seguinte. A partilha oficial usa a E-REDES; a gestão dos termoacumuladores usa os contadores próprios.',
    'Com o comando dos termoacumuladores nas horas de sol, o pré-estudo estima que o autoconsumo sobe de cerca de 53 % para cerca de 81 %.']));

const rede = cap(6, 'ITED e rede técnica', 'Rede da plataforma separada da dos inquilinos, por cabo, com o servidor no edifício.',
  `<section><h3>Requisitos</h3>${lista(['ITED pelo manual em vigor, no mínimo obrigatório.', 'Rede técnica em tubo próprio (VLAN separada): categoria 6 do bastidor do átrio a cada quarto, ao ponto do termoacumulador, ao quadro de serviços comuns, à cobertura (inversor e sensores) e ao quadro de manobras do elevador.',
    'Dois barramentos RS485 Modbus RTU: "energia" (contadores das frações, contador geral, inversor, módulo de entradas) e "edifício" (sondas das fachadas, juntas das lajes e cobertura), cada um dentro do limite de 32 equipamentos por segmento.',
    'Internet dos serviços comuns a cargo do condomínio (fibra, com 4G de reserva se o condomínio quiser); nenhum equipamento de controlo depende da rede dos inquilinos.'])}</section>
  <section><h3>Software no servidor (código aberto)</h3><p>Mosquitto (MQTT) como barramento de mensagens; Node-RED para os drivers Modbus e as regras; TimescaleDB ou InfluxDB para as séries temporais; serviço de sincronização para a nuvem da PoliLiving. O controlo continua a funcionar sem internet.</p></section>`);

const elev = cap(7, 'Elevador', 'Plataforma elevatória da proposta Primelift P25-0991.2 (22 de outubro de 2025): saídas de estado por contactos secos e manutenção trimestral desde o primeiro dia.',
  `<section><h3>Requisitos</h3>${lista(['Plataforma elevatória tipo homelift (Personlift Innova), hidráulica com motor submerso, 450 kg, 6 pessoas, 0,15 m/s, 4 acessos; caixa de 1,60 x 1,80 m, poço de 0,20 m, altura do último piso de 2,66 m, curso de 8,93 m; Diretiva Máquinas 2006/42/CE, Portaria 135/2020 e Decreto-Lei 163/2006 declarados pelo fornecedor.',
    'Cabina de 1,10 x 1,40 m, portas de patamar de 0,80 m, telefone, display, botões em relevo, resgate automático em falta de energia.',
    'Circuito monofásico dedicado no quadro de serviços comuns: 4 cv, In 15 A, Ia 45 A; linha telefónica no quadro de manobras; armário do quadro e central hidráulica no compartimento técnico do átrio.',
    'Garantia de 3 anos; contrato de manutenção trimestral obrigatório, com o custo anual no fundo do condomínio.',
    'Saídas de estado por contactos secos: em serviço, avaria, alarme de cabina; ligam ao módulo de entradas Modbus do quadro de serviços comuns.'])}</section>` +
  plat(['Estado, avarias, tempo fora de serviço e manutenção agendada.']));

const env = cap(8, 'Incêndio, acústica e envolvente', 'O edifício também se mede: humidade nas fachadas, juntas das lajes e cobertura.',
  `<section><h3>Requisitos</h3>${lista(['SCIE: categoria de risco a definir pelo projetista; se houver central de deteção, ligar a saída de alarme e avaria à plataforma, só em leitura.',
    'Acústica (RRAE): ruído dos ventiladores e das unidades exteriores; apoios antivibráticos.',
    'Monitorização da envolvente: sondas de humidade das fachadas (duas por piso), sensores de abertura das juntas das lajes das varandas (um por lado e por laje) e sondas de humidade na cobertura junto aos ralos.',
    'Compilação técnica com inventário de ativos: marca, modelo, número de série, data de instalação e vida útil. É a base do plano de manutenção na plataforma.'])}</section>`);

const compras = cap(9, 'Controladores a comprar', `Quantidades por bloco de ${N} frações. Sem marca nem modelo: descrição por características e protocolo; aceita-se equivalente com o mesmo protocolo.`,
  `<section><h3>Lista</h3>${tabela(['#', 'Item', 'Função', 'Protocolo', 'Qtd.'], [
    ['1', 'Mini computador industrial sem ventoinha (x86, 16 GB, SSD, 2 portas Ethernet)', 'Recolha de dados, regras, comando dos termoacumuladores, API local', 'Ethernet', '1'],
    ['2', 'UPS de 650 VA', 'Autonomia do computador e da rede', 'USB', '1'],
    ['3', 'Router com VLAN (fibra; 4G em opção)', 'Internet dos serviços comuns', 'Ethernet', '1'],
    ['4', 'Switch PoE gerível de 48 portas', 'Rede técnica e alimentação dos sensores', 'Ethernet, PoE', '1'],
    ['5', 'Gateway Modbus TCP com 2 portas RS485', 'Liga os barramentos "energia" e "edifício" ao computador', 'Modbus RTU/TCP', '1'],
    ['6', 'Contador monofásico Modbus, DIN', 'Energia de cada fração', 'Modbus RTU', String(N)],
    ['7', 'Contactor de 25 A com comando por módulo Modbus, DIN', 'Termoacumulador a aquecer nas horas de sol', 'Modbus RTU', String(N)],
    ['8', 'Contador trifásico Modbus, DIN', 'Geral do edifício, no compartimento técnico', 'Modbus RTU', '1'],
    ['9', 'Módulo de 8 entradas digitais Modbus, DIN', 'Elevador, ventiladores e iluminação comum, por contactos secos', 'Modbus RTU', '1'],
    ['10', 'Sensor de temperatura e humidade com ficha RJ45 e PoE', 'Um por quarto: conforto e prevenção de bolores', 'IP, PoE classe 1', String(QUARTOS)],
    ['11', 'Sonda de humidade de fachada', 'Duas por piso, uma por fachada', 'Modbus RTU', '8'],
    ['12', 'Sensor de abertura de junta', 'Bordo das lajes das varandas, um por lado e por laje', 'Modbus RTU', '8'],
    ['13', 'Sonda de humidade de cobertura', 'Junto aos ralos e remates', 'Modbus RTU', '4'],
    ['14', 'Bastidor mural de 9 U com painel de 48 portas', 'Compartimento técnico do átrio', '', '1']], [0, 4])}
  <p class="nota">Opções, em linha separada: sensor de fuga de água junto ao termoacumulador (${N}) e sob o lava-loiça (${N}); sensor da sala e segundo detetor por quarto; servidor de 1 U com 32 GB e discos em espelho, UPS de 1 500 VA e bastidor de 12 U; leitura dos contadores das frações pela porta HAN do contador inteligente do distribuidor em vez do contador próprio. Com todas as opções os pontos PoE passam de ${QUARTOS} para cerca de 71 e é preciso um segundo switch.</p></section>
  <div class="caixa"><b>Exigir nos fornecimentos</b>${lista(['Inversor fotovoltaico: Modbus TCP ou SunSpec aberto, sem bloqueio pela nuvem do fabricante.', 'Ventiladores da extração: saída de estado por contacto seco ou Modbus.', 'Elevador: saídas de estado e de alarme por contactos secos.',
    'Cláusula geral: todo o equipamento de medição ou controlo disponibiliza dados e aceita comandos por protocolo aberto, local e documentado, sem licenças nem subscrições do fabricante.', 'Manutenção: contrato de 2 anos com substituição de sensores e atualizações; stock de reserva de 10 % de cada tipo de sensor.'])}</div>`);

const html = P.documento({
  tipo: 'Requisitos de projeto', titulo: 'Projeto de especialidades e controladores',
  sub: 'O que cada especialidade deve prever e o que o promotor compra para ligar o edifício à plataforma PoliLiving.',
  capaImg: path.join(P.RAIZ, 'docs/media/cobertura-g.webp'),
  campos: [['Frações', `${T1} T1 e ${T2} T2`], ['Fotovoltaico', `${f2(Q.kwp)} kWp de referência`], ['Sensores nas casas', `${QUARTOS}, por cabo`], ['Data', DATA]],
  aviso: 'Substitui a versão de 1 de dezembro de 2026. Documento de trabalho interno; as quantidades confirmam-se no projeto de execução.',
  corpo: pres + term + agua + vent + clim + ele + rede + elev + env + compras + `<p class="assina">PoliLiving, ${DATA}. Fontes: geometria mestre do projeto, pré-certificado energético simulado e caderno de encargos de 30 de dezembro de 2026, pré-estudo 3 (ITED e rede da plataforma) e pré-estudo 6 (fotovoltaico) de 28 de dezembro de 2026.</p>`,
}).replace('</style>', 'h2.cap.seg{margin-top:9mm;break-after:avoid}section{margin-top:4.5mm}td,th{font-size:2.75mm}dl.ficha{grid-template-columns:34mm 1fr}</style>');
P.verificar(html.replace(/data:[^"')]+/g, ''));
const alvo = path.join(P.RAIZ, 'trabalho/documentos/PoliLiving-especialidades-e-controladores.pdf');
P.pdf(html, alvo).then(n => console.log(`${alvo}: ${n} páginas`));
