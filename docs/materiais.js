/* Aspeto realista do edifício-tipo PoliLiving: materiais, luz, chão e corte, partilhados pela landing e pela plataforma,
   como geometria.js é a fonte da forma. Só depende da biblioteca 3D (versão fixa), recebida por argumento (T) ou lida de window.THREE
   quando cada função é chamada, nunca ao carregar este ficheiro (a landing carrega a biblioteca com defer).
   Texturas desenhadas em canvas no navegador, com aleatório de semente fixa: o mesmo aspeto em todas as visitas, sem imagens.
   Metros e eixos de geometria.js: x ao longo das fachadas com varandas, y para cima, z positivo para a frente da entrada.

   API
   qualidade(opc)               'alta' | 'media' | 'baixa' por heurística (núcleos, memória, poupança de dados). ?qualidade=baixa força.
                                O perfil não baixa a resolução do telemóvel: baixa as sombras, a sombra da rede e as texturas.
   perfil(q)                    {q, textura, sombra, teto, orcamento, orcamentoMov, rede, redeSombra, aniso}: lado das texturas,
                                mapa de sombras, densidade máxima (3), orçamentos de píxeis da tela parada e em movimento,
                                malha com alphaMap, sombra recortada da rede, anisotropia.
   resolucao(w, h, opc)         resolução de uma tela de w por h CSS pelo orçamento de píxeis: {razao, teto, piso, mov, dpr, orcamento}.
                                teto: parada (até 3x); mov: em movimento; piso: nunca abaixo de 1x do ecrã. opc.movimento: true
                                (orçamento de movimento) ou um número de 0 a 1 (fração do teto, para a resolução adaptada).
                                Num ecrã táctil (pointer: coarse) o orçamento não passa de TOQUE (2,4 e 1,5 milhões): o telemóvel
                                não muda (a tela é pequena); um tablet desce para 1,5x parado e cerca de 1x em movimento.
   razao(w, h, opc)             só o pixelRatio de resolucao().
   dimensionar(ren, w, h, opc)  setPixelRatio e setSize(w, h, false) pelo orçamento, só quando mudam; com MSAA num ecrã de 2,5x ou mais,
                                no máximo MSAA_PX píxeis do aparelho. Devolve o pixelRatio.
   msaa(w, h, opc)              {ligar, teto}: se o renderizador de uma tela de w por h CSS deve ter antialias, e a densidade máxima.
   configurar(ren, opc)         sRGB, ACES, sombras PCF suaves, recorte local e a resolução inicial (opc.largura, opc.altura, ou o
                                tamanho da tela). Devolve o perfil.
   ambiente(T, ren, cena, opc)  céu procedimental em scene.environment (PMREM), sol com sombra ajustada ao edifício, luz de céu.
                                Devolve {sol, ceu, estado, ambiente(), definirSol(az, el), definirNorte(graus), definirTema(t),
                                definirExposicao(e), ajustarSombra(lim), atualizarAmbiente(), direcao(), libertar()}.
                                O PMREM só se refaz quando o sol anda mais de 7 graus, cruza o horizonte, o tema muda ou o crepúsculo
                                muda de força (clarão morno do lado do sol e céu azulado logo depois do pôr do sol, ver luzDe).
                                libertar() solta também a caixa de fundo do PMREM, que a biblioteca 3D partilha entre renderizadores.
   materiais(T, opc)            um material por papel: exterior, interior, mobiliário e chão. M.obter(chave) cria os que faltam.
                                M.definirSolo(y): cota do terreno no mundo, para a sombra de contacto na base das paredes.
   papel(c)                     chave de material de uma caixa de POLI_GEO.caixas() ou de POLI_GEO.mobiliario() ('eletro' passa a
                                'ecra' na televisão e na placa, a 'alu' na cuba).
   caixa(T, c, opc)             geometria de uma caixa, já posicionada, com UV certas para o papel (metros, ou por caixa no vidro
                                e no fotovoltaico); a malha das varandas sai num só plano com as duas faces.
   juntar(T, lista)             junta geometrias numa só (posição, normal, UV), para poucas chamadas de desenho.
   uvMundo(geo, escala, opc)    UV em metros reais por face, por projeção segundo a normal.
   corte(T, opc), cortar(m, c)  corte por altura com tampa: a face de trás vista pelo corte pinta-se na cor de secção.
   chao(T, opc)                 pavimento claro junto ao edifício e relva à volta, a desvanecer para o fundo da página. Perfis
                                'amplo' e 'compacto' (só muda o pavimento); a relva é a mesma nas duas páginas (RELVA), com
                                definirAlcance(r, lados) para caber no quadro (lados: fração de cada lado, para encolher só
                                do lado de uma borda); luzRelva, opacidadeEscuro, raio. Sem halo no tema escuro.
                                definirLimites(lim, pegada): pegada é a planta do edifício (um retângulo ou até quatro), para a
                                sombra de contacto no pavimento junto às paredes (CONTACTO); sem ela usa a de geometria.js.
   lodRede(m, cam, ren, opc)    rede lisa de longe (losangos abaixo de 3 píxeis), malha recortada de perto; a sombra segue (meia
                                sombra uniforme na lisa, com o desenho da malha de perto).
   ui(T, m), corUI(T, css)      materiais de interface (seleção, etiquetas): cor exata, sem tom de filme.
   preparar(mesh, chave)        sombras e ordem de desenho de uma malha segundo o papel.
   libertar()                   liberta texturas, ambientes, chãos e materiais criados aqui.

   Aspeto: realismo limpo, como uma maqueta de arquitetura bem fotografada. Superfícies lisas e mate, sem grão, poros, manchas nem
   relevo com ruído; só variação larga de 1 a 2 %, o tom de painel para painel e as juntas verticais das empenas.

   Indicativo: o fotovoltaico, a mobília que não está no projeto e os sensores não são desenhados aqui como certos;
   os materiais 'pv' e de mobiliário trazem userData.indicativo = true para as páginas o dizerem. */
var POLI_MAT = (function () {
  'use strict';
  var RAD = Math.PI / 180;
  /* Tudo o que este módulo cria e tem de libertar */
  var REG = {tex: [], mat: [], env: [], chao: []}, CACHE = {}, ATUAL = {q: null};
  /* Elevação do sol (graus) com que cada renderizador desenhou o último mapa de sombras: lodRede lê-a (ver SOL_REDE) */
  var SOL_REN = typeof WeakMap === 'function' ? new WeakMap() : null;
  /* Luz calibrada para um realismo limpo, como uma maqueta bem fotografada, com direção clara: sol forte e céu de preenchimento.
     Medianas no ecrã (sRGB), de dia: o reboco branco ao sol perto de 235, sem estourar; a fachada com a rede entre 200 e 210; o painel
     pré-fabricado das empenas ao sol entre 170 e 180 e à sombra entre 110 e 120 (as duas faces diferem uns 60 níveis); a cobertura
     entre 200 e 225. O sol, a 45 graus de uma parede, pesa cerca de 1,5 vezes a luz do céu nessa parede: as sombras projetadas
     leem-se nítidas e as faces à sombra continuam legíveis. SOL_BAIXO: perto do horizonte o sol perde força (atravessa mais
     atmosfera), até 62 % abaixo de 3 graus; assim o sol rasante da manhã e do fim da tarde não queima as faces que apanha de frente.
     Medido na landing (sol fixo) e na plataforma às 08:15, 14:15, 17:15 e 21:15, nos dois temas (ver as cores em COR). */
  var EXPOSICAO = 1.0, EXP_DIA = 0.88, SOL_INT = 2.0, CEU_INT = 0.6, SOL_BAIXO = 0.62;
  var EXP_CREP = 0.06, CREP = [2.5, 1.2, 0.45], ANTI = [0.22, 0.24, 0.38], CEU_COR = [0.875, 0.91, 0.949], CEU_CREP = [0.68, 0.76, 0.98];

  function TT(T) { return T || window.THREE; }
  function cl(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  function suave(t) { t = cl(t); return t * t * (3 - 2 * t); }
  function mix(a, b, t) { return a + (b - a) * t; }
  function mixc(a, b, t) { return [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)]; }
  function geo() { return window.POLI_GEO || null; }

  /* ========== Qualidade ========== */

  /* A resolução não sai de um teto fixo de pixelRatio, mas de um orçamento de píxeis da tela (largura vezes altura, em píxeis do
     aparelho): uma tela pequena, como a do telemóvel (cerca de 390 por 300 CSS), desenha-se à densidade inteira do ecrã, até 3x;
     uma tela grande desce até caber no orçamento, nunca abaixo de 1x. orcamento: parado; orcamentoMov: em movimento.
     Contas: telemóvel 3x, 390 x 292 = 1,02 milhões; portátil 2x, 1440 x 900 = 5,18 milhões (cabe inteiro no alto e no médio).
     O perfil baixa o mapa de sombras, a sombra recortada da rede e o tamanho das texturas; a resolução do telemóvel não muda.
     teto: densidade máxima aceite (o devicePixelRatio acima disto não se usa). redeSombra: a rede faz a sombra recortada. */
  var DPR_MAX = 3;
  /* Ecrãs tácteis: a placa gráfica de um tablet não acompanha a de um portátil com a mesma área de ecrã, e no iPad a 2x
     (1180 x 820 CSS, 3,9 milhões de píxeis; 1366 x 1024, 5,6 milhões) cada quadro demorava tanto que o scroll e as páginas não
     respondiam (26 de dezembro de 2026). Com este teto a tela de um iPad fica a 1,5x parada (1,25x no de 12,9 polegadas) e perto
     de 1x em movimento; a tela do telemóvel é pequena e não chega ao teto (390 x 300 CSS a 3x são 1,05 milhões). */
  var TOQUE = {orcamento: 2.4e6, orcamentoMov: 1.5e6}, mqToque = null;
  function toque() {
    if (mqToque === null) { try { mqToque = window.matchMedia ? window.matchMedia('(pointer: coarse)') : {matches: false}; } catch (e) { mqToque = {matches: false}; } }
    return !!mqToque.matches;
  }
  var PERFIS = {
    alta: {textura: 512, sombra: 2048, teto: DPR_MAX, orcamento: 5.4e6, orcamentoMov: 3.4e6, rede: 'alpha', redeSombra: true, aniso: 8},
    media: {textura: 512, sombra: 2048, teto: DPR_MAX, orcamento: 5.2e6, orcamentoMov: 2.2e6, rede: 'alpha', redeSombra: true, aniso: 4},
    baixa: {textura: 256, sombra: 1024, teto: DPR_MAX, orcamento: 1.3e6, orcamentoMov: 1.1e6, rede: 'alpha', redeSombra: false, aniso: 4}
  };
  /* Perfil pelo aparelho. A largura do ecrã já não conta (o orçamento de píxeis trata dela) e um telemóvel recente fica no médio
     ou no alto: só os aparelhos fracos (poucos núcleos e pouca memória, ou poupança de dados) descem ao baixo. */
  function qualidade(opc) {
    opc = opc || {};
    if (PERFIS[opc.forcar]) return opc.forcar;
    try { var m = /[?&]qualidade=(alta|media|baixa)\b/.exec(location.search); if (m) return m[1]; } catch (e) { /* sem location */ }
    var n = navigator, toque = !!(window.matchMedia && matchMedia('(pointer: coarse)').matches);
    if (n.connection && n.connection.saveData) return 'baixa';
    var nucleos = n.hardwareConcurrency || 4, mem = n.deviceMemory, p = 2;
    p += nucleos >= 8 ? 1 : nucleos <= 2 ? -2 : nucleos <= 4 ? -1 : 0;
    /* Sem a memória (Safari, Firefox) não se penaliza: no telemóvel conta como média, no computador como folgada */
    if (mem === undefined) mem = toque ? 4 : 8;
    p += mem >= 8 ? 1 : mem <= 2 ? -2 : mem < 4 ? -1 : 0;
    return p >= 3 ? 'alta' : p >= 1 ? 'media' : 'baixa';
  }
  function perfil(q) {
    var P = PERFIS[q] || PERFIS.media, o = {q: PERFIS[q] ? q : 'media'};
    for (var k in P) o[k] = P[k];
    return o;
  }
  /* Resolução de uma tela de cssW por cssH píxeis CSS. opc: qualidade (ou perfil), dpr (por omissão o do ecrã),
     movimento (true: o orçamento de movimento do perfil; um número de 0 a 1: fração do teto, para a resolução adaptada).
     Devolve {razao, teto, piso, mov, dpr, orcamento}: teto é a resolução parada, mov a de movimento, piso o mínimo (1x do ecrã,
     ou menos num ecrã abaixo de 1x). Os valores vão a passos de 1/8, para a tela não mudar de tamanho por ninharias. */
  function resolucao(cssW, cssH, opc) {
    opc = opc || {};
    var P = opc.perfil || (opc.qualidade ? perfil(opc.qualidade) : perfilAtual());
    var dpr = opc.dpr || window.devicePixelRatio || 1, area = Math.max(1, cssW) * Math.max(1, cssH);
    var cima = Math.min(dpr, P.teto || DPR_MAX), piso = Math.min(dpr, 1);
    function porOrcamento(o) { return Math.max(piso, Math.min(cima, Math.floor(Math.sqrt(o / area) * 8) / 8)); }
    var oP = P.orcamento || 3.4e6, oM = P.orcamentoMov || P.orcamento || 2.1e6;
    if (toque()) { oP = Math.min(oP, TOQUE.orcamento); oM = Math.min(oM, TOQUE.orcamentoMov); }
    var teto = porOrcamento(oP), mov = Math.min(teto, porOrcamento(oM));
    var r = teto, f = opc.movimento;
    if (f === true) r = mov;
    else if (typeof f === 'number' && f < 1) r = Math.max(piso, Math.floor(teto * Math.max(0, f) * 8) / 8);
    return {razao: r, teto: teto, piso: piso, mov: mov, dpr: dpr, orcamento: oP};
  }
  function razao(cssW, cssH, opc) { return resolucao(cssW, cssH, opc).razao; }
  /* MSAA (antialias do renderizador). Abaixo de 2,5x liga-se sempre: o serrilhado nota-se e os postes finos cintilam ao rodar.
     A partir de 2,5x (telemóvel) a tela tem muitos píxeis e o MSAA multiplica por quatro a memória dela: até MSAA_PX píxeis do aparelho
     liga-se à densidade inteira; acima disso liga-se se a densidade puder descer até cerca de 2,5x para caber (o telemóvel deitado, com o
     MSAA, fica mais estável a rodar do que a 3x sem ele), senão fica desligado. msaa(w, h) diz se se liga e a densidade máxima com ele;
     dimensionar() aplica esse teto a um renderizador com MSAA, também quando a tela cresce depois (rodar o telemóvel), sem descer de 1x */
  var MSAA_PX = 1.6e6, MSAA_DPR = 2.5;
  function tetoMsaa(cssW, cssH) { return Math.floor(Math.sqrt(MSAA_PX / (Math.max(1, cssW) * Math.max(1, cssH))) * 8) / 8; }
  function msaa(cssW, cssH, opc) {
    if (!(cssW > 0 && cssH > 0)) return {ligar: true, teto: null};
    var t = resolucao(cssW, cssH, opc).teto;
    if (t < MSAA_DPR || cssW * cssH * t * t <= MSAA_PX) return {ligar: true, teto: t < MSAA_DPR ? null : t};
    var m = tetoMsaa(cssW, cssH);
    return m >= MSAA_DPR - 0.06 ? {ligar: true, teto: m} : {ligar: false, teto: null};
  }
  function temMsaa(ren) {
    try { var a = ren.getContext().getContextAttributes(); return !!(a && a.antialias); } catch (e) { return false; }
  }
  /* Dá à tela o tamanho CSS e a resolução do orçamento (setPixelRatio e setSize, só quando mudam). Com MSAA num ecrã de 2,5x ou mais, a
     resolução não passa de MSAA_PX píxeis do aparelho. Devolve o pixelRatio. */
  function dimensionar(ren, cssW, cssH, opc) {
    var res = resolucao(cssW, cssH, opc), r = res.razao, sz = ren.getSize ? ren.getSize(new (TT(opc && opc.T)).Vector2()) : null;
    if (res.teto >= MSAA_DPR && cssW * cssH * r * r > MSAA_PX && temMsaa(ren)) r = Math.max(res.piso, Math.min(r, tetoMsaa(cssW, cssH)));
    if (r !== ren.getPixelRatio()) ren.setPixelRatio(r);
    if (!sz || sz.x !== Math.max(1, cssW) || sz.y !== Math.max(1, cssH) || ren.domElement.width !== Math.floor(Math.max(1, cssW) * r)) ren.setSize(Math.max(1, cssW), Math.max(1, cssH), false);
    return r;
  }

  /* ========== Renderizador ========== */

  /* opc: qualidade, exposicao, sombraManual (o mapa de sombras só se refaz com renderer.shadowMap.needsUpdate = true),
     largura e altura (tamanho CSS da tela, para a resolução inicial; por omissão o da tela, se já estiver na página, ou o da janela).
     A resolução final dá-se com dimensionar(ren, w, h) sempre que a tela muda de tamanho. */
  function configurar(ren, opc) {
    opc = opc || {};
    var T = TT(opc.T), P = perfil(opc.qualidade || ATUAL.q || qualidade());
    /* Sem WebGL 2, ou com texturas pequenas, desce um degrau */
    if (!ren.capabilities.isWebGL2 && P.q === 'alta') P = perfil('media');
    if (ren.capabilities.maxTextureSize < 4096) { P.sombra = Math.min(P.sombra, 1024); P.textura = Math.min(P.textura, 256); P.orcamento = Math.min(P.orcamento, 2.1e6); }
    P.aniso = Math.min(P.aniso, ren.capabilities.getMaxAnisotropy ? ren.capabilities.getMaxAnisotropy() : 1);
    ren.outputEncoding = T.sRGBEncoding;
    ren.toneMapping = T.ACESFilmicToneMapping;
    ren.toneMappingExposure = opc.exposicao || EXPOSICAO;
    /* physicallyCorrectLights fica desligado: com luz direcional e de céu só mudaria a escala das intensidades */
    ren.physicallyCorrectLights = false;
    ren.shadowMap.enabled = true;
    ren.shadowMap.type = T.PCFSoftShadowMap;
    ren.shadowMap.autoUpdate = !opc.sombraManual;
    ren.localClippingEnabled = true;
    var el = ren.domElement || {}, w = opc.largura || el.clientWidth || window.innerWidth || 1024, h = opc.altura || el.clientHeight || window.innerHeight || 768;
    ren.setPixelRatio(resolucao(w, h, {perfil: P}).teto);
    ATUAL.q = P.q; ATUAL.P = P; ATUAL.exposicao = ren.toneMappingExposure;
    return P;
  }
  function perfilAtual() { var o = {}, P = ATUAL.P || perfil(ATUAL.q || qualidade()); for (var k in P) o[k] = P[k]; return o; }

  /* ========== Luz: céu procedimental, sol e luz de céu ========== */

  /* Cores lineares do céu e do sol para a elevação do sol (graus) e o tema. De dia: céu azul pálido, sol branco quente;
     com o sol baixo a luz aquece pouco, para as paredes não ficarem castanhas; de noite não há sol e a exposição sobe,
     com um céu azulado, para o edifício continuar legível. */
  /* dia: a claridade do céu, que dura até ao fim do crepúsculo civil (6 a 8 graus abaixo do horizonte): logo depois do pôr do sol o
     céu ainda é morno e claro, e o fim da tarde lê-se entre o dia e a noite. direto: o sol direto, que se apaga perto do horizonte */
  function luzDe(el, tema) {
    var dia = suave((el + 8) / 15), direto = suave((el + 3) / 11), alto = suave((el - 2) / 28), esc = tema === 'escuro';
    var solCor = mixc([1.0, 0.89, 0.76], [1.0, 0.965, 0.92], alto);
    /* crep: o crepúsculo, de 0 a 1, cheio com o sol entre 1 grau abaixo e 4 graus abaixo do horizonte, nulo acima de 4 graus e abaixo
       de 10 graus negativos: a manhã (8:15, sol a 5 graus) e a noite não mudam */
    var crep = suave((4 - el) / 5) * suave((el + 10) / 6);
    return {
      dia: dia,
      direto: direto,
      crep: crep,
      /* Clarão do crepúsculo no céu (linear): morno junto ao horizonte do lado do sol, malva pálido do lado oposto */
      brilho: [CREP[0] * crep, CREP[1] * crep, CREP[2] * crep],
      oposto: [ANTI[0] * crep, ANTI[1] * crep, ANTI[2] * crep],
      sol: solCor,
      solInt: SOL_INT * direto * mix(SOL_BAIXO, 1, suave((el - 3) / 42)),
      zen: mixc([0.05, 0.075, 0.14], [0.19, 0.255, 0.38], dia),
      hor: mixc([0.07, 0.085, 0.12], mixc([0.60, 0.56, 0.50], [0.54, 0.56, 0.59], alto), dia),
      chao: mixc([0.03, 0.032, 0.036], [0.19, 0.18, 0.165], dia),
      /* Luz de céu difusa (sem reflexos): de dia enche as faces à sombra, que sem ela caíam a metade do alvo. Ao crepúsculo fica azulada,
         como o céu alto depois do pôr do sol: as faces do lado oposto ao sol leem-se frias e as viradas para ele mornas */
      ceuInt: mix(0.55, CEU_INT, dia) * (1 - 0.2 * crep),
      ceuCor: mixc(CEU_COR, CEU_CREP, crep),
      /* De dia a exposição fica em EXP_DIA (a calibração acima); de noite sobe a 2,4, como antes, para o edifício continuar legível */
      exp: mix(2.4, EXP_DIA, dia) * (esc ? 0.94 : 1) * (1 + EXP_CREP * crep)
    };
  }
  /* Direção para o sol: azimute a partir do norte, no sentido dos ponteiros, e elevação, em graus.
     norte: ângulo (graus, no mesmo sentido) entre o eixo -z do modelo e o norte verdadeiro; o norte do projeto está por confirmar */
  function direcao(T, az, el, norte) {
    var a = (az + (norte || 0)) * RAD, e = el * RAD;
    return new T.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e));
  }
  /* Limites para a sombra: {x, z, topo, base} de POLI_GEO.limites ou {x, y, z}; vários blocos passam a caixa de todos */
  function caixaLim(lim) {
    lim = lim || (geo() && geo().limites) || {x: [-10, 10], z: [-10, 10], topo: 14, base: 0};
    return {x: lim.x, y: lim.y || [lim.base !== undefined ? lim.base : 0, lim.topo !== undefined ? lim.topo : 14], z: lim.z};
  }

  var CEU_V = 'varying vec3 vDir;\nvoid main() { vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }';
  var CEU_F = [
    'uniform vec3 uZen; uniform vec3 uHor; uniform vec3 uChao; uniform vec3 uSol; uniform vec3 uSolCor; uniform float uDisco;',
    'uniform vec3 uCrep; uniform vec3 uAnti;',
    'varying vec3 vDir;',
    'void main() {',
    '  vec3 d = normalize( vDir );',
    '  float h = d.y;',
    '  vec3 c = mix( uHor, uZen, pow( clamp( h, 0.0, 1.0 ), 0.5 ) );',
    /* Crepúsculo: uma faixa larga junto ao horizonte, morna do lado do sol e malva do lado oposto */
    '  vec2 hd = d.xz / max( length( d.xz ), 1e-4 ), hs = uSol.xz / max( length( uSol.xz ), 1e-4 );',
    '  float a = dot( hd, hs ) * 0.5 + 0.5, hb = exp( - max( h, 0.0 ) * 3.0 ) * smoothstep( -0.12, 0.02, h );',
    '  c += ( uCrep * a * a + uAnti * ( 1.0 - a ) * ( 1.0 - a ) ) * hb;',
    '  c = mix( c, uChao, smoothstep( 0.0, -0.08, h ) );',
    '  float m = max( dot( d, uSol ), 0.0 );',
    '  c += uSolCor * ( 0.05 * pow( m, 8.0 ) + 0.12 * pow( m, 96.0 ) ) * smoothstep( -0.05, 0.02, h );',
    '  c += uSolCor * uDisco * smoothstep( 0.99935, 0.99955, m );',
    '  gl_FragColor = linearToOutputTexel( vec4( c, 1.0 ) );',
    '}'].join('\n');

  /* opc: azimute, elevacao (graus), norte, tema ('claro' | 'escuro'), limites (sombra), qualidade, ceu (intensidade da luz de céu) */
  function ambiente(T, ren, cena, opc) {
    T = TT(T); opc = opc || {};
    var P = opc.qualidade ? perfil(opc.qualidade) : perfilAtual();
    var est = {az: opc.azimute !== undefined ? opc.azimute : 125, el: opc.elevacao !== undefined ? opc.elevacao : 35,
      norte: opc.norte || 0, tema: opc.tema || 'claro', lim: caixaLim(opc.limites), envAz: null, envEl: null, envTema: null};
    var expBase = ren.toneMappingExposure || EXPOSICAO;
    /* Cena do céu, só para o PMREM: esfera com degradê e disco do sol */
    var U = {uZen: {value: new T.Color()}, uHor: {value: new T.Color()}, uChao: {value: new T.Color()},
      uSol: {value: new T.Vector3(0, 1, 0)}, uSolCor: {value: new T.Color()}, uDisco: {value: 0}, uCrep: {value: new T.Color(0, 0, 0)}, uAnti: {value: new T.Color(0, 0, 0)}};
    var ceuCena = new T.Scene(), ceuGeo = new T.SphereGeometry(40, 48, 24);
    var ceuMat = new T.ShaderMaterial({uniforms: U, vertexShader: CEU_V, fragmentShader: CEU_F, side: T.BackSide, depthWrite: false});
    ceuCena.add(new T.Mesh(ceuGeo, ceuMat));
    var pmrem = new T.PMREMGenerator(ren), alvo = null;
    /* A biblioteca 3D guarda ao nível do módulo a caixa de fundo e os planos do PMREM, partilhados por todos os renderizadores. Cada
       renderizador que os desenha deixa-lhes um ouvinte de dispose que o prende na memória (com a tela, a cena e as texturas) depois
       de desmontado. Anotam-se aqui as geometrias e os materiais das malhas sem pai que o PMREM desenha, e libertar() solta-os: os
       ouvintes saem e o renderizador pode ser recolhido. Quem os voltar a usar carrega-os de novo, sem custo visível. */
    var soltosG = [], soltosM = [];
    function pmremCeu() {
      var r0 = ren.render, proprio = Object.prototype.hasOwnProperty.call(ren, 'render');
      ren.render = function (o, c) {
        if (o && o.isMesh && !o.parent) {
          if (o.geometry && soltosG.indexOf(o.geometry) < 0) soltosG.push(o.geometry);
          if (o.material && soltosM.indexOf(o.material) < 0) soltosM.push(o.material);
        }
        return r0.call(this, o, c);
      };
      try { return pmrem.fromScene(ceuCena, 0.0, 0.1, 100); } finally { if (proprio) ren.render = r0; else delete ren.render; }
    }
    /* Sol com sombra; luz de céu para os materiais que não leem o ambiente. O chão da luz de céu é cinzento claro: o ressalto do
       pavimento e das lajes claras nas faces verticais e por baixo das lajes */
    var sol = new T.DirectionalLight(0xffffff, 2.6);
    sol.castShadow = true;
    sol.shadow.mapSize.set(P.sombra, P.sombra);
    sol.shadow.bias = -0.0004;
    sol.shadow.normalBias = 0.025;
    var ceu = new T.HemisphereLight(0xdfe8f2, 0x969188, 0.22);
    sol.name = 'poli-sol'; ceu.name = 'poli-ceu';
    cena.add(sol, sol.target, ceu);

    function gerarAmbiente(L, d) {
      U.uZen.value.setRGB(L.zen[0], L.zen[1], L.zen[2]);
      U.uHor.value.setRGB(L.hor[0], L.hor[1], L.hor[2]);
      U.uChao.value.setRGB(L.chao[0], L.chao[1], L.chao[2]);
      U.uSol.value.copy(d);
      U.uSolCor.value.setRGB(L.sol[0] * L.solInt, L.sol[1] * L.solInt, L.sol[2] * L.solInt);
      U.uDisco.value = 14 * L.direto;
      U.uCrep.value.setRGB(L.brilho[0], L.brilho[1], L.brilho[2]);
      U.uAnti.value.setRGB(L.oposto[0], L.oposto[1], L.oposto[2]);
      var novo = pmremCeu();
      if (alvo) alvo.dispose();
      alvo = novo;
      cena.environment = alvo.texture;
      est.envAz = est.az; est.envEl = est.el; est.envTema = est.tema; est.envCrep = L.crep;
    }
    /* Sombra ajustada aos limites vistos do sol, com folga; o plano mais distante cobre o chão onde a sombra cai */
    var cantos = [], tmp = new T.Vector3();
    function ajustarSombra(lim) {
      if (lim) est.lim = caixaLim(lim);
      var B = est.lim, cx = (B.x[0] + B.x[1]) / 2, cy = (B.y[0] + B.y[1]) / 2, cz = (B.z[0] + B.z[1]) / 2;
      var r = Math.sqrt(Math.pow(B.x[1] - B.x[0], 2) + Math.pow(B.y[1] - B.y[0], 2) + Math.pow(B.z[1] - B.z[0], 2)) / 2;
      var d = direcao(T, est.az, Math.max(est.el, 4), est.norte), cam = sol.shadow.camera;
      sol.target.position.set(cx, cy, cz);
      sol.position.copy(d).multiplyScalar(r + 60).add(sol.target.position);
      sol.target.updateMatrixWorld(); sol.updateMatrixWorld();
      cam.up.set(0, 1, 0);
      if (Math.abs(d.y) > 0.97) cam.up.set(0, 0, -1);
      cam.position.copy(sol.position); cam.lookAt(sol.target.position); cam.updateMatrixWorld();
      var inv = new T.Matrix4().copy(cam.matrixWorld).invert();
      var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9;
      cantos.length = 0;
      for (var i = 0; i < 8; i++) {
        tmp.set(B.x[i & 1], B.y[(i >> 1) & 1], B.z[(i >> 2) & 1]).applyMatrix4(inv);
        x0 = Math.min(x0, tmp.x); x1 = Math.max(x1, tmp.x); y0 = Math.min(y0, tmp.y); y1 = Math.max(y1, tmp.y); z0 = Math.min(z0, tmp.z); z1 = Math.max(z1, tmp.z);
      }
      var f = 0.5;
      cam.left = x0 - f; cam.right = x1 + f; cam.bottom = y0 - f; cam.top = y1 + f;
      /* Com o sol baixo a sombra no chão vai longe: o plano distante acompanha o comprimento da sombra */
      cam.near = Math.max(0.5, -z1 - 2); cam.far = -z0 + (B.y[1] - B.y[0]) / Math.max(0.07, Math.sin(Math.max(est.el, 4) * RAD)) + 10;
      cam.updateProjectionMatrix();
      sol.shadow.needsUpdate = true;
      ren.shadowMap.needsUpdate = true;
      if (SOL_REN) SOL_REN.set(ren, est.el);
    }
    function aplicar(forcarAmbiente) {
      var L = luzDe(est.el, est.tema), d = direcao(T, est.az, est.el, est.norte);
      sol.color.setRGB(L.sol[0], L.sol[1], L.sol[2]);
      sol.intensity = L.solInt;
      sol.visible = L.solInt > 0.001;
      ceu.intensity = (opc.ceu !== undefined ? opc.ceu : 1) * L.ceuInt;
      ceu.color.setRGB(L.ceuCor[0], L.ceuCor[1], L.ceuCor[2]);
      ren.toneMappingExposure = expBase * L.exp;
      ajustarSombra();
      /* O ambiente só se refaz quando o sol mexe o bastante ou o tema muda: custa uma passagem do PMREM */
      var dAng = est.envAz === null ? 999 : Math.max(Math.abs(est.az - est.envAz), Math.abs(est.el - est.envEl) * 1.5);
      if (forcarAmbiente || dAng > 7 || est.envTema !== est.tema || (est.envEl > 0) !== (est.el > 0) || Math.abs(L.crep - (est.envCrep || 0)) > 0.1) gerarAmbiente(L, d);
    }
    aplicar(true);
    return {
      sol: sol, ceu: ceu, estado: est,
      ambiente: function () { return alvo && alvo.texture; },
      definirSol: function (az, el) { if (az !== undefined && az !== null) est.az = az; if (el !== undefined && el !== null) est.el = el; aplicar(false); },
      definirNorte: function (graus) { est.norte = graus || 0; aplicar(true); },
      definirTema: function (t) { est.tema = t === 'escuro' ? 'escuro' : 'claro'; aplicar(false); },
      definirExposicao: function (e) { expBase = e; aplicar(false); },
      ajustarSombra: ajustarSombra,
      atualizarAmbiente: function () { aplicar(true); },
      direcao: function () { return direcao(T, est.az, est.el, est.norte); },
      libertar: libertarAmb
    };
    function libertarAmb() {
      cena.remove(sol, sol.target, ceu);
      if (sol.shadow.map) sol.shadow.map.dispose();
      if (cena.environment === (alvo && alvo.texture)) cena.environment = null;
      if (alvo) alvo.dispose();
      alvo = null;
      pmrem.dispose(); ceuGeo.dispose(); ceuMat.dispose();
      soltosG.forEach(function (g) { g.dispose(); });
      soltosM.forEach(function (m) { m.dispose(); });
      soltosG.length = 0; soltosM.length = 0;
      var i = REG.env.indexOf(libertarAmb); if (i >= 0) REG.env.splice(i, 1);
    }
  }

  /* ========== Texturas em canvas, com semente ========== */

  function rng(semente) {
    var a = semente >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function semente(nome) {
    var h = 2166136261;
    for (var i = 0; i < nome.length; i++) h = Math.imul(h ^ nome.charCodeAt(i), 16777619);
    return h >>> 0;
  }
  /* Tela 2D das texturas, criada com willReadFrequently: fica na memória do processador, e o envio para a placa gráfica (texImage2D)
     não obriga a ler de volta uma tela acelerada (os avisos "GPU stall due to ReadPixels"). O getContext seguinte devolve o mesmo. */
  function tela(w, h) {
    var c = document.createElement('canvas');
    c.width = w; c.height = h || w;
    try { c.getContext('2d', {willReadFrequently: true}); } catch (e) { /* navegador antigo: contexto normal */ }
    return c;
  }
  /* Ruído de valor periódico: grelha sx por sy de valores ao acaso com interpolação suave (smoothstep), que repete sem costura.
     Calcula-se em JavaScript à resolução inteira: nenhuma tela se lê de volta da placa gráfica (sem getImageData, sem paragens
     do processador gráfico). As texturas são pequenas e só levam variação larga, por isso o custo é de poucos milissegundos. */
  function ruido(w, h, sx, sy, r) {
    var v = new Float32Array(sx * sy), f = new Float32Array(w * h), i, x, y;
    for (i = 0; i < sx * sy; i++) v[i] = r();
    var tx = new Float32Array(w), x0 = new Int32Array(w), x1 = new Int32Array(w);
    for (x = 0; x < w; x++) {
      var gx = x / w * sx, ix = Math.floor(gx), t = gx - ix;
      tx[x] = t * t * (3 - 2 * t); x0[x] = ix % sx; x1[x] = (ix + 1) % sx;
    }
    for (y = 0; y < h; y++) {
      var gy = y / h * sy, iy = Math.floor(gy), ty = gy - iy, y0 = (iy % sy) * sx, y1 = ((iy + 1) % sy) * sx;
      ty = ty * ty * (3 - 2 * ty);
      for (x = 0; x < w; x++) {
        var a = v[y0 + x0[x]] + (v[y0 + x1[x]] - v[y0 + x0[x]]) * tx[x], b = v[y1 + x0[x]] + (v[y1 + x1[x]] - v[y1 + x0[x]]) * tx[x];
        f[y * w + x] = a + (b - a) * ty;
      }
    }
    return f;
  }
  /* Campo de 0 a 1: soma de oitavas [células em x, células em y, peso], esticada ao intervalo inteiro */
  function campo(w, h, oitavas, r) {
    var f = new Float32Array(w * h), i, lo = 1e9, hi = -1e9;
    oitavas.forEach(function (o) {
      var d = ruido(w, h, Math.max(1, Math.round(o[0])), Math.max(1, Math.round(o[1])), r);
      for (i = 0; i < w * h; i++) f[i] += d[i] * o[2];
    });
    for (i = 0; i < w * h; i++) { if (f[i] < lo) lo = f[i]; if (f[i] > hi) hi = f[i]; }
    var s = hi > lo ? 1 / (hi - lo) : 0;
    for (i = 0; i < w * h; i++) f[i] = (f[i] - lo) * s;
    return f;
  }
  /* Pinta um canvas píxel a píxel: fn(i, x, y, px) escreve px = [r, g, b] de 0 a 255 */
  function pintar(w, h, fn) {
    var c = tela(w, h), g = c.getContext('2d'), im = g.createImageData(w, h), d = im.data, px = [0, 0, 0];
    for (var y = 0, i = 0; y < h; y++) for (var x = 0; x < w; x++, i++) {
      fn(i, x, y, px);
      d[i * 4] = px[0]; d[i * 4 + 1] = px[1]; d[i * 4 + 2] = px[2]; d[i * 4 + 3] = 255;
    }
    g.putImageData(im, 0, 0);
    return c;
  }
  function b8(v) { return v < 0 ? 0 : v > 255 ? 255 : v; }
  /* Superfície lisa e mate: a cor base com uma variação larga e muito leve (amp: amplitude total, 0,02 = 2 % de luminância),
     sem grão, poros nem manchas, que de perto se liam como sujidade e de longe cintilavam */
  function liso(n, r, base, oitavas, amp) {
    var lo = campo(n, n, oitavas, r);
    return pintar(n, n, function (i, x, y, px) {
      var k = 1 + amp * (lo[i] - 0.5);
      px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k);
    });
  }

  /* Cores base (sRGB) calibradas com a luz acima: ao sol, o reboco perto de 235 e o painel entre 170 e 180 (à sombra 110 a 120).
     As lajes e a cobertura em betão claro. A rede em alumínio natural claro, mais clara do que o painel */
  var COR = {
    reboco: [244, 242, 237],
    painel: [134, 133, 129],
    laje: [178, 176, 171],
    cobertura: [178, 177, 173],
    alu: [200, 203, 207],
    rede: [192, 196, 201],
    vidro: [17, 20, 24]
  };

  /* Geradores: cada um devolve {cor, dados, alfa, metros}. dados leva a rugosidade no verde e o metal no azul (como a biblioteca 3D lê
     roughnessMap.g e metalnessMap.b); só o vão e o fotovoltaico o usam, para separar o caixilho do vidro. metros: o tamanho real
     que a textura cobre; null quando as UV vêm de 0 a 1 por caixa (vidro, fotovoltaico). Sem relevo com ruído (bumpMap). */
  var GERA = {
    /* Reboco branco mate: liso, com uma variação de cerca de 1,5 % em manchas de um a dois metros */
    reboco: function (n, r, o) {
      return {metros: [4, 4], cor: liso(n, r, o.base || COR.reboco, [[2, 2, 0.6], [5, 5, 0.4]], 0.016)};
    },
    /* Betão pré-fabricado: liso e mate, variação larga de cerca de 2 %. O tom de painel para painel e as juntas vêm do shader */
    betao: function (n, r, o) {
      return {metros: o.metros || [3.2, 3.2], cor: liso(n, r, o.base || COR.painel, [[2, 2, 0.55], [3, 3, 0.25], [6, 6, 0.2]], o.variacao !== undefined ? o.variacao : 0.02)};
    },
    /* Cobertura: acabamento cinzento claro, liso */
    cobertura: function (n, r, o) {
      return {metros: [4, 4], cor: liso(n, r, o.base || COR.cobertura, [[2, 2, 0.6], [5, 5, 0.4]], 0.016)};
    },
    /* Metal distendido: losangos abertos de 62 por 25 mm, fio fino de cerca de 5 mm. Branco é metal, preto é vazio (alphaMap).
       A textura cobre dois losangos em largura e dois em altura (com os do meio), 0,124 por 0,05 m. Metal em 45 % da área (a mesma
       opacidade da rede lisa, COBERTURA_REDE): a rede lê-se leve e deixa ver a parede e as janelas por trás (o projeto marca a
       quadrícula como simbólica, a confirmar com o fornecedor) */
    rede: function (n, r) {
      var c = tela(n), g = c.getContext('2d');
      g.fillStyle = '#ffffff'; g.fillRect(0, 0, n, n);
      g.fillStyle = '#000000';
      var a = 0.5 * (1 - 0.19), b = 0.5 * (1 - 0.32);
      for (var j = -1; j <= 2; j++) for (var i = -1; i <= 2; i++) {
        [[0, 0], [0.5, 0.5]].forEach(function (s) {
          var cx = (i + s[0]) * n / 2, cy = (j + s[1]) * n / 2, hx = a * n / 2, hy = b * n / 2;
          g.beginPath(); g.moveTo(cx - hx, cy); g.lineTo(cx, cy - hy); g.lineTo(cx + hx, cy); g.lineTo(cx, cy + hy); g.closePath(); g.fill();
        });
      }
      return {metros: [0.124, 0.05], alfa: c};
    },
    /* Vão: caixilho de alumínio natural à volta e vidro escuro. UV de 0 a 1 por caixa, para 0,9 por 2,6 m; textura em potência
       de 2 (128 por 512, ou 64 por 256 no perfil baixo). O vidro escurece um pouco para cima, como o interior visto de fora */
    janela: function (n) {
      var w = Math.max(64, n / 4), h = w * 4, fx = 0.06 / 0.9 * w, fy = 0.06 / 2.6 * h, gx = 0.022 / 0.9 * w, gy = 0.022 / 2.6 * h;
      function zona(x, y) {
        var dx = Math.min(x + 0.5, w - x - 0.5), dy = Math.min(y + 0.5, h - y - 0.5), d = Math.min(dx / fx, dy / fy);
        if (d < 1) return dx < 1.2 || dy < 1.2 ? 2 : 0;
        if (Math.min((dx - fx) / gx, (dy - fy) / gy) < 1) return 3;
        /* Puxador junto ao bordo do lado direito, a meia altura */
        if (Math.abs(x - (w - fx - gx - 0.04 / 0.9 * w)) < 0.012 / 0.9 * w + 0.5 && Math.abs(y - h * 0.58) < 0.08 / 2.6 * h) return 4;
        return 1;
      }
      var Z = new Uint8Array(w * h);
      for (var y = 0, i = 0; y < h; y++) for (var x = 0; x < w; x++, i++) Z[i] = zona(x, y);
      var V = COR.vidro, A = COR.alu;
      return {
        metros: null,
        cor: pintar(w, h, function (i, x, y, px) {
          var z = Z[i];
          if (z === 1) { var k = 0.9 + 0.2 * y / h; px[0] = V[0] * k; px[1] = V[1] * k; px[2] = V[2] * k; return; }
          var c = z === 2 ? 0.84 : z === 3 ? 0.9 : 1;
          px[0] = A[0] * c; px[1] = A[1] * c; px[2] = A[2] * c;
        }),
        dados: pintar(w, h, function (i, x, y, px) {
          var z = Z[i];
          px[0] = 0;
          px[1] = z === 1 ? 10 : 95;
          px[2] = z === 1 ? 0 : 225;
        })
      };
    },
    /* Módulo fotovoltaico indicativo de 1 por 2 m: moldura de alumínio, células azul-escuro quase pretas (6 por 12) */
    pv: function (n, r) {
      var w = Math.max(64, n / 2), h = w * 2, f = 0.035 * w, nc = 6, nl = 12, cw = (w - 2 * f) / nc, ch = (h - 2 * f) / nl;
      var lo = campo(w, h, [[3, 6, 1]], r), var_ = [];
      for (var k = 0; k < nc * nl; k++) var_.push(1 + 0.04 * (r() - 0.5));
      function zona(x, y) {
        if (x < f || y < f || x >= w - f || y >= h - f) return 2;
        var u = (x - f) / cw, v = (y - f) / ch, fu = u - Math.floor(u), fv = v - Math.floor(v);
        if (fu * cw < 0.7 || fu * cw > cw - 0.7 || fv * ch < 0.7 || fv * ch > ch - 0.7) return 3;
        if (Math.abs(fu - 0.25) * cw < 0.35 || Math.abs(fu - 0.5) * cw < 0.35 || Math.abs(fu - 0.75) * cw < 0.35) return 4;
        return 1;
      }
      return {
        metros: null,
        cor: pintar(w, h, function (i, x, y, px) {
          var z = zona(x, y);
          if (z === 2) { px[0] = 186; px[1] = 190; px[2] = 194; return; }
          if (z === 3) { px[0] = 44; px[1] = 50; px[2] = 60; return; }
          var c = Math.floor((x - f) / cw) + Math.floor((y - f) / ch) * nc, k = (var_[c] || 1) * (1 + 0.03 * (lo[i] - 0.5));
          if (z === 4) { px[0] = 40 * k; px[1] = 45 * k; px[2] = 56 * k; return; }
          px[0] = 13 * k; px[1] = 17 * k; px[2] = 27 * k;
        }),
        dados: pintar(w, h, function (i, x, y, px) {
          var z = zona(x, y);
          px[0] = 0; px[1] = z === 2 ? 90 : 64; px[2] = z === 2 ? 230 : 0;
        })
      };
    },
    /* Madeira de carvalho claro, com o veio ao longo de x. o.tabuas: soalho de tábuas de 0,18 por 1,2 m com juntas finas e um tom
       por tábua; sem elas, folha de mobiliário. Veio suave (cerca de 4 %), sem grão */
    madeira: function (n, r, o) {
      var base = o.base || [204, 176, 136], vei = campo(n, n, [[2, Math.round(n / 8), 0.6], [3, Math.round(n / 20), 0.4]], r), lo = campo(n, n, [[2, 2, 1]], r);
      var tab = o.tabuas, M = tab ? 1.2 : 1, nt = tab ? Math.round(M / 0.18) : 0, tonsT = [];
      for (var k = 0; k < 64; k++) tonsT.push(1 + 0.07 * (r() - 0.5));
      function info(x, y) {
        if (!tab) return {t: 0, j: 0};
        var fy = y / n * nt, t = Math.floor(fy), off = (t % 2) * 0.5 + (t % 3) * 0.17, fx = (x / n + off) % 1;
        var j = (fy - t) * n / nt < 1 || fx * n < 1 ? 1 : 0;
        return {t: t * 3 + Math.floor(x / n + off), j: j};
      }
      return {
        metros: [M, M],
        cor: pintar(n, n, function (i, x, y, px) {
          var q = info(x, y), k = (tab ? tonsT[q.t % 64] : 1) * (1 + 0.04 * (vei[i] - 0.5) + 0.02 * (lo[i] - 0.5)) * (q.j ? 0.8 : 1);
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k);
        })
      };
    },
    /* Tecido: cor lisa e mate, variação larga de cerca de 2 % (sem trama: a 2 píxeis por fio cintilava) */
    tecido: function (n, r, o) {
      return {metros: [1, 1], cor: liso(n, r, o.base || [150, 146, 138], [[2, 2, 0.6], [4, 4, 0.4]], 0.02)};
    },
    /* Folhagem para plantas: verde natural com tufos largos e suaves */
    vegetal: function (n, r) {
      return {metros: [0.6, 0.6], cor: liso(n, r, [72, 98, 56], [[4, 4, 0.5], [9, 9, 0.5]], 0.16)};
    },
    /* Pavimento exterior: lajetas de betão claro de 0,4 m com juntas finas e um tom por lajeta (cerca de 3 %), sem grão */
    pavExt: function (n, r) {
      var base = [186, 182, 175], lo = campo(n, n, [[2, 2, 1]], r), tons = [];
      for (var k = 0; k < 9; k++) tons.push(1 + 0.03 * (r() - 0.5));
      var p = n / 3, lj = Math.max(1, n / 300);
      return {
        metros: [1.2, 1.2],
        cor: pintar(n, n, function (i, x, y, px) {
          var jx = x % p, jy = y % p, j = Math.min(jx, p - 1 - jx, jy, p - 1 - jy) < lj ? 0.84 : 1;
          var k = tons[Math.floor(x / p) + 3 * Math.floor(y / p)] * j * (1 + 0.012 * (lo[i] - 0.5));
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k);
        })
      };
    },
    /* Relva: verde natural, pouco saturado, com zonas largas um pouco mais claras ou mais secas e manchas de tufos de cerca de
       0,4 m (cerca de 8 %), que também se leem no quadro pequeno da plataforma: lê-se relvado e não um contorno liso; sem grão */
    relva: function (n, r) {
      var lo = campo(n, n, [[2, 2, 0.35], [5, 5, 0.3], [14, 14, 0.35]], r), tom = campo(n, n, [[3, 3, 1]], r);
      return {
        metros: [6, 6],
        cor: pintar(n, n, function (i, x, y, px) {
          var c = mixc([80, 92, 64], [88, 96, 67], tom[i]), k = 1 + 0.09 * (lo[i] - 0.5);
          px[0] = b8(c[0] * k); px[1] = b8(c[1] * k); px[2] = b8(c[2] * k);
        })
      };
    }
  };

  /* Textura da biblioteca 3D a partir de um canvas: repetição, mipmaps e anisotropia; a cor em sRGB, os dados lineares */
  function texDe(T, canvas, cor, P) {
    var t = new T.CanvasTexture(canvas);
    t.wrapS = t.wrapT = T.RepeatWrapping;
    t.anisotropy = P.aniso || 1;
    t.encoding = cor ? T.sRGBEncoding : T.LinearEncoding;
    t.generateMipmaps = true;
    t.minFilter = T.LinearMipmapLinearFilter;
    REG.tex.push(t);
    return t;
  }
  /* Conjunto de texturas de um gerador, guardado por nome, opções e tamanho */
  function texturas(T, nome, P, o) {
    o = o || {};
    var gerador = o.gerador || nome, n = o.n || P.textura, chave = nome + ':' + n;
    if (CACHE[chave]) return CACHE[chave];
    var t0 = (window.performance && performance.now()) || 0, g = GERA[gerador](n, rng(semente(nome)), o), s = {metros: g.metros};
    if (g.cor) s.cor = texDe(T, g.cor, true, P);
    if (g.dados) s.dados = texDe(T, g.dados, false, P);
    if (g.alfa) s.alfa = texDe(T, g.alfa, false, P);
    [s.cor, s.dados, s.alfa].forEach(function (t) {
      if (!t) return;
      if (g.metros) t.repeat.set(1 / g.metros[0], 1 / g.metros[1]);
    });
    s.ms = ((window.performance && performance.now()) || 0) - t0;
    CACHE[chave] = s;
    return s;
  }

  /* ========== Remendos de shader ========== */

  /* Encadeia alterações ao shader de um material, com uma chave de programa própria para cada combinação */
  function remendo(m, tag, fn) {
    var antes = m.onBeforeCompile, tags = (m.userData.remendos || []).concat([tag]);
    m.userData.remendos = tags;
    m.onBeforeCompile = function (sh, ren) { if (antes) antes.call(this, sh, ren); fn(sh, ren); };
    m.customProgramCacheKey = function () { return 'poli:' + tags.join('+'); };
    m.needsUpdate = true;
  }
  /* Posição e normal no espaço do objeto, para juntas e corte */
  function comPosObjeto(sh) {
    if (sh.vertexShader.indexOf('vPoliPos') >= 0) return;
    sh.vertexShader = 'varying vec3 vPoliPos;\nvarying vec3 vPoliNor;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPoliPos = position;\nvPoliNor = normal;');
    sh.fragmentShader = 'varying vec3 vPoliPos;\nvarying vec3 vPoliNor;\n' + sh.fragmentShader;
  }
  /* Juntas desenhadas no shader, a partir da posição no objeto (assim seguem as peças quando as páginas as deslocam):
     linhas ao longo de eixoL nas coordenadas dadas, só nas faces viradas para eixoN, dentro da faixa [min, max] de |eixoN|.
     A linha nunca fica mais fina do que um píxel: abaixo disso perde contraste, sem cintilar. */
  function juntas(T, m, cfg) {
    var U = {uJuntas: {value: new Float32Array(16)}, uJuntasN: {value: Math.min(16, cfg.valores.length)},
      uJuntasCfg: {value: new T.Vector4(cfg.largura / 2, cfg.forca, cfg.faixa[0], cfg.faixa[1])}, uJuntasTom: {value: cfg.tom || 0}};
    cfg.valores.slice(0, 16).forEach(function (v, i) { U.uJuntas.value[i] = v; });
    m.extensions = m.extensions || {};
    m.extensions.derivatives = true;
    m.userData.juntas = U;
    remendo(m, 'juntas:' + cfg.eixoN + cfg.eixoL, function (sh) {
      comPosObjeto(sh);
      sh.uniforms.uJuntas = U.uJuntas; sh.uniforms.uJuntasN = U.uJuntasN; sh.uniforms.uJuntasCfg = U.uJuntasCfg; sh.uniforms.uJuntasTom = U.uJuntasTom;
      var N = cfg.eixoN, L = cfg.eixoL;
      sh.fragmentShader = 'uniform float uJuntas[ 16 ];\nuniform int uJuntasN;\nuniform vec4 uJuntasCfg;\nuniform float uJuntasTom;\n' + sh.fragmentShader.replace('#include <map_fragment>', [
        'float poliF = 1.0, poliK = 0.0, poliEm = 0.0;',
        '{',
        '  float aJ = abs( vPoliPos.' + N + ' );',
        '  if ( abs( vPoliNor.' + N + ' ) > 0.5 && aJ > uJuntasCfg.z && aJ < uJuntasCfg.w ) {',
        '    float fw = max( fwidth( vPoliPos.' + L + ' ), 1e-5 ), lw = max( uJuntasCfg.x, fw * 0.6 ), j = 0.0;',
        '    for ( int i = 0; i < 16; i ++ ) {',
        '      if ( i >= uJuntasN ) break;',
        '      float d = abs( vPoliPos.' + L + ' - uJuntas[ i ] );',
        '      j = max( j, 1.0 - smoothstep( lw - fw * 0.5, lw + fw * 0.5, d ) );',
        '      poliK += step( uJuntas[ i ], vPoliPos.' + L + ' );',
        '    }',
        /* Cada painel saiu da fábrica com um tom um pouco diferente e a textura começa noutro ponto, para não se ver a repetição */
        '    poliK += sign( vPoliPos.' + N + ' ) * 17.0;',
        '    float tom = fract( sin( poliK * 12.9898 ) * 43758.5453 ) - 0.5;',
        '    poliF = ( 1.0 + uJuntasTom * tom ) * ( 1.0 - uJuntasCfg.y * j * ( uJuntasCfg.x / lw ) );',
        '    poliEm = step( 0.001, uJuntasTom );',
        '  }',
        '}',
        '#ifdef USE_MAP',
        '  vec2 poliUv = vUv + poliEm * vec2( fract( sin( poliK * 7.13 + 1.7 ) * 437.585 ), fract( sin( poliK * 3.71 + 9.1 ) * 937.531 ) );',
        '  vec4 texelColor = mapTexelToLinear( texture2D( map, poliUv ) );',
        '  diffuseColor *= texelColor;',
        '#endif',
        'diffuseColor.rgb *= poliF;'].join('\n'));
    });
  }

  /* ========== Materiais ========== */

  var EXTERIOR = ['laje', 'parede', 'painel', 'janela', 'alu', 'rede', 'pv', 'cobertura'];
  var INTERIOR = ['parInt', 'pavInt', 'tecido', 'madeira', 'lacado', 'louca', 'colchao', 'vegetal', 'eletro', 'ecra'];

  function lin(T, c) { return new T.Color(c[0] / 255, c[1] / 255, c[2] / 255).convertSRGBToLinear(); }
  /* Material base liso e mate: cor da textura, rugosidade constante (o.rug), sem relevo nem mapa de rugosidade com ruído.
     o.relevo, das versões anteriores, já não tem efeito: o único relevo que fica é o geométrico (as juntas, desenhadas no shader). */
  function padrao(T, s, o) {
    var m = new T.MeshStandardMaterial({color: 0xffffff, roughness: o.rug !== undefined ? o.rug : 0.9, metalness: 0});
    if (s.cor) m.map = s.cor;
    m.envMapIntensity = o.env !== undefined ? o.env : 1;
    return m;
  }
  /* O vidro e o alumínio refletem o céu, também quando a câmara está acima deles: o raio refletido que desce para o chão do
     ambiente sobe para o céu à mesma altura. Numa vista aérea o vidro lê-se escuro com um reflexo suave e frio do céu, que cresce
     em ângulo rasante (Fresnel), em vez de refletir o chão castanho do ambiente. */
  /* grad: no vidro, o reflexo de cada vidraça desce do horizonte, claro, em cima, para o céu mais alto e mais azul em baixo (pela
     coordenada v da vidraça), como numa fotografia; sem isto, numa câmara ortográfica todas as vidraças refletiam a mesma cor lisa */
  function reflexoCeu(T, m, grad) {
    remendo(m, 'ceu' + (grad ? 'g' : ''), function (sh) {
      var c = T.ShaderChunk.envmap_physical_pars_fragment, a = 'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );';
      if (c.indexOf(a) < 0) return;
      var b = a + '\n\t\treflectVec.y = abs( reflectVec.y );';
      if (grad) b += '\n#ifdef USE_MAP\n\t\treflectVec.y = max( 0.03, reflectVec.y - ' + grad.toFixed(3) + ' * ( vUv.y - 0.5 ) );\n\t\treflectVec = normalize( reflectVec );\n#endif';
      sh.fragmentShader = sh.fragmentShader.replace('#include <envmap_physical_pars_fragment>', c.replace(a, b));
    });
    return m;
  }
  /* Lajes e cobertura recuam um pouco na profundidade. As paredes assentam na face de cima da laje: com o corte ligado, a face de
     baixo de cada parede cortada pinta-se na cor de secção e ficava à mesma profundidade da laje, e as duas disputavam os píxeis
     (riscas na planta, a cintilar em movimento). Assim ganha sempre a secção. Não muda a posição nem as sombras. */
  function recuar(m) { m.polygonOffset = true; m.polygonOffsetFactor = 1; m.polygonOffsetUnits = 1; return m; }
  /* Fábrica de cada material: f(T, P, opc). Texturas lisas pequenas (128 píxeis) onde só há variação larga */
  var FAB = {
    /* Reboco branco: a luz do céu e o ressalto do chão e das lajes claras enchem mais as paredes brancas à sombra (env 1,35), como
       numa fotografia: as paredes recuadas sob as varandas leem-se claras atrás da rede, e o painel das empenas não muda */
    parede: function (T, P) { return padrao(T, texturas(T, 'reboco', P, {n: 128}), {rug: 0.92, env: 1.35}); },
    parInt: function (T, P) { var m = padrao(T, texturas(T, 'reboco', P, {n: 128}), {rug: 0.92, env: 0.9}); m.color.setRGB(1.01, 1.01, 1.01); return m; },
    painel: function (T, P, opc) {
      var m = padrao(T, texturas(T, 'painel', P, {gerador: 'betao', n: 128, metros: [3.2, 3.2]}), {rug: 0.86, env: 1}, P);
      var G = geo();
      /* Juntas verticais das empenas, só na face exterior (|x| acima da face interior das empenas), e um tom por painel (cerca de 4 %) */
      if (G && opc.juntas !== false) juntas(T, m, {eixoN: 'x', eixoL: 'z', valores: G.dados.empenas.juntas, largura: 0.02, forca: 0.45, tom: 0.04, faixa: [G.dados.empenas.x[0] + 0.1, 99]});
      return m;
    },
    laje: function (T, P, opc) {
      var m = padrao(T, texturas(T, 'laje', P, {gerador: 'betao', n: 128, base: COR.laje, metros: [2.4, 2.4]}), {rug: 0.86, env: 1}, P);
      var G = geo();
      /* Juntas entre as pranchas pré-fabricadas, no topo das lajes à vista nas varandas */
      if (G && opc.juntas !== false) juntas(T, m, {eixoN: 'z', eixoL: 'x', valores: G.dados.juntasLaje, largura: 0.012, forca: 0.3, faixa: [G.dados.pegada.z - 0.05, G.dados.pegada.z + 0.05]});
      return recuar(m);
    },
    cobertura: function (T, P) { return recuar(padrao(T, texturas(T, 'cobertura', P, {n: 128}), {rug: 0.9, env: 0.9})); },
    /* Alumínio natural (postes, apoios, cuba): cor quase neutra, acetinado, sem riscos (a 65 mm de largura não se leem e cintilavam) */
    alu: function (T) {
      var m = new T.MeshStandardMaterial({color: lin(T, COR.alu), roughness: 0.4, metalness: 0.85});
      m.envMapIntensity = 1;
      return reflexoCeu(T, m);
    },
    /* Metal distendido: alumínio natural claro e acetinado, meio metálico: lê-se pelo reflexo do céu e fica um pouco mais escuro do que
       o reboco ao sol (cerca de 196 contra 235 no ecrã), para a rede se ver sobre a parede branca sem a tapar; nunca um reflexo escuro.
       Losangos recortados com alphaMap. Ver lodRede: de longe passa a liso, com 45 % de opacidade e as fiadas desenhadas */
    rede: function (T, P) {
      var s = texturas(T, 'rede', P);
      var m = new T.MeshStandardMaterial({color: lin(T, COR.rede), roughness: 0.45, metalness: 0.45, side: T.DoubleSide, transparent: true, depthWrite: false});
      m.envMapIntensity = 0.8;
      m.alphaMap = s.alfa;
      m.userData.semTampa = true;
      /* env: o reflexo do céu da malha recortada; envLisa: o da rede lisa. O reflexo é sempre do céu (reflexoCeu), nunca do chão
         escuro do ambiente: a rede lê-se alumínio claro e não vidro fumado */
      m.userData.lod = {alfa: s.alfa, cobertura: COBERTURA_REDE, lisa: false, malhas: [], env: 0.8, envLisa: 0.7};
      reflexoCeu(T, m);
      /* Vista de lado, a chapa distendida fecha-se (os fios são inclinados e têm espessura): a cobertura cresce em ângulo rasante,
         de 45 % de frente até cerca de 70 % quase de perfil. Assim a rede lê-se como metal e não como um véu translúcido.
         Vale para a malha recortada e para a lisa, com o mesmo reforço: a troca de uma para a outra não se nota. */
      var uR = {value: 0.5}, uF = {value: new T.Vector2(FIADAS[0], FIADAS[1])}, uP = {value: PLATIBANDA}, uPasso = {value: new T.Vector2(16, 0)};
      /* Redes sem o atributo poliPlat (feitas fora de caixa) leem 0: rede de fachada */
      m.defaultAttributeValues = {poliPlat: 0};
      m.userData.rasante = uR;
      m.userData.fiadas = uF;
      m.userData.passo = uPasso;
      m.extensions = m.extensions || {};
      m.extensions.derivatives = true;
      remendo(m, 'rasante', function (sh) {
        comPosObjeto(sh);
        sh.uniforms.uRedeRasante = uR;
        sh.uniforms.uRedeFiadas = uF;
        sh.uniforms.uRedePasso = uPasso;
        sh.uniforms.uRedePlat = uP;
        sh.vertexShader = 'attribute float poliPlat;\nvarying float vPoliPlat;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPoliPlat = poliPlat;');
        sh.fragmentShader = 'uniform float uRedeRasante;\nuniform vec2 uRedeFiadas;\nuniform vec2 uRedePasso;\nuniform float uRedePlat;\nvarying float vPoliPlat;\n' + sh.fragmentShader.replace('#include <alphamap_fragment>', [
          '#include <alphamap_fragment>',
          '#ifndef FLAT_SHADED',
          '{',
          '  vec3 poliV = isOrthographic ? vec3( 0.0, 0.0, 1.0 ) : normalize( vViewPosition );',
          '  float poliNV = abs( dot( normalize( vNormal ), poliV ) );',
          '  diffuseColor.a = mix( diffuseColor.a, 1.0, uRedeRasante * pow( 1.0 - poliNV, 1.5 ) );',
          '}',
          '#endif',
          /* Platibanda: a rede da cobertura vê-se contra o céu, que na página é o papel. Contra um fundo claro a chapa lê-se mais
             cheia e mais escura do que contra a parede (de fora vê-se o lado do fio à sombra); com a cobertura da fachada fundia-se
             com a página e só os postes se liam, como uma cerca. Fica mais cheia, sempre mais escura do que a cobertura */
          'diffuseColor.a = mix( diffuseColor.a, 1.0, uRedePlat * vPoliPlat );',
          /* Rede lisa (sem alphaMap, ver lodRede): as fiadas de losangos, que de longe não cabem em píxeis, ficam como riscas finas e
             regulares ao longo das fiadas (a altura na peça): um fio estreito e mais claro, onde o metal apanha a luz. O passo é o das
             fiadas (12,5 mm) dobrado as vezes precisas para ter entre 4 e 8 píxeis do aparelho na escala do quadro (uRedePasso: o
             passo em fiadas e a mistura com o dobro, os mesmos em toda a imagem, que lodRede acerta pela escala da câmara): as riscas
             ficam presas à peça e não deslizam quando a câmara roda (o passo não muda com a inclinação de cada face; na plataforma a
             escala não muda ao rodar). Numa face muito de lado, onde o passo fica abaixo de 3 píxeis, as riscas esbatem-se, sem moiré.
             Só na cor, com a média igual (o perfil do fio tem média zero) e a opacidade lisa: na opacidade desenhavam um tracejado
             sobre os postes por trás da rede, e os cartazes fixos (WebP com transparência) pagavam-nas caro. Assim a rede lisa lê-se
             metal distendido e não vidro fosco */
          '#ifndef USE_ALPHAMAP',
          '{',
          '  float poliFy = vPoliPos.y * 80.0;',
          '  float poliG = max( length( vec2( dFdx( poliFy ), dFdy( poliFy ) ) ), 1e-4 );',
          '  vec2 poliW = 0.5 + 0.5 * cos( vec2( 6.2832, 3.1416 ) * poliFy / uRedePasso.x );',
          '  poliW = ( poliW * poliW * poliW - 0.3125 ) / 0.6875;',
          '  float poliS = mix( poliW.x, poliW.y, uRedePasso.y ) * smoothstep( 2.5, 4.0, uRedePasso.x / poliG );',
          '  diffuseColor.rgb *= 1.0 + uRedeFiadas.x * poliS;',
          '}',
          '#endif'].join('\n'));
      });
      /* A sombra da malha: o mesmo desenho com losangos ao dobro do tamanho, recortado a meio. Com o filtro das sombras
         dá meia sombra com o desenho da malha, sem o serrilhado que os losangos verdadeiros dariam no mapa de sombras.
         Com a rede lisa, a mesma meia sombra sem desenho (abaixo). No perfil baixo a rede não faz sombra (poupa uma passagem). */
      if (P.redeSombra !== false) {
        var sa = s.alfa.clone();
        sa.repeat.set(0.5 / s.metros[0], 0.5 / s.metros[1]);
        sa.needsUpdate = true;
        REG.tex.push(sa);
        var d = new T.MeshDepthMaterial({depthPacking: T.RGBADepthPacking, alphaMap: sa, alphaTest: 0.5, side: T.DoubleSide});
        /* Rede lisa (ver lodRede): a sombra deixa o desenho da malha e passa a uma trama regular de 3 por 3 texels do mapa de
           sombras, com 4 de 9 cheios. O filtro PCF suave da biblioteca 3D pesa sempre um quadrado de 3 por 3 texels (os bordos com pesos que
           somam 1), por isso uma trama de período 3 dá uma meia sombra exatamente uniforme (44 %, perto da cobertura da malha, 45 %),
           sem desenho, sem grão e sem moiré, a qualquer escala. */
        var uL = {value: 0};
        d.onBeforeCompile = function (sh) {
          sh.uniforms.uPoliRedeLisa = uL;
          sh.fragmentShader = 'uniform float uPoliRedeLisa;\n' + sh.fragmentShader.replace('#include <alphamap_fragment>', [
            '#include <alphamap_fragment>',
            'if ( uPoliRedeLisa > 0.5 ) diffuseColor.a = mod( mod( floor( gl_FragCoord.x ), 3.0 ) + mod( floor( gl_FragCoord.y ), 3.0 ), 2.0 ) > 0.5 ? 1.0 : 0.0;'].join('\n'));
        };
        d.customProgramCacheKey = function () { return 'poli:redeSombra'; };
        /* Com corte (clipShadows), a biblioteca 3D desenha a sombra com um clone deste material, e o clone perdia o remendo: leva-o */
        d.clone = function () { var c = T.MeshDepthMaterial.prototype.clone.call(this); c.onBeforeCompile = d.onBeforeCompile; c.customProgramCacheKey = d.customProgramCacheKey; return c; };
        d.userData.lisa = uL;
        m.userData.profundidade = d;
        REG.mat.push(d);
      }
      return m;
    },
    /* Vidro escuro de vidro duplo (reflexão de cerca de 8 % de frente, a crescer em ângulo rasante) com o reflexo do céu;
       caixilho de alumínio natural. Na qualidade baixa, material padrão (4 % de frente) */
    janela: function (T, P) {
      var s = texturas(T, 'janela', P), m = P.q === 'baixa' ? new T.MeshStandardMaterial({color: 0xffffff, roughness: 1, metalness: 1})
        : new T.MeshPhysicalMaterial({color: 0xffffff, roughness: 1, metalness: 1, reflectivity: 0.72});
      m.map = s.cor; m.roughnessMap = s.dados; m.metalnessMap = s.dados;
      m.envMapIntensity = 2;
      return reflexoCeu(T, m, 1.5);
    },
    pv: function (T, P) {
      var s = texturas(T, 'pv', P), m = P.q === 'baixa' ? new T.MeshStandardMaterial({color: 0xffffff, roughness: 1, metalness: 1})
        : new T.MeshPhysicalMaterial({color: 0xffffff, roughness: 1, metalness: 1, clearcoat: 0.5, clearcoatRoughness: 0.12});
      m.map = s.cor; m.roughnessMap = s.dados; m.metalnessMap = s.dados;
      m.envMapIntensity = 0.75;
      m.userData.indicativo = true;
      return m;
    },
    pavInt: function (T, P) { return padrao(T, texturas(T, 'soalho', P, {gerador: 'madeira', tabuas: true}), {rug: 0.62, env: 0.8}); },
    madeira: function (T, P) { return padrao(T, texturas(T, 'madeira', P, {base: [196, 166, 124], n: Math.min(256, P.textura)}), {rug: 0.6, env: 0.8}); },
    tecido: function (T, P, opc) { var m = padrao(T, texturas(T, 'tecido', P, {n: 64}), {rug: 0.96, env: 0.7}); if (opc.corTecido) m.color.copy(lin(T, opc.corTecido)).multiplyScalar(255 / 150); return m; },
    colchao: function (T, P) { return padrao(T, texturas(T, 'colchao', P, {gerador: 'tecido', base: [232, 230, 224], n: 64}), {rug: 0.95, env: 0.7}); },
    lacado: function (T) { var m = new T.MeshStandardMaterial({color: lin(T, [236, 235, 231]), roughness: 0.32, metalness: 0}); return m; },
    louca: function (T) { return new T.MeshStandardMaterial({color: lin(T, [246, 246, 243]), roughness: 0.14, metalness: 0}); },
    vegetal: function (T, P) { var m = padrao(T, texturas(T, 'vegetal', P, {n: 128}), {rug: 0.8, env: 0.6}); m.side = T.DoubleSide; m.userData.semTampa = true; return m; },
    /* Eletrodomésticos claros (frigorífico, máquina de lavar): esmalte branco acetinado */
    eletro: function (T) { var m = new T.MeshStandardMaterial({color: lin(T, [230, 231, 231]), roughness: 0.3, metalness: 0.05}); m.envMapIntensity = 0.9; return m; },
    /* Ecrãs e placa de cozinhar: vidro quase preto, não negro puro, com o reflexo do céu reforçado (visto de cima reflete pouco) */
    ecra: function (T) { var m = new T.MeshStandardMaterial({color: lin(T, [26, 28, 32]), roughness: 0.14, metalness: 0.25}); m.envMapIntensity = 2.2; return reflexoCeu(T, m); }
  };

  /* Base das paredes junto ao chão: a mesma sombra de contacto do pavimento (CONTACTO), do lado da parede. A luz de céu das faces
     exteriores cai até forca junto ao terreno e volta ao normal a alcance metros de altura, numa curva suave. Só depois de
     M.definirSolo(y) com a cota do terreno no mundo; o corte da casa não a usa */
  var SOLO = {forca: 0.28, alcance: 1.1, papeis: ['painel', 'parede', 'laje']};
  function solo(m, u) {
    remendo(m, 'solo', function (sh) {
      sh.uniforms.uPoliSolo = u;
      sh.vertexShader = 'varying float vPoliSoloY;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPoliSoloY = ( modelMatrix * vec4( transformed, 1.0 ) ).y;');
      sh.fragmentShader = 'uniform vec3 uPoliSolo;\nvarying float vPoliSoloY;\n' + sh.fragmentShader.replace('#include <aomap_fragment>', [
        '#include <aomap_fragment>',
        '{ float poliT = 1.0 - smoothstep( 0.0, uPoliSolo.z, vPoliSoloY - uPoliSolo.x ); reflectedLight.indirectDiffuse *= 1.0 - uPoliSolo.y * poliT * poliT; }'].join('\n'));
    });
    return m;
  }

  /* opc: qualidade, papeis (lista a criar já; por omissão o exterior), juntas (false tira as juntas desenhadas), corTecido [r, g, b].
     M.definirSolo(y): a cota do terreno (y do mundo) para a sombra de contacto na base das paredes (ver SOLO) */
  function materiais(T, opc) {
    T = TT(T); opc = opc || {};
    var P = opc.qualidade ? perfil(opc.qualidade) : perfilAtual(), M = {}, uSolo = {value: new T.Vector3(-1e4, SOLO.forca, SOLO.alcance)};
    if (opc.aniso) P.aniso = opc.aniso;
    function obter(k) {
      if (M[k]) return M[k];
      if (!FAB[k]) return null;
      var m = FAB[k](T, P, opc);
      if (SOLO.papeis.indexOf(k) >= 0) solo(m, uSolo);
      m.name = 'poli-' + k;
      m.userData.papel = k;
      if (INTERIOR.indexOf(k) >= 0 && k !== 'parInt' && k !== 'pavInt') m.userData.indicativo = true;
      REG.mat.push(m);
      M[k] = m;
      return m;
    }
    (opc.papeis || EXTERIOR).forEach(obter);
    Object.defineProperty(M, 'obter', {value: obter, enumerable: false});
    Object.defineProperty(M, 'perfil', {value: P, enumerable: false});
    Object.defineProperty(M, 'definirSolo', {value: function (y) { uSolo.value.x = typeof y === 'number' ? y : -1e4; }, enumerable: false});
    /* Liberta os materiais deste conjunto; as texturas ficam em cache para o próximo (mudar de tema não as refaz) */
    Object.defineProperty(M, 'libertar', {value: function () {
      Object.keys(M).forEach(function (k) {
        var m = M[k], d = m.userData.profundidade;
        [m, d].forEach(function (x) { if (!x) return; x.dispose(); var i = REG.mat.indexOf(x); if (i >= 0) REG.mat.splice(i, 1); });
        delete M[k];
      });
    }, enumerable: false});
    return M;
  }

  /* Chave de material de uma caixa de POLI_GEO.caixas(): a cobertura tem acabamento próprio, as divisórias são parede interior */
  function papel(c) {
    if (c.grupo === 'cobertura' && c.papel === 'laje') return 'cobertura';
    if (c.grupo === 'interior' && c.papel === 'parede') return 'parInt';
    /* Eletrodomésticos do mobiliário: televisão e placa em vidro escuro, cuba em alumínio, frigorífico e máquina de lavar claros */
    if (c.papel === 'eletro') return /televis|placa/.test(c.nome || '') ? 'ecra' : /cuba/.test(c.nome || '') ? 'alu' : 'eletro';
    return c.papel;
  }

  /* ========== Geometria: UV em metros, caixas e junção ========== */

  /* UV em metros reais (vezes escala) por face, pela normal dominante: as texturas não esticam e seguem de caixa em caixa.
     opc.origem [x, y, z] desloca a origem. Serve para geometria junta. */
  function uvMundo(g, escala, opc) {
    opc = opc || {}; escala = escala || 1;
    var T = TT(opc.T), p = g.attributes.position, o = opc.origem || [0, 0, 0];
    if (!g.attributes.normal) g.computeVertexNormals();
    var n = g.attributes.normal, uv = new Float32Array(p.count * 2);
    for (var i = 0; i < p.count; i++) {
      var x = p.getX(i) - o[0], y = p.getY(i) - o[1], z = p.getZ(i) - o[2], nx = n.getX(i), ny = n.getY(i), nz = n.getZ(i);
      var ax = Math.abs(nx), ay = Math.abs(ny), az = Math.abs(nz), u, v;
      if (ax >= ay && ax >= az) { u = nx > 0 ? -z : z; v = y; } else if (ay >= az) { u = x; v = ny > 0 ? -z : z; } else { u = nz > 0 ? x : -x; v = y; }
      uv[2 * i] = u * escala; uv[2 * i + 1] = v * escala;
    }
    g.setAttribute('uv', new T.BufferAttribute(uv, 2));
    return g;
  }
  /* Geometria de uma caixa de POLI_GEO.caixas(), posicionada em metros do projeto (mais opc.dy em altura), com UV:
     em metros na maioria dos papéis; de 0 a 1 na face do vão (caixilho à volta) e em módulos de 1 por 2 m no fotovoltaico.
     A malha (rede) sai num só plano a meio da espessura, com as duas faces, salvo opc.plano === false. */
  var MODULO = [1, 2];
  function caixa(T, c, opc) {
    T = TT(T); opc = opc || {};
    var k = opc.papel || papel(c), dy = opc.dy || 0, w = c.x[1] - c.x[0], h = c.y[1] - c.y[0], d = c.z[1] - c.z[0];
    var cx = (c.x[0] + c.x[1]) / 2, cy = (c.y[0] + c.y[1]) / 2, cz = (c.z[0] + c.z[1]) / 2, g;
    if (k === 'rede' && opc.plano !== false) {
      g = d <= w ? new T.PlaneGeometry(w, h) : new T.PlaneGeometry(d, h).rotateY(Math.PI / 2);
    } else g = new T.BoxGeometry(w, h, d);
    var P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv;
    for (var i = 0; i < P.count; i++) {
      var nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i), u = U.getX(i), v = U.getY(i);
      if (k === 'janela') {
        if (Math.abs(nz) < 0.5) { u = 0.004; v = 0.5; }
      } else if (k === 'pv') {
        if (Math.abs(ny) > 0.5) { u *= Math.max(1, Math.round(w / MODULO[0])); v *= Math.max(1, Math.round(d / MODULO[1])); } else { u = 0.004; v = 0.004; }
      } else {
        var x = P.getX(i) + cx, y = P.getY(i) + cy, z = P.getZ(i) + cz, ax = Math.abs(nx), ay = Math.abs(ny), az = Math.abs(nz);
        if (ax >= ay && ax >= az) { u = nx > 0 ? -z : z; v = y; } else if (ay >= az) { u = x; v = ny > 0 ? -z : z; } else { u = nz > 0 ? x : -x; v = y; }
      }
      U.setXY(i, u, v);
    }
    if (c.rx) g.rotateX(c.rx);
    if (c.rz) g.rotateZ(c.rz);
    g.translate(cx, cy + dy, cz);
    /* Rede: marca a da cobertura, que é a platibanda (ver FAB.rede). Todas as redes levam o atributo, para se juntarem numa geometria */
    if (k === 'rede') g.setAttribute('poliPlat', new T.BufferAttribute(new Float32Array(P.count).fill(c.grupo === 'cobertura' ? 1 : 0), 1));
    return g;
  }
  /* Junta geometrias (indexadas ou não) numa só, com os atributos que todas têm. Liberta as originais se opc.libertar */
  function juntar(T, lista, opc) {
    T = TT(T); opc = opc || {};
    lista = lista.filter(Boolean);
    if (!lista.length) return new T.BufferGeometry();
    var nomes = Object.keys(lista[0].attributes).filter(function (a) { return lista.every(function (g) { return g.attributes[a] && g.attributes[a].itemSize === lista[0].attributes[a].itemSize; }); });
    var nv = 0, ni = 0;
    lista.forEach(function (g) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; });
    var out = new T.BufferGeometry(), arr = {}, idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni), ov = 0, oi = 0;
    nomes.forEach(function (a) { arr[a] = new Float32Array(nv * lista[0].attributes[a].itemSize); });
    lista.forEach(function (g) {
      var c = g.attributes.position.count;
      nomes.forEach(function (a) {
        var at = g.attributes[a], s = at.itemSize;
        for (var i = 0; i < c; i++) for (var j = 0; j < s; j++) arr[a][(ov + i) * s + j] = at.getComponent ? at.getComponent(i, j) : at.array[i * s + j];
      });
      if (g.index) { for (var i = 0; i < g.index.count; i++) idx[oi + i] = g.index.getX(i) + ov; oi += g.index.count; }
      else { for (i = 0; i < c; i++) idx[oi + i] = ov + i; oi += c; }
      ov += c;
      if (opc.libertar) g.dispose();
    });
    nomes.forEach(function (a) { out.setAttribute(a, new T.BufferAttribute(arr[a], lista[0].attributes[a].itemSize)); });
    out.setIndex(new T.BufferAttribute(idx, 1));
    out.computeBoundingSphere();
    out.computeBoundingBox();
    return out;
  }

  /* ========== Corte com tampa ========== */

  /* Plano de corte horizontal partilhado. altura(y) corta acima de y; ligar(false) desliga e volta às faces só da frente.
     cor: cor de secção em sRGB (o que se vê no ecrã), por omissão um cinzento-pedra escuro. */
  function corte(T, opc) {
    T = TT(T); opc = opc || {};
    var plano = new T.Plane(new T.Vector3(0, -1, 0), 1e6), u = {uSeccao: {value: new T.Color(opc.cor || '#4a4846')}}, mats = [], ligado = false, y = 1e6;
    var c = {
      plano: plano, uniforms: u, materiais: mats,
      altura: function (v) { y = v; if (ligado) plano.constant = v; return c; },
      ligar: function (on) {
        on = !!on;
        if (on === ligado) return c;
        ligado = on;
        plano.constant = on ? y : 1e6;
        mats.forEach(function (m) { if (m.userData.tampa) { m.side = on ? T.DoubleSide : m.userData.ladoOriginal; m.needsUpdate = true; } });
        return c;
      },
      ligado: function () { return ligado; },
      cor: function (css) { u.uSeccao.value.set(css); return c; },
      /* Compila de antemão as duas variantes (com e sem tampa), para o primeiro corte não engasgar */
      preparar: function (ren, cena, cam) { var era = ligado; c.ligar(true); ren.compile(cena, cam); c.ligar(false); ren.compile(cena, cam); c.ligar(era); return c; }
    };
    return c;
  }
  /* Aplica o corte a um material (ou lista). Com tampa (salvo semTampa ou opc.tampa === false), as faces de trás que se veem
     pelo corte pintam-se na cor de secção: a parede cortada lê-se maciça. As sombras também se cortam. */
  function cortar(m, c, opc) {
    if (Array.isArray(m)) { m.forEach(function (x) { cortar(x, c, opc); }); return m; }
    if (!m) return m;
    opc = opc || {};
    var T = TT(opc.T);
    if (c.materiais.indexOf(m) >= 0) return m;
    c.materiais.push(m);
    m.clippingPlanes = [c.plano];
    m.clipShadows = true;
    if (opc.tampa === false || m.userData.semTampa) { m.needsUpdate = true; return m; }
    m.userData.tampa = true;
    m.userData.ladoOriginal = m.side;
    m.shadowSide = T.BackSide;
    if (c.ligado()) m.side = T.DoubleSide;
    remendo(m, 'tampa', function (sh) {
      sh.uniforms.uSeccao = c.uniforms.uSeccao;
      sh.fragmentShader = 'uniform vec3 uSeccao;\n' + sh.fragmentShader.replace('#include <dithering_fragment>',
        '#include <dithering_fragment>\n#ifdef DOUBLE_SIDED\n  if ( ! gl_FrontFacing ) gl_FragColor = vec4( uSeccao, 1.0 );\n#endif');
    });
    return m;
  }

  /* ========== Chão ========== */

  /* Relva, a mesma nas duas páginas: depois do lancil, uma faixa de verde natural e pouco saturado, cheia nos primeiros
     1,6 m, que desvanece suave até 3 m para o fundo da página, sem aresta dura e sem halo claro. No tema escuro quase não se vê:
     acaba perto do lancil e fica muito transparente.
     claro, escuro: desvanecer [início, fim] em metros a partir do bordo do pavimento. Quando a página dá o alcance (o que cabe no
     quadro, ver definirAlcance), a faixa encolhe na mesma proporção para caber.
     luz: a luz de céu da relva por tema (a relva ao sol fica verde médio, perto de 150 no ecrã, e à sombra sem anel escuro).
     opacidadeEscuro: a opacidade da relva no tema escuro. */
  /* Sombra de contacto do edifício no pavimento: ceu, a fração da luz de céu que se perde junto à base; alcance, metros até voltar ao
     normal; sol, a parte dessa perda que vale também para o sol direto (o canto entre a parede e o chão) */
  var CONTACTO = {ceu: 0.5, alcance: 1.3, sol: 0.4};
  var RELVA = {claro: [2.3, 3.0], escuro: [0.1, 0.9], luz: {claro: 2.4, escuro: 1.4}, opacidadeEscuro: 0.12};
  /* Perfis do chão: só muda a largura do pavimento à volta do edifício. amplo (landing), compacto (plataforma, quadros pequenos) */
  var CHAO = {
    amplo: {margem: 2.2},
    compacto: {margem: 1.4}
  };
  /* Plano de chão: pavimento claro em volta do edifício (margem), lancil, relva à volta, e a relva desvanece até ao
     fundo da página (o canvas é transparente: o fundo continua a ser o da página). Recebe sombra.
     opc: limites ({x, z} da planta, um ou vários blocos), y (cota; por omissão o terreno), margem (pavimento, m),
     desvanecer [início, fim] em metros a partir do pavimento (fixo nos dois temas; sem ele, o da relva para o tema, ver RELVA),
     alcance (m a partir do pavimento que cabem no quadro: o desvanecer da relva encolhe para caber),
     perfil ('amplo' | 'compacto'), tema, raio (cantos do passeio, m; 0,3 quase retos),
     luzRelva (multiplica a luz de céu da relva: à sombra fica perto de 40 % da relva ao sol, como numa fotografia, em vez de
     cair quase a preto com o tom de filme), opacidadeEscuro (opacidade da relva no tema escuro: sem halo verde sobre o fundo
     escuro), qualidade. */
  function chao(T, opc) {
    T = TT(T); opc = opc || {};
    var P = opc.qualidade ? perfil(opc.qualidade) : perfilAtual(), G = geo(), PF = CHAO[opc.perfil] || CHAO.amplo;
    var L = opc.limites || (G && G.limites) || {x: [-10, 10], z: [-10, 10]};
    var y = opc.y !== undefined ? opc.y : (G ? G.limites.terreno : 0), margem = opc.margem !== undefined ? opc.margem : PF.margem;
    var tema = opc.tema === 'escuro' ? 'escuro' : 'claro', fixo = opc.desvanecer || null, alcance = opc.alcance !== undefined ? opc.alcance : null;
    /* Desvanecer da relva para o tema; quando a página dá um alcance mais curto, a faixa encolhe na mesma proporção (a mesma forma).
       Com alcance 0 (o quadro corta o próprio edifício) a relva acaba logo no lancil */
    function banda(t) {
      var f = RELVA[t], k = alcance !== null && alcance >= 0 ? Math.min(1, alcance / f[1]) : 1;
      return [f[0] * k, Math.max(0.02, f[1] * k)];
    }
    var fade = fixo || banda(tema);
    var sp = texturas(T, 'pavExt', P), sr = texturas(T, 'relva', P, {n: 128});
    var alfaEsc = opc.opacidadeEscuro !== undefined ? opc.opacidadeEscuro : RELVA.opacidadeEscuro;
    var U = {uPav: {value: sp.cor}, uRelva: {value: sr.cor}, uPavM: {value: new T.Vector2(sp.metros[0], sp.metros[1])}, uRelvaM: {value: new T.Vector2(sr.metros[0], sr.metros[1])},
      uRet: {value: new T.Vector4()}, uFade: {value: new T.Vector2(fade[0], fade[1])}, uLados: {value: new T.Vector4(1, 1, 1, 1)}, uRaio: {value: opc.raio !== undefined ? opc.raio : 0.3}, uTom: {value: 1},
      uPoliRelvaLuz: {value: RELVA.luz.claro}, uPoliRelvaAlfa: {value: 1}, uPe: {value: [new T.Vector4(), new T.Vector4(), new T.Vector4(), new T.Vector4()]}, uPeK: {value: new T.Vector4()}, uAO: {value: new T.Vector3(CONTACTO.ceu, CONTACTO.alcance, CONTACTO.sol)}};
    var luzFixa = opc.luzRelva !== undefined ? opc.luzRelva : null;
    var m = new T.MeshStandardMaterial({color: 0xffffff, roughness: 0.9, metalness: 0, transparent: true});
    m.envMapIntensity = 0.85;
    m.userData.semTampa = true;
    m.userData.uniforms = U;
    m.onBeforeCompile = function (sh) {
      Object.keys(U).forEach(function (k) { sh.uniforms[k] = U[k]; });
      sh.vertexShader = 'varying vec3 vPoliMundo;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPoliMundo = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
      sh.fragmentShader = [
        'varying vec3 vPoliMundo;',
        'uniform sampler2D uPav; uniform sampler2D uRelva; uniform vec2 uPavM; uniform vec2 uRelvaM; uniform vec4 uRet; uniform vec2 uFade; uniform vec4 uLados; uniform float uRaio; uniform float uTom;',
        'uniform float uPoliRelvaLuz; uniform float uPoliRelvaAlfa; uniform vec4 uPe[ 4 ]; uniform vec4 uPeK; uniform vec3 uAO;',
        /* Contacto com a pegada r (retângulo x0, z0, x1, z1 de cantos vivos): 1 junto à base, 0 a uAO.y metros, em curva suave */
        'float poliPe( vec2 p, vec4 r ) { vec2 q = abs( p - ( r.xy + r.zw ) * 0.5 ) - ( r.zw - r.xy ) * 0.5;',
        '  float t = 1.0 - smoothstep( 0.0, uAO.y, length( max( q, 0.0 ) ) ); return t * t; }',
        'float poliRet( vec2 p ) { vec2 c = ( uRet.xy + uRet.zw ) * 0.5; vec2 h = ( uRet.zw - uRet.xy ) * 0.5 - uRaio; vec2 q = abs( p - c ) - h;',
        '  return length( max( q, 0.0 ) ) + min( max( q.x, q.y ), 0.0 ) - uRaio; }',
        /* Distância para o desvanecer: a mesma, com cada lado esticado pela sua fração do alcance (uLados: -x, +x, -z, +z) */
        'float poliRetF( vec2 p ) { vec2 c = ( uRet.xy + uRet.zw ) * 0.5; vec2 h = ( uRet.zw - uRet.xy ) * 0.5 - uRaio; vec2 q = abs( p - c ) - h;',
        '  vec2 k = max( vec2( p.x < c.x ? uLados.x : uLados.y, p.y < c.y ? uLados.z : uLados.w ), 0.02 );',
        '  return length( max( q, 0.0 ) / k ) + min( max( q.x, q.y ), 0.0 ) - uRaio; }',
        sh.fragmentShader].join('\n')
        .replace('#include <map_fragment>', [
          'vec2 pw = vPoliMundo.xz;',
          'float dR = poliRet( pw );',
          'vec3 cPav = sRGBToLinear( texture2D( uPav, pw / uPavM ) ).rgb;',
          'vec3 cRel = sRGBToLinear( texture2D( uRelva, pw / uRelvaM ) ).rgb;',
          'float fw = max( fwidth( dR ), 1e-4 );',
          'float mRel = smoothstep( 0.12 - fw, 0.12 + fw, dR );',
          'float lancil = smoothstep( -fw, fw, dR ) * ( 1.0 - mRel );',
          'vec3 cor = mix( cPav, cRel, mRel );',
          'cor = mix( cor, cPav * 1.08, lancil );',
          'diffuseColor.rgb *= cor * mix( 1.0, uTom, mRel );',
          'diffuseColor.a *= ( 1.0 - smoothstep( uFade.x, uFade.y, poliRetF( pw ) ) ) * mix( 1.0, uPoliRelvaAlfa, mRel );',
          /* Sombra de contacto: junto às paredes o próprio edifício tapa metade do céu; a luz de céu do pavimento cai até uAO.x junto
             à base e volta ao normal a uAO.y metros, numa curva suave (sem textura, sem grão). O sol direto perde só uAO.z dessa fração */
          'float poliOc = max( max( uPeK.x * poliPe( pw, uPe[ 0 ] ), uPeK.y * poliPe( pw, uPe[ 1 ] ) ), max( uPeK.z * poliPe( pw, uPe[ 2 ] ), uPeK.w * poliPe( pw, uPe[ 3 ] ) ) );',
          'poliOc = 1.0 - uAO.x * poliOc;'].join('\n'))
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix( 0.86, 0.98, mRel );')
        .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= mix( 1.0, uPoliRelvaLuz, mRel ) * poliOc;\nreflectedLight.directDiffuse *= 1.0 - uAO.z * ( 1.0 - poliOc );');
    };
    m.customProgramCacheKey = function () { return 'poli:chao4'; };
    m.extensions = {derivatives: true};
    var g = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), mesh = new T.Mesh(g, m);
    mesh.receiveShadow = true;
    mesh.castShadow = false;
    mesh.renderOrder = -1;
    mesh.name = 'poli-chao';
    /* Pegadas para a sombra de contacto: opc.pegada (um retângulo {x, z} ou até quatro, cada um com k de 0 a 1 para os blocos que
       ainda estão a nascer), ou a da geometria mestre: as empenas e a malha das varandas, sem a rampa */
    var PE = opc.pegada || (G ? {x: [-G.dados.pegada.x, G.dados.pegada.x], z: [-G.dados.malha.z, G.dados.malha.z]} : {x: L.x, z: L.z});
    function pegadas(pe) {
      pe = [].concat(pe).slice(0, 4);
      for (var i = 0; i < 4; i++) {
        var r = pe[i];
        if (r) U.uPe.value[i].set(r.x[0], r.z[0], r.x[1], r.z[1]); else U.uPe.value[i].set(0, 0, 0, 0);
        U.uPeK.value.setComponent(i, r ? (r.k !== undefined ? cl(r.k) : 1) : 0);
      }
    }
    function definirLimites(lim, pegada) {
      L = lim || L;
      if (pegada) PE = pegada;
      var x0 = L.x[0] - margem, x1 = L.x[1] + margem, z0 = L.z[0] - margem, z1 = L.z[1] + margem, f = Math.max(0.5, U.uFade.value.y + 1);
      U.uRet.value.set(x0, z0, x1, z1);
      pegadas(PE);
      mesh.scale.set(x1 - x0 + 2 * f, 1, z1 - z0 + 2 * f);
      mesh.position.set((x0 + x1) / 2, y, (z0 + z1) / 2);
      mesh.updateMatrixWorld();
    }
    /* No tema escuro a relva escurece um pouco e fica mais transparente, para se fundir com o fundo escuro sem fazer um halo
       verde nem parecer um foco de luz; sem desvanecer fixo, o chão acaba mais perto */
    function definirTema(t) {
      tema = t === 'escuro' ? 'escuro' : 'claro';
      U.uTom.value = tema === 'escuro' ? 0.62 : 1;
      U.uPoliRelvaAlfa.value = tema === 'escuro' ? alfaEsc : 1;
      U.uPoliRelvaLuz.value = luzFixa !== null ? luzFixa : RELVA.luz[tema];
      if (!fixo) { var f = banda(tema); U.uFade.value.set(f[0], f[1]); definirLimites(L); }
    }
    definirLimites(L);
    definirTema(tema);
    function libertarChao() {
      if (mesh.parent) mesh.parent.remove(mesh);
      g.dispose(); m.dispose();
      var i = REG.chao.indexOf(libertarChao); if (i >= 0) REG.chao.splice(i, 1);
    }
    REG.chao.push(libertarChao);
    return {
      malha: mesh, material: m, uniforms: U,
      /* As texturas do chão (vão por uniformes): para as soltar da placa gráfica ao desmontar, como as dos materiais */
      texturas: [sp.cor, sr.cor],
      definirLimites: definirLimites,
      definirAltura: function (v) { y = v; definirLimites(L); },
      definirDesvanecer: function (a, b) { fixo = [a, b]; U.uFade.value.set(a, b); definirLimites(L); },
      /* O que cabe no quadro para lá do pavimento (m): a relva desvanece com a forma de RELVA, encolhida para acabar antes da borda.
         lados (opcional): a fração desse alcance em cada lado [-x, +x, -z, +z], para a relva encolher só do lado de uma borda */
      definirAlcance: function (r, lados) {
        var k = lados || [1, 1, 1, 1], f;
        U.uLados.value.set(k[0], k[1], k[2], k[3]);
        alcance = r !== undefined && r !== null ? Math.max(0, r) : null; fixo = null;
        f = banda(tema); U.uFade.value.set(f[0], f[1]); definirLimites(L);
      },
      definirTema: definirTema,
      definirRaio: function (r) { U.uRaio.value = r; },
      definirLuzRelva: function (v) { luzFixa = v; U.uPoliRelvaLuz.value = v; },
      libertar: libertarChao
    };
  }

  /* ========== Interface e malhas ========== */

  /* Cor de interface (sRGB, como no CSS) já em linear, para dar no ecrã a cor exata com ui() */
  function corUI(T, css) { return new (TT(T)).Color(css).convertSRGBToLinear(); }
  /* Material de interface (seleção a laranja, etiquetas, marcadores): sem tom de filme e com a textura lida como sRGB.
     A cor tem de vir de corUI (ou ser convertida para linear) para sair igual ao CSS. */
  function ui(T, m) {
    T = TT(T);
    m.toneMapped = false;
    if (m.map) m.map.encoding = T.sRGBEncoding;
    m.needsUpdate = true;
    return m;
  }
  /* Sombras e ordem de desenho segundo o papel: a malha desenha-se depois do resto e faz meia sombra (com alphaMap, ou uniforme
     quando está lisa), salvo no perfil baixo; fica anotada no material, para lodRede trocar o desenho da sombra */
  function preparar(mesh, chave) {
    var m = mesh.material || {}, ud = m.userData || {};
    chave = chave || ud.papel;
    mesh.receiveShadow = true;
    mesh.castShadow = chave !== 'janela' && chave !== 'rede';
    if (chave === 'rede') {
      mesh.renderOrder = 2;
      if (ud.lod && ud.lod.malhas.indexOf(mesh) < 0) ud.lod.malhas.push(mesh);
      if (ud.profundidade) { mesh.customDepthMaterial = ud.profundidade; mesh.castShadow = true; }
    }
    return mesh;
  }

  /* ========== Nível de detalhe da rede ========== */

  /* Metal da rede em fração da área (45 %): o que os mipmaps do alphaMap dão de longe, e a opacidade da rede lisa.
     FIADAS: contraste das riscas das fiadas na rede lisa [na cor, na opacidade]; só na cor, a opacidade fica lisa (ver FAB.rede).
     PLATIBANDA: quanto a rede da cobertura fecha a mais, de 0 a 1 (ver FAB.rede).
     SOL_REDE: com o sol abaixo destes graus a rede lisa deixa de fazer sombra: a meia sombra uniforme, esticada pelo sol rasante na
     cobertura e nas lajes, fazia bandas onduladas; a essa hora a sombra dos postes e das lajes chega para ler a luz */
  var COBERTURA_REDE = 0.45, FIADAS = [0.16, 0], PLATIBANDA = 0.33, SOL_REDE = 10, _dir = null;
  /* Píxeis do aparelho por metro, no sítio da rede */
  function pxPorMetro(T, cam, ren, opc, L) {
    var h = (ren && ren.domElement && ren.domElement.height) || 1000;
    if (cam.isOrthographicCamera) return h * (cam.zoom || 1) / Math.max(1e-6, cam.top - cam.bottom);
    var p = opc.ponto, malha = L.malhas[0];
    if (!p && malha) {
      if (!malha.geometry.boundingSphere) malha.geometry.computeBoundingSphere();
      p = malha.geometry.boundingSphere.center.clone().applyMatrix4(malha.matrixWorld);
    }
    var d = p ? cam.getWorldPosition(new T.Vector3()).distanceTo(p) : 40;
    return h / (2 * d * Math.tan((cam.fov || 50) * RAD / 2) / (cam.zoom || 1));
  }
  /* Rede de metal distendido, a mesma regra nas duas páginas. De longe os losangos (25 mm de passo na vertical, encurtados pela
     inclinação da câmara) ficam abaixo de três píxeis do aparelho e o desenho dá moiré: aí a rede passa a lisa (sem alphaMap), com a
     mesma cobertura média e menos reflexo do céu (metal cinzento, não vidro fumado), e a sombra recortada, que a essa escala se lia
     como grão, passa a meia sombra uniforme (ver a sombra em FAB.rede). De perto volta a malha verdadeira, com o desenho da sombra.
     Folga de 15 % no limiar, para não oscilar. Barato: só muda o material quando passa o limiar.
     Chamar antes de cada desenho, depois de pôr a câmara e o tamanho da tela. Devolve true quando a rede está lisa.
     m: o material 'rede' (ou o conjunto de materiais); cam: câmara ortográfica ou de perspetiva; ren: o renderizador (os píxeis
     do aparelho, e o mapa de sombras que se refaz quando muda); opc: malhas (por omissão as que passaram por preparar), limiar
     (píxeis, 3), ponto (Vector3 do mundo, para a perspetiva; por omissão o centro da primeira malha), forcar (reaplica). */
  function lodRede(m, cam, ren, opc) {
    opc = opc || {};
    if (m && !m.isMaterial && m.rede) m = m.rede;
    var L = m && m.userData && m.userData.lod;
    if (!L || !cam) return false;
    var T = TT(opc.T);
    _dir = _dir || new T.Vector3();
    var dy = cam.getWorldDirection(_dir).y, px = pxPorMetro(T, cam, ren, opc, L) * 0.025 * Math.max(0.2, Math.sqrt(Math.max(0, 1 - dy * dy)));
    var lim = opc.limiar || 3, lisa = L.lisa ? px < lim * 1.15 : px < lim;
    var el = SOL_REN && ren ? SOL_REN.get(ren) : undefined, semSombra = lisa && el !== undefined && el < SOL_REDE;
    L.px = px;
    /* Passo das riscas da rede lisa para esta escala (ver FAB.rede): uma potência de 2 em fiadas, com a mistura para o dobro */
    var up = m.userData.passo;
    if (up) { var lk = Math.log(8 / Math.max(px, 1e-3)) / Math.LN2, fl = Math.floor(lk); up.value.set(Math.pow(2, fl + 1), lk - fl); }
    if (lisa === L.lisa && semSombra === L.semSombra && !opc.forcar) return lisa;
    L.lisa = lisa;
    L.semSombra = semSombra;
    m.alphaMap = lisa ? null : L.alfa;
    m.opacity = lisa ? L.cobertura : 1;
    if (L.env !== undefined) m.envMapIntensity = lisa ? L.envLisa : L.env;
    m.needsUpdate = true;
    var d = m.userData.profundidade;
    if (d && d.userData.lisa) d.userData.lisa.value = lisa ? 1 : 0;
    (opc.malhas || L.malhas).forEach(function (o) { o.customDepthMaterial = d; o.castShadow = !!d && !semSombra; });
    if (ren && ren.shadowMap) ren.shadowMap.needsUpdate = true;
    return lisa;
  }

  /* ========== Libertar ========== */

  function libertar() {
    REG.env.slice().forEach(function (f) { f(); });
    REG.chao.slice().forEach(function (f) { f(); });
    REG.mat.forEach(function (m) { m.dispose(); });
    REG.tex.forEach(function (t) { t.dispose(); });
    REG.mat.length = 0; REG.tex.length = 0;
    Object.keys(CACHE).forEach(function (k) { delete CACHE[k]; });
  }

  var api = {
    versao: '1.2',
    qualidade: qualidade,
    perfil: perfil,
    resolucao: resolucao,
    razao: razao,
    dimensionar: dimensionar,
    msaa: msaa,
    MSAA_PX: MSAA_PX,
    configurar: configurar,
    ambiente: function (T, ren, cena, opc) { var a = ambiente(T, ren, cena, opc); REG.env.push(a.libertar); return a; },
    luzDe: luzDe,
    materiais: materiais,
    papel: papel,
    papeis: {exterior: EXTERIOR.slice(), interior: INTERIOR.slice()},
    caixa: caixa,
    juntar: juntar,
    uvMundo: uvMundo,
    corte: corte,
    cortar: cortar,
    chao: chao,
    corUI: corUI,
    ui: ui,
    preparar: preparar,
    lodRede: lodRede,
    /* Cores base (sRGB) dos materiais, só para ler */
    cores: function () { var o = {}; Object.keys(COR).forEach(function (k) { o[k] = COR[k].slice(); }); return o; },
    /* Tempos de geração das texturas (ms), para medir */
    tempos: function () { var o = {}; Object.keys(CACHE).forEach(function (k) { o[k] = Math.round(CACHE[k].ms); }); return o; },
    libertar: libertar
  };
  return api;
})();
