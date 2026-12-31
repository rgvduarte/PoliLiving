/* Briefing para os projetos de especialidades de um edifício PoliLiving: a linha de orientação que o promotor entrega aos
   projetistas (solução regulamentar de menor custo de construção, projeto e manutenção), com as decisões do cliente de
   dezembro de 2026 e o anexo da infraestrutura para a plataforma. Substitui a versão de 1 de dezembro de 2026.
     node tools/obra/docs/gerar-briefing.js   escreve trabalho/documentos/PoliLiving-briefing-especialidades.pdf */
'use strict';
const path = require('path'), fs = require('fs');
const E = require('./edificio.js'), Q = require('./quantidades.js'), P = require('./papel.js');
const { f2 } = P, esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const DATA = '31 de dezembro de 2026';
const lista = a => `<ul>${a.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
const tabela = (cab, linhas) => `<table><tr>${cab.map(c => `<th>${esc(c)}</th>`).join('')}</tr>${linhas.map(l => `<tr>${l.map(c => `<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</table>`;
const cap = (n, nome, lead, corpo) => `<h2 class="cap ${n ? 'seg' : ''}"><small>${n ? 'Secção ' + n : 'Enquadramento'}</small>${esc(nome)}</h2><p class="lead">${esc(lead)}</p>${corpo}`;
const bloco = (ref, evitar, validar) => `<section><h3>Solução de referência</h3>${lista(ref)}</section>` +
  (evitar ? `<section><h3>A evitar</h3>${lista(evitar)}</section>` : '') +
  (validar ? `<div class="caixa"><b>A validar pelo projetista</b>${lista(validar)}</div>` : '');
const N = E.contagens.T1 + E.contagens.T2;

const enq = cap(0, 'Um critério: a solução regulamentar de menor custo', 'Este briefing dá a linha de orientação para todas as especialidades. O custo conta-se três vezes: construção, projeto e manutenção, porque o promotor mantém o edifício durante pelo menos 25 anos. As soluções indicadas são a base de partida; se houver alternativa mais económica que cumpra a regulamentação, proponha-a em linha separada.',
  `<section><h3>Dados de partida</h3><dl class="ficha">
  <dt>Promotor</dt><dd>Poliune Solid Works, Lda., com a marca PoliLiving</dd>
  <dt>Uso</dt><dd>Habitação para arrendamento acessível, entregue chave na mão ao município</dd>
  <dt>Edifício</dt><dd>Piso 0 e três pisos, ${N} frações: ${E.contagens.T1} T1 e ${E.contagens.T2} T2 (a fração reduzida do piso 0 conta como T1). Sem cave, sem garagem.</dd>
  <dt>Local</dt><dd>Pombal; dois blocos iguais no projeto em curso. Os totais pedem-se por bloco.</dd>
  <dt>Sistema construtivo</dt><dd>Empenas, núcleo e parede central em painéis pré-fabricados de betão de 0,20 m; lajes alveolares; fachadas recuadas em painel Baupanel (variante A) ou em painel de betão de 0,20 m (variante B). Sem roços nem furação em obra: atravessamentos e embebidos definidos em projeto.</dd>
  <dt>Envolvente</dt><dd>Lã de rocha de 100 mm pelo interior das paredes pesadas, XPS de 120 mm na cobertura, caixilharia de alumínio com corte térmico e vidro duplo, estores exteriores manuais. São os valores do pré-certificado simulado (classe A+); só se reduzem se a simulação do projetista mantiver a classe.</dd>
  <dt>Energia</dt><dd>Edifício todo elétrico, sem gás. Termoacumulador elétrico por fração, ar condicionado na sala, placa de indução, fotovoltaico partilhado na cobertura.</dd>
  <dt>Plataforma</dt><dd>Servidor local no edifício, sensores por cabo, protocolos abertos. O projeto prevê só a infraestrutura (anexo); os equipamentos são fornecidos pelo promotor.</dd>
  </dl></section>
  <section><h3>Princípios de custo</h3>${lista([
    'Mínimo regulamentar: cumprir sem reforços nem sobredimensionamentos que ninguém pediu.',
    'Repetição: os mesmos fogos-tipo, equipamentos e pormenores em todo o edifício e nos dois blocos.',
    'Prumadas alinhadas: cozinhas e instalações sanitárias sobrepostas, duas courettes junto ao núcleo, cada uma a servir dois fogos por piso.',
    'Sistemas individuais por fração; sem redes coletivas de água quente, climatização ou gás.',
    'Materiais correntes: PEX ou multicamada na água, PVC nos esgotos, cabo e aparelhagem de gama corrente.',
    'Equipamentos de mercado com marca de referência "ou equivalente", para haver concorrência de preços.',
    'Pré-fabricação: tudo o que atravessa lajes ou painéis fica cotado em desenho antes do fabrico.'])}</section>`);

const agua = cap(1, 'Abastecimento de água e água quente', 'Rede direta, troços curtos e um termoacumulador por fração. A plataforma manda aquecer nas horas de sol.',
  bloco(['Abastecimento direto da rede pública, sem grupo hidropressor, se a pressão do ramal o permitir.',
    'Bateria de contadores no piso 0, se a entidade gestora o aceitar; contador individual por fração com leitura remota ligada à plataforma, e contador dos serviços comuns.',
    'Distribuição em PEX multicamada com coletor por fração, traçados curtos e diretos; água quente isolada com 25 mm.',
    `Termoacumulador elétrico vertical de 80 l no T1 e 100 l no T2 (${E.contagens.T1} e ${E.contagens.T2} unidades), classe de perdas estáticas Qpr abaixo de 1 kWh por dia, junto às zonas húmidas, com válvula de segurança, vaso de expansão, tabuleiro com esgoto e acesso para substituição sem obras.`,
    'Circuito elétrico próprio do termoacumulador com contactor comandado pela plataforma, para aquecer nas horas de produção fotovoltaica (ver eletricidade).',
    'Sem rede de retorno nem recirculação: os troços são curtos.'],
  ['Grupo hidropressor, se a pressão da rede o dispensar.', 'Água quente centralizada, bombas de calor de água quente, solar térmico e caldeiras: decisão do promotor de dezembro de 2026, só fotovoltaico.', 'Redes de recirculação de água quente.'],
  ['Pressão disponível no ramal, a pedir à entidade gestora.', 'Localização dos contadores pelo regulamento municipal.', 'Válvula misturadora termostática à saída do termoacumulador, se o projetista a entender necessária com a temperatura de armazenamento escolhida.']));

const dren = cap(2, 'Drenagem de águas residuais e pluviais', 'Separativa e gravítica, com as instalações sanitárias encostadas às prumadas.',
  bloco(['Sistema separativo, escoamento gravítico, sem bombagem.', 'Um tubo de queda por prumada, em PVC série B, com ventilação primária prolongada à cobertura; ventilação secundária só onde o regulamento obrigar.',
    'Ramais curtos; sifões acessíveis; drenagem de condensados dos splits ligada à rede com sifão.', 'Pluviais com duas caleiras na cobertura e o menor número de tubos de queda que a cobertura permita, com caixas de pé de tubo e grelhas nas varandas; destino conforme a Câmara exigir.'],
  ['Estações elevatórias e cotas de soleira que as obriguem.', 'Ventilação secundária generalizada sem necessidade regulamentar.'],
  ['Cota do coletor público face à soleira, para garantir o escoamento gravítico.', 'Exigências municipais para as pluviais: retenção, infiltração ou ligação à rede.']));

const vent = cap(3, 'Ventilação e ar condicionado', 'Extração coletiva por coluna, com quatro ventiladores na cobertura, e um split por casa, na sala.',
  bloco(['Ventilação: extração mecânica coletiva, uma coluna de Ø 160 a 200 mm por courette, quatro ventiladores de baixa pressão na cobertura com saída de estado para a plataforma; bocas higrorreguláveis na instalação sanitária e na cozinha; entradas de ar autorreguláveis nos caixilhos da sala e dos quartos.',
    'Caudal de projeto de 0,6 renovações por hora (base do pré-certificado). Se o projetista mostrar que 0,5 renovações por hora com bocas autorreguláveis cumpre e mantém a classe, apresenta a diferença de custo.',
    'Exaustor de cozinha em recirculação, sem conduta própria, para não desequilibrar a extração.',
    'Climatização: um split mural inverter de cerca de 3,5 kW na sala de cada fração, classe A++; pré-instalação nos quartos (tubagem, dreno, alimentação e tampa), sem unidade.',
    'Unidades exteriores na varanda ou na cobertura, com apoios antivibráticos e ruído compatível com o RRAE; circuito elétrico dedicado e medido.'],
  ['Ventilação de duplo fluxo com recuperação de calor (fica como opção em linha separada, se o projetista a quiser mostrar).', 'Sistemas centralizados, piso radiante, radiadores e condutas de ar para climatização.', 'Splits em todos os compartimentos, salvo se o REH o exigir.'],
  ['Registos corta-fogo estritamente necessários nos atravessamentos, pelo projeto de SCIE.', 'Localização das unidades exteriores compatível com a arquitetura e com o fotovoltaico na cobertura.']));

const ele = cap(4, 'Instalações elétricas e fotovoltaico', 'Monofásico por fração, serviços comuns num só contador e uma unidade de autoconsumo coletivo na cobertura.',
  bloco([`Alimentação monofásica por fração: 6,9 kVA contratados, coluna e quadro para 10,35 kVA (45 A), para subir a potência sem obras; ${N} entradas no quadro de colunas do compartimento técnico do átrio.`,
    'Circuitos pelas RTIEBT, dedicados para o termoacumulador, o split da sala, a pré-instalação de cada quarto, a placa de indução (limitada a 3,7 kW se o projetista o aceitar), o forno e as máquinas; dois diferenciais de 30 mA tipo A por quadro.',
    'Quadro de fração de gama corrente com reserva de 6 módulos DIN para o contador Modbus e o contactor do termoacumulador, fornecidos pelo promotor (ver anexo).',
    'Quadro de serviços comuns com contador trifásico: elevador, ventiladores da extração, iluminação comum com detetores de presença, bastidor técnico e videoporteiro.',
    `Fotovoltaico em autoconsumo coletivo (Decreto-Lei 15/2022), partilhado por permilagem através da plataforma. Potência a fixar por simulação: ${f2(Q.kwp)} kWp dão classe A+ a todas as frações no pré-certificado simulado; o ótimo económico do pré-estudo de 28 de dezembro foi 27,5 kWp com um inversor de 25 kW. Estrutura lastrada sobre proteção da tela, sem furar a impermeabilização; inversor com Modbus TCP ou SunSpec local.`],
  ['Alimentações trifásicas às frações.', 'Domótica, KNX e equipamentos de controlo proprietários.', 'Baterias nesta fase: deixar espaço e caminho de cabos.'],
  ['Potência por fração com indução, termoacumulador e split em simultâneo.', 'Pré-instalação para carregamento de veículos elétricos, se houver estacionamento.', 'Área útil da cobertura para o fotovoltaico, descontadas as unidades exteriores, os ventiladores e os corredores de manutenção.']));

const ited = cap(5, 'Telecomunicações e rede técnica', 'O mínimo do Manual ITED, mais um tubo próprio para a rede da plataforma.',
  bloco(['Projeto ITED pelo manual em vigor, no mínimo obrigatório, sem reforços; ATE no compartimento técnico do átrio, ATE superior junto à saída da cobertura.',
    'Rede técnica do promotor em tubo separado da ITED: um ponto categoria 6 por quarto (sensor), um junto ao termoacumulador, do quadro de serviços comuns, da cobertura (inversor e sensores) e do quadro de manobras do elevador até ao bastidor do átrio.',
    'Acesso à internet dos serviços comuns a cargo do condomínio; o servidor funciona sem internet e sincroniza quando ela volta.'],
  null, ['Se o compartimento técnico do átrio conta como sala técnica para o ITED; se sim, encurta a rede individual.']));

const elev = cap(6, 'Elevador', 'Decidido: a plataforma elevatória da proposta Primelift P25-0991.2, de 22 de outubro de 2025. O projeto desenha a caixa à volta dela.',
  bloco(['Plataforma elevatória tipo homelift (modelo Personlift Innova, catálogo Eleser), hidráulica com central de motor submerso, 450 kg, 6 pessoas, 0,15 m/s, 4 acessos pelo mesmo lado, manobra automática universal, resgate automático em falta de energia, válvula de paraquedas, telefone e display.',
    'Caixa de 1,60 x 1,80 m, poço de 0,20 m, altura do último piso de 2,66 m, curso de 8,93 m, pistão de uma só peça com cerca de 4,67 m.',
    'Cabina de 1,10 x 1,40 m (Decreto-Lei 163/2006), portas de patamar telescópicas de duas folhas de 0,80 m, porta de cabina telescópica em inox com célula.',
    'Alimentação monofásica dedicada do quadro de serviços comuns: motor de 4 cv, In 15 A, Ia 45 A; linha telefónica no quadro de manobras; iluminação da caixa.',
    'Armário do quadro de manobras (0,40 x 0,26 x 0,50 m) e central hidráulica (0,68 x 0,31 x 0,75 m) no compartimento técnico do átrio, com ventilação.',
    'Diretiva Máquinas 2006/42/CE e Portaria 135/2020; o fornecedor declara conformidade com o Decreto-Lei 163/2006. Garantia de 3 anos; manutenção trimestral.',
    'Saídas de estado por contactos secos para a plataforma: em serviço, avaria, alarme.'],
  ['Ascensores pela EN 81-20/50: mais caros, com mais poço e mais folga superior; só se o licenciamento recusar a plataforma elevatória.'],
  ['A transição do piso 0 e a furação da laje de cobertura seguem o plano de instalação do fornecedor; pedir o plano antes de fabricar os painéis do núcleo.', 'Cota do poço (0,20 m) na laje de fundação e a passagem da tubagem hidráulica da central à caixa.']));

const scie = cap(7, 'Incêndio, térmica e acústica', 'Categoria de risco mais baixa, classe A+ confirmada por simulação e soluções acústicas correntes.',
  bloco(['SCIE: utilização-tipo I com altura de 9,72 m, 2.ª categoria de risco a confirmar; meios de primeira intervenção e sinalética no mínimo regulamentar; estrutura R60 e portas das frações EI30 C.',
    'Térmica (REH/SCE): classe A+ como objetivo, atingida no pré-certificado simulado com a envolvente dos dados de partida e o fotovoltaico; estores exteriores nos vãos; pontes térmicas tratadas nas varandas, nas ligações painel/laje e nas caixas de estore.',
    'Acústica (RRAE): soluções correntes; parede central dupla com lã de rocha; atenção ao ruído dos ventiladores e das unidades exteriores.'],
  null, ['Simular a classe antes de fechar a potência fotovoltaica e as espessuras de isolamento. Se A+ se mantiver com menos, reduzir e dizer quanto se poupa.']));

const entreg = cap(8, 'Coordenação e entregáveis', 'Tudo cotado, tudo medido e as alternativas com o custo ao lado.',
  `<section><h3>O que se pede a cada especialidade</h3>${lista(['Traçados coordenados com a arquitetura e entre si; atravessamentos nas lajes pré-fabricadas e embebidos nos painéis cotados em desenho.',
    'Mapas de quantidades com medições por especialidade, compatíveis com o mapa do promotor (17 capítulos).', 'Cadernos de encargos com marcas de referência "ou equivalente".',
    'Nota de custos por especialidade, com as alternativas mais baratas avaliadas e as razões das escolhas.', 'Lista dos pontos regulamentares que condicionam o custo, para decisão do promotor antes do licenciamento.'])}</section>`);

const anexo = cap(9, 'Anexo: infraestrutura para a plataforma', 'Os equipamentos são fornecidos e instalados pelo promotor. Ao projeto pede-se só a infraestrutura, para não haver roços nem alterações em obra.',
  `<section><h3>O que prever no projeto</h3>${tabela(['Onde', 'O que prever'], [
    ['Quadro de cada fração', 'Reserva de 6 módulos DIN: contador de energia Modbus e contactor do termoacumulador comandado pela plataforma.'],
    ['Coluna montante', 'Tubo dedicado para um barramento RS485 (par trançado blindado) do quadro de cada fração ao compartimento técnico do átrio.'],
    ['Quadros de serviços comuns', 'Espaço para o contador trifásico, um módulo de entradas digitais (elevador e iluminação comum) e a ligação ao barramento.'],
    ['Compartimento técnico do átrio', 'Bastidor mural de 9 U com tomada protegida e ventilação: mini computador industrial, switch PoE, router, UPS e gateway Modbus TCP.'],
    ['Quartos', 'Um ponto categoria 6 por quarto, em tubo Ø 20 mm embebido, para o sensor de temperatura e humidade alimentado por PoE; sem câmaras nem sensores de presença.'],
    ['Termoacumulador e lava-loiça', 'Ponto categoria 6 junto ao termoacumulador para o sensor de fuga de água (opção), e tubo até ao módulo do lava-loiça.'],
    ['Fachadas, lajes e cobertura', 'Caminho para um barramento RS485 próprio: sondas de humidade das fachadas (duas por piso), sensores de abertura das juntas das lajes (um por lado e por laje) e da cobertura.'],
    ['Cobertura', 'Ponto categoria 6 e alimentação para o inversor fotovoltaico; acesso pela rede técnica.'],
    ['Elevador e ventiladores', 'Ligação das saídas de estado ao módulo de entradas do quadro de serviços comuns.']])}</section>
  <div class="caixa"><b>Requisito de compatibilidade nos cadernos de encargos</b>${lista(['Inversor fotovoltaico com Modbus TCP ou SunSpec local.', 'Ventiladores da extração com saída de estado (contacto seco ou Modbus).', 'Elevador com saídas de estado por contactos secos.', 'Nenhum equipamento de medição ou controlo pode depender da nuvem do fabricante, de licenças ou de subscrições para ser lido ou comandado.'])}</div>`);

const html = P.documento({
  tipo: 'Briefing ao projetista', titulo: 'Briefing para os projetos de especialidades',
  sub: 'Edifício de habitação de renda acessível em Pombal. Linhas de orientação para as soluções regulamentares de menor custo, com as decisões do promotor de dezembro de 2026.',
  capaImg: path.join(P.RAIZ, 'docs/media/capa-g.webp'),
  campos: [['Frações', `${E.contagens.T1} T1 e ${E.contagens.T2} T2`], ['Energia', 'Tudo elétrico, classe A+'], ['Contacto', 'Gonçalo Duarte, goncalo.duarte@poliune.pt'], ['Data', DATA]],
  aviso: 'Substitui o briefing de 1 de dezembro de 2026. Documento do promotor para os projetistas; o que está "a validar" fica para o projeto de execução.',
  corpo: enq + agua + dren + vent + ele + ited + elev + scie + entreg + anexo + `<p class="assina">PoliLiving, ${DATA}. Fontes: geometria mestre do projeto, pré-certificado energético simulado e pack de especialidades de 30 de dezembro de 2026, pré-estudos de especialidades de 28 de dezembro de 2026.</p>`,
}).replace('</style>', 'h2.cap.seg{margin-top:8mm;break-after:avoid}section{margin-top:3.8mm}td,th{font-size:2.7mm}dl.ficha{grid-template-columns:34mm 1fr}p.assina{margin-top:3mm}</style>');
P.verificar(html.replace(/data:[^"')]+/g, ''));
const alvo = path.join(P.RAIZ, 'trabalho/documentos/PoliLiving-briefing-especialidades.pdf');
P.pdf(html, alvo).then(n => console.log(`${alvo}: ${n} páginas`));
