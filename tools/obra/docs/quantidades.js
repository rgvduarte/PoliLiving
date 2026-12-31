/* Mapa de quantidades de um edifício PoliLiving (16 habitações), medido sobre a geometria mestre e as decisões do cliente.
   Só o edifício: fundações superficiais até 0,70 m, sem arruamentos, sem movimentação de terras além das fundações, sem ramais,
   taxas nem licenças. O passeio e o estacionamento em frente ficam fora deste mapa. Sem preços: as colunas de preço unitário e total
   ficam em branco para o concorrente preencher. Equipamentos como na folha publicada (dezembro de 2026): ar condicionado na sala,
   pré-instalação nos quartos, termoacumulador, sem gás, placa de indução, forno, máquinas de lavar loiça e roupa, fotovoltaico,
   plataforma, sensores por cabo e elevador. */
'use strict';
const E = require('./edificio.js'), OBRA = require('./obra.js');
const r = (v, d = 1) => Math.round(v * 10 ** d) / 10 ** d;
const A = E.areas, C = E.contagens, T = E.tipos, N = E.fracoes.length;
const nT1 = C.T1, nT2 = C.T2, PD = E.dimensoes.peDireito, pisos = E.pisos;

/* medições auxiliares */
const implantacao = A.implantacao;                                   /* 345 m² com as varandas */
const escavacao = implantacao * 0.7;                                 /* profundidade máxima de 0,70 m */
const lajesElevadas = 3 * (A.lajePiso + A.lajeVarandas) + A.cobertura + A.coberturaVarandas;
const paredesPre = A.empenas + A.nucleoParedes + A.paredeCentral;
const empenaInterior = 2 * E.dimensoes.interior.z * PD * pisos;       /* face interior das empenas, por piso e lado */
const nucleoInterior = E.fracoes.reduce((s, f) => s + f.nucleo, 0);   /* paredes das frações para a circulação comum */
const centralInterior = 2 * (8.8 - 1.4) * PD * pisos;                 /* parede entre T1 e T2, nas duas faces */
const divisorias = nT1 * 14.6 * PD + nT2 * 22.0 * PD;                 /* estimativa linear a partir das plantas (T1 14,6 m, T2 22,0 m) */
const rodape = nT1 * 60 + nT2 * 80.6 + pisos * 24;                    /* perímetros das divisões e circulação comum */
const circulacao = (A.nucleo - 2.4 * 1.7 - 2.6 * 5.4) * pisos;        /* núcleo menos a caixa do elevador e a escada */
const pavimentoInterior = A.ApTotal + circulacao;
const paredesPintar = rodape * PD;                                     /* paredes interiores, duas faces já contadas nos perímetros */
const tetos = A.ApTotal + circulacao;
const guardas = 2 * E.dimensoes.exterior.x * 4;                        /* varandas dos pisos 1 a 3 e platibanda da cobertura */
const postes = C.postes, alturaPoste = 13.98 + 0.205;
const perimetroCob = 2 * (E.dimensoes.exterior.x + E.dimensoes.exterior.z);
const vaos = C.vaos, portasInt = nT1 * 3 + nT2 * 4, quartos = C.quartos;
const modulos = Math.ceil(21 / 0.45), kwp = r(modulos * 0.45, 2);

/* um: m², m³, m, un, kg, vg (valor global) */
const CAP = [
  ['01', 'Estaleiro e trabalhos preparatórios', [
    ['Montagem, manutenção e desmontagem do estaleiro, com vedação, instalações sociais, grua móvel para a montagem dos pré-fabricados e ligações provisórias de água e eletricidade', 'vg', 1],
    ['Implantação topográfica do edifício e controlo de cotas durante a obra', 'vg', 1],
    ['Plano de segurança e saúde em obra, coordenação de segurança e compilação técnica', 'vg', 1],
    ['Telas finais, manual de utilização e manutenção do edifício e fichas dos equipamentos entregues à plataforma', 'vg', 1],
  ]],
  ['02', 'Movimento de terras (só fundações)', [
    ['Decapagem da terra vegetal na área de implantação, 0,20 m, com depósito em obra para reutilização', 'm²', r(implantacao)],
    ['Escavação em terreno de qualquer natureza para fundações superficiais, profundidade máxima 0,70 m, incluindo regularização do fundo', 'm³', r(escavacao)],
    ['Aterro com material da própria escavação, compactado em camadas de 0,30 m', 'm³', r(escavacao * 0.35)],
    ['Transporte a vazadouro licenciado do material sobrante', 'm³', r(escavacao * 0.65 * 1.25)],
  ]],
  ['03', 'Fundações e estrutura', [
    ['Betão de limpeza C12/15, 0,05 m, sob as fundações', 'm²', r(implantacao)],
    ['Ensoleiramento geral em betão armado C30/37 XC2, 0,40 m, incluindo cofragem de bordo e cura; aço A500 NR medido à parte', 'm³', r(implantacao * 0.4)],
    ['Aço A500 NR em varão nas fundações, cortado, dobrado e colocado', 'kg', r(implantacao * 0.4 * 85, 0)],
    ['Filme de polietileno e camada de brita 0,15 m sob o ensoleiramento', 'm²', r(implantacao)],
    ['Painéis de parede pré-fabricados em betão armado C40/50, 0,20 m, com acabamento liso de molde nas empenas (juntas verticais à vista), paredes do núcleo e parede central, incluindo ligações metálicas, selagem das juntas e montagem com grua', 'm²', r(paredesPre)],
    ['Lajes alveolares pré-esforçadas 0,25 m com camada de compressão de 0,05 m em betão C30/37 e malha electrossoldada, pisos 1 a 3 e cobertura, varandas incluídas', 'm²', r(lajesElevadas)],
    ['Escada pré-fabricada em betão armado, dois lanços por piso, com patamares', 'un', pisos - 1],
    ['Lintel e maciço de fundação da caixa do elevador, com poço de 0,20 m', 'vg', 1],
    ['Postes contínuos em alumínio anodizado natural, secção 65 x 65 mm, do chão à cobertura, fixados a cada laje', 'm', r(postes * alturaPoste)],
    ['Guarda das varandas e platibanda da cobertura em barras verticais de alumínio anodizado natural, altura 1,10 m, fixada aos postes', 'm', r(guardas)],
    ['Laje de piso do alpendre, patamar e rampa de acesso em betão armado, com acabamento antiderrapante e corrimão', 'vg', 1],
  ]],
  ['04', 'Fachadas', OBRA.fachada === 'B' ? [
    ['Fachada em painel pré-fabricado de betão de 0,20 m, C40/50, acabamento liso de molde, juntas verticais seladas, incluindo ligações às lajes e às empenas e os vãos cofrados', 'm²', r(A.fachadaOpaca)],
    ['Pintura exterior das fachadas com tinta acrílica branca mate, primário e duas demãos', 'm²', r(A.fachadaOpaca)],
    ['Vergas e ombreiras dos vãos no próprio painel, com pingadeira e peitoril em alumínio', 'm', r(vaos * (0.9 + 2 * 2.6))],
  ] : [
    ['Fachada em painel Baupanel: núcleo de EPS 120 mm com malhas de aço electrossoldadas, 40 mm de microbetão projetado em cada face, incluindo reforços nos vãos, ligações às lajes e acabamento talochado para pintura', 'm²', r(A.fachadaOpaca)],
    ['Pintura exterior das fachadas com tinta acrílica branca mate, primário e duas demãos', 'm²', r(A.fachadaOpaca)],
    ['Vergas e ombreiras dos vãos em microbetão, com pingadeira e peitoril em alumínio', 'm', r(vaos * (0.9 + 2 * 2.6))],
    ['Variante B, em alternativa ao painel Baupanel (não somar): painel pré-fabricado de betão 0,20 m com acabamento liso, isolamento pelo interior medido no capítulo 06', 'm²', r(A.fachadaOpaca), 'alternativa'],
  ]],
  ['05', 'Cobertura', [
    ['Camada de forma em betão leve, pendente mínima 1,5 %, espessura média 0,08 m', 'm²', r(A.cobertura + A.coberturaVarandas)],
    ['Impermeabilização com duas telas asfálticas APP (4 kg/m² cada), a segunda com acabamento de xisto branco à vista, incluindo remates nas platibandas, tubos de queda e soleiras', 'm²', r(A.cobertura + A.coberturaVarandas)],
    ['Isolamento térmico em XPS 120 mm (λ 0,036 W/m°C), sobre a impermeabilização (cobertura invertida), com geotêxtil de separação e lastro de godo lavado 16/32, 0,05 m', 'm²', r(A.cobertura)],
    ['Remate perimetral da cobertura em chapa de alumínio anodizado natural, desenvolvimento 0,50 m', 'm', r(perimetroCob)],
    ['Tubos de queda em alumínio Ø 100 mm, do ralo da cobertura à caixa de pé de tubo', 'un', 6],
    ['Ralos de cobertura com grelha e ladrões', 'un', 8],
    ['Bases de apoio dos módulos fotovoltaicos e dos equipamentos exteriores, em betão, sem perfurar a impermeabilização', 'vg', 1],
  ]],
  ['06', 'Isolamento e revestimento interior das paredes pesadas', [
    ['Lã de rocha 100 mm (λ 0,035 W/m°C) em estrutura metálica e gesso cartonado 12,5 mm, pela face interior das empenas', 'm²', r(empenaInterior)],
    ['Lã de rocha 60 mm em estrutura metálica e gesso cartonado 12,5 mm, nas paredes das frações para a circulação comum', 'm²', r(nucleoInterior)],
    ['Lã de rocha 40 mm e gesso cartonado 12,5 mm nas duas faces da parede central entre o T1 e o T2 (isolamento acústico)', 'm²', r(centralInterior)],
    OBRA.fachada === 'B' ? ['Lã de rocha 100 mm (λ 0,035 W/m°C) em estrutura metálica e gesso cartonado 12,5 mm, pela face interior das fachadas de betão pré-fabricado', 'm²', r(A.fachadaOpaca)]
      : ['Variante B (não somar): acrescentar lã de rocha 100 mm e gesso cartonado 12,5 mm pela face interior das fachadas', 'm²', r(A.fachadaOpaca), 'alternativa'],
  ]],
  ['07', 'Divisórias interiores', [
    ['Divisórias em gesso cartonado duplo em cada face, estrutura de 48 mm com lã de rocha 40 mm, placas hidrófugas nas instalações sanitárias e cozinhas, incluindo reforços para móveis e loiças (estimativa a partir das plantas: 14,6 m no T1, 22,0 m no T2)', 'm²', r(divisorias)],
    ['Armários e arrumos técnicos do átrio e dos patamares em gesso cartonado, com portas', 'vg', 1],
  ]],
  ['08', 'Vãos exteriores e interiores', [
    ['Porta de sacada em alumínio anodizado natural com corte térmico, 0,90 x 2,60 m, uma folha de batente, vidro duplo baixo-emissivo 4-16 argon-4 (Uw ≤ 1,8 W/m²°C, g⊥ 0,62), grelha de admissão de ar autorregulável no aro, soleira e peitoril', 'un', vaos],
    ['Estore exterior de réguas de alumínio termolacado cor clara, acionamento manual por fita, caixa isolada', 'un', vaos],
    ['Porta de entrada do edifício em alumínio anodizado natural, 1,20 x 2,60 m, vidro laminado de segurança, mola e fechadura elétrica ligada ao videoporteiro', 'un', 1],
    ['Porta de entrada das frações, EI30 e 35 dB, folha lacada branca 0,90 x 2,10 m, aro metálico, fechadura de segurança e óculo', 'un', N],
    ['Porta interior lisa lacada branca 0,80 x 2,10 m (0,90 m na instalação sanitária acessível), aro e guarnições, ferragens em inox', 'un', portasInt],
    ['Portas técnicas dos armários dos contadores, do quadro geral e do arrumo da cobertura, metálicas lacadas', 'un', 4],
  ]],
  ['09', 'Revestimentos e pinturas', [
    ['Pavimento em grés porcelânico mate 60 x 60 cm cinza claro, 8,5 mm, R10, assente com cimento-cola C2 sobre betonilha autonivelante de 0,05 m, juntas de 2 mm', 'm²', r(pavimentoInterior)],
    ['Rodapé em PVC branco 10 cm, colado, com cantos e topos', 'm', r(rodape)],
    ['Revestimento cerâmico branco 30 x 60 cm nas paredes do duche até 2,20 m, com perfis de remate', 'm²', r(N * 7)],
    ['Pintura interior de paredes com tinta branca mate lavável, primário e duas demãos, sobre gesso cartonado barrado', 'm²', r(paredesPintar)],
    ['Pintura interior de tetos com tinta branca mate, duas demãos, sobre laje alveolar regularizada', 'm²', r(tetos)],
    ['Pavimento das varandas e do alpendre em betonilha afagada com revestimento epóxi antiderrapante e pendente para o exterior', 'm²', r(A.varandasTotal)],
    ['Degraus e patamares da escada comum em grés porcelânico com faixa antiderrapante', 'un', (pisos - 1) * 18],
  ]],
  ['10', 'Cozinhas e instalações sanitárias', [
    ['Móveis de cozinha inferiores e superiores com frentes lisas em cinza claro, módulo do lava-loiça hidrófugo, puxadores embutidos (T1 2,40 m, T2 3,00 m de frente)', 'm', r(nT1 * 2.4 + nT2 * 3.0)],
    ['Bancada em laminado compacto cor cimento 12 mm, com rodabancada e recorte para a placa e o lava-loiça', 'm', r(nT1 * 2.4 + nT2 * 3.0)],
    ['Lava-loiça em inox de uma cuba com escorredor e torneira monocomando cromada', 'un', N],
    ['Placa de indução de quatro zonas, encastrada', 'un', N],
    ['Forno elétrico multifunções de medida normalizada 60 cm, encastrado', 'un', N],
    ['Máquina de lavar loiça de encastrar, 60 cm, linha Candy, Hisense ou Jocel, classe de eficiência energética E ou melhor', 'un', N],
    ['Máquina de lavar roupa, 7 a 8 kg, linha Candy, Hisense ou Jocel, no lugar previsto na planta', 'un', N],
    ['Sanita compacta de descarga dupla com tampo de queda amortecida', 'un', N],
    ['Lavatório suspenso com meia coluna e torneira monocomando cromada com rótulo A de eficiência hídrica', 'un', N],
    ['Base de duche cerâmica branca antiderrapante classe C3, 0,90 x 1,20 m, com válvula e resguardo de vidro temperado 8 mm de uma folha fixa', 'un', N],
    ['Torneira de duche monocomando cromada com chuveiro de mão de rótulo A de eficiência hídrica e suporte deslizante', 'un', N],
    ['Espelho, toalheiros, porta-rolos e acessórios em inox', 'un', N],
  ]],
  ['11', 'Redes de águas e esgotos', [
    ['Ramal interior e contador totalizador do edifício, com bateria de contadores por fração no armário do átrio', 'un', 1],
    ['Contador de água individual por fração, com leitura remota ligada à plataforma', 'un', N],
    ['Coluna montante de água fria em PPR ou multicamada, isolada, do armário dos contadores aos pisos', 'm', r(4 * 14)],
    ['Rede interior de água fria e quente por fração em PEX multicamada, com isolamento de 25 mm na água quente, coletor por fração e torneiras de corte', 'un', N],
    ['Termoacumulador elétrico de 80 l (T1), classe de perdas estáticas Qpr < 1 kWh/24h, com válvula de segurança e vaso de expansão', 'un', nT1],
    ['Termoacumulador elétrico de 100 l (T2), classe de perdas estáticas Qpr < 1 kWh/24h, com válvula de segurança e vaso de expansão', 'un', nT2],
    ['Rede de esgotos domésticos por fração em PVC, com sifões, ventilação secundária e ligação à coluna', 'un', N],
    ['Colunas de esgoto doméstico em PVC Ø 110 mm, com ventilação até à cobertura', 'm', r(4 * 16)],
    ['Rede enterrada de esgotos domésticos sob o ensoleiramento, caixas de visita e câmara de ramal à saída do lote', 'vg', 1],
    ['Rede de águas pluviais da cobertura e das varandas, caixas de pé de tubo e ligação à saída do lote', 'vg', 1],
    ['Ponto de água e esgoto para a máquina de lavar roupa e para a máquina de lavar loiça', 'un', 2 * N],
  ]],
  ['12', 'Instalações elétricas e telecomunicações', [
    ['Quadro geral de baixa tensão do edifício, colunas montantes, quadro dos serviços comuns e ligação à portinhola, segundo as RTIEBT', 'vg', 1],
    ['Quadro elétrico parcial por fração, 6,9 kVA monofásico, com disjuntores diferenciais e proteção contra sobretensões', 'un', N],
    ['Rede interior por fração: circuitos de iluminação, tomadas, cozinha, máquinas, termoacumulador e ar condicionado, em cabo H07V-U em tubo embebido, incluindo caixas', 'un', N],
    ['Aparelhagem de embeber Efapel Logus 90 branca (interruptores, comutadores, tomadas, tomadas RJ45 e TV), média de 32 pontos no T1 e 42 no T2', 'un', nT1 * 32 + nT2 * 42],
    ['Pontos de luz em teto com luminária LED, nas frações', 'un', nT1 * 6 + nT2 * 8],
    ['Pré-instalação de ar condicionado nos quartos: tubagem frigorígena isolada, cabo de interligação, dreno e tomada, até ao local da unidade exterior', 'un', quartos],
    ['Iluminação LED dos espaços comuns com deteção de presença e iluminação de emergência', 'vg', 1],
    ['Terra de proteção, elétrodo de terra no ensoleiramento e ligações equipotenciais', 'vg', 1],
    ['Videoporteiro com placa de rua e monitor por fração, fechadura elétrica', 'un', N],
    ['ITED: armário de telecomunicações do edifício (ATE), colunas em fibra, coaxial e par de cobre, caixa de entrada e ligação às operadoras', 'vg', 1],
    ['ITED: armário de telecomunicações individual (ATI) por fração, com tomadas RJ45 e coaxial na sala e nos quartos, e cablagem', 'un', N],
    ['Cablagem estruturada para os sensores do edifício e ligação ao servidor local (categoria 6, em tubo próprio)', 'vg', 1],
  ]],
  ['13', 'Climatização e ventilação', [
    ['Ar condicionado split ar-ar inverter na sala, 3,5 kW de arrefecimento (12 000 BTU), classe A++ (SEER ≥ 6,1, SCOP ≥ 4,0), unidade exterior na cobertura ou na varanda segundo o projeto, tubagem, dreno e comando', 'un', N],
    ['Extrator higrorregulável de baixa pressão na instalação sanitária, com conduta até à cobertura e chapéu', 'un', N],
    ['Boca de extração higrorregulável na cozinha, com conduta até à cobertura e chapéu', 'un', N],
    ['Grelha de admissão de ar autorregulável nos aros das portas de sacada (medida com os vãos; aqui só a verificação dos caudais e o equilíbrio)', 'vg', 1],
    ['Ventilador híbrido de baixa pressão por coluna de extração, na cobertura, com regulação', 'un', 4],
  ]],
  ['14', 'Fotovoltaico', [
    [`Módulos fotovoltaicos monocristalinos de 450 W, ${modulos} unidades (${kwp} kWp), com estrutura em alumínio lastrada sobre a cobertura, inclinação 15°, orientação sul`, 'un', modulos],
    ['Inversor trifásico de 20 kW com monitorização, quadro de corrente contínua e alternada, proteções e descarregadores', 'un', 1],
    ['Cablagem solar, canalizações e ligação ao quadro geral, contador de produção e contador bidirecional', 'vg', 1],
    ['Registo da unidade de produção para autoconsumo coletivo e configuração da partilha por permilagem na plataforma', 'vg', 1],
  ]],
  ['15', 'Elevador', [
    ['Plataforma elevatória tipo homelift, hidráulica, 450 kg, 6 pessoas, 0,15 m/s, 4 paragens, cabina acessível 1,10 x 1,40 m, portas de patamar telescópicas de 0,80 m, central de motor submerso monofásica, Diretiva Máquinas 2006/42/CE, com telefone e ligação à plataforma', 'un', 1],
  ]],
  ['16', 'Plataforma e sensores', [
    ['Servidor local do edifício com fonte ininterrupta, armário no átrio e ligação à rede do edifício', 'un', 1],
    ['Conjunto de sensores por fração ligados por cabo (humidade nas instalações sanitárias e cozinha, temperatura, juntas das lajes nas varandas), com instalação e configuração', 'un', N],
    ['Sensores dos espaços comuns, da cobertura e dos equipamentos (elevador, fotovoltaico, bombas e quadro geral), com instalação e configuração', 'vg', 1],
    ['Configuração da plataforma, perfis do administrador e dos inquilinos, formação de duas sessões e um ano de acompanhamento', 'vg', 1],
  ]],
  ['17', 'Limpeza e ensaios', [
    ['Ensaios das redes de águas, esgotos, eletricidade, ITED, ventilação, fotovoltaico e elevador, com relatórios', 'vg', 1],
    ['Ensaio de estanquidade da cobertura por alagamento, 24 horas', 'vg', 1],
    ['Limpeza final do edifício e das varandas, remoção de resíduos com guias', 'vg', 1],
  ]],
];

const capitulos = CAP.map(([n, nome, itens]) => ({ n, nome, itens: itens.map(([desc, um, q, flag], i) => ({ n: `${n}.${String(i + 1).padStart(2, '0')}`, desc, um, q, alternativa: flag === 'alternativa' })) }));
const totais = { itens: capitulos.reduce((s, c) => s + c.itens.length, 0), capitulos: capitulos.length };
module.exports = { capitulos, totais, kwp, modulos, obra: OBRA, medicoes: { implantacao, escavacao, lajesElevadas, paredesPre, empenaInterior, nucleoInterior, centralInterior, divisorias, rodape, circulacao, pavimentoInterior, paredesPintar, tetos, guardas } };
if (require.main === module) {
  for (const c of capitulos) { console.log(`${c.n} ${c.nome}`); for (const i of c.itens) console.log(`  ${i.n} ${i.q} ${i.um}${i.alternativa ? ' (alternativa)' : ''}  ${i.desc.slice(0, 90)}`); }
  console.log(totais);
}
