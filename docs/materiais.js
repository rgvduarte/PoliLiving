/* Aspeto realista do edifício-tipo PoliLiving: materiais, luz, chão e corte, partilhados pela landing e pela plataforma,
   como geometria.js é a fonte da forma. Só depende do three r128, recebido por argumento (T) ou lido de window.THREE
   quando cada função é chamada, nunca ao carregar este ficheiro (a landing carrega o three com defer).
   Texturas desenhadas em canvas no navegador, com aleatório de semente fixa: o mesmo aspeto em todas as visitas, sem imagens.
   Metros e eixos de geometria.js: x ao longo das fachadas com varandas, y para cima, z positivo para a frente da entrada.

   API
   qualidade(opc)               'alta' | 'media' | 'baixa' por heurística (toque, largura, núcleos, memória). ?qualidade=baixa força.
   perfil(q)                    {textura, sombra, teto, rede, aniso}: lado das texturas, mapa de sombras, teto do pixelRatio, malha
                                com alphaMap ('alpha') ou só cor translúcida ('cor'), anisotropia.
   configurar(ren, opc)         sRGB, ACES com exposição calibrada, sombras PCF suaves, recorte local, teto do pixelRatio. Devolve o perfil.
   ambiente(T, ren, cena, opc)  céu procedimental em scene.environment (PMREM), sol com sombra ajustada ao edifício, luz de céu.
                                Devolve {sol, ceu, estado, ambiente(), definirSol(az, el), definirNorte(graus), definirTema(t),
                                definirExposicao(e), ajustarSombra(lim), atualizarAmbiente(), direcao(), libertar()}.
                                O PMREM só se refaz quando o sol anda mais de 7 graus, cruza o horizonte ou o tema muda.
   materiais(T, opc)            um material por papel: exterior, interior, mobiliário e chão. M.obter(chave) cria os que faltam.
   papel(c)                     chave de material de uma caixa de POLI_GEO.caixas().
   caixa(T, c, opc)             geometria de uma caixa, já posicionada, com UV certas para o papel (metros, ou por caixa no vidro
                                e no fotovoltaico); a malha das varandas sai num só plano com as duas faces.
   juntar(T, lista)             junta geometrias numa só (posição, normal, UV), para poucas chamadas de desenho.
   uvMundo(geo, escala, opc)    UV em metros reais por face, por projeção segundo a normal.
   corte(T, opc), cortar(m, c)  corte por altura com tampa: a face de trás vista pelo corte pinta-se na cor de secção.
   chao(T, opc)                 pavimento claro junto ao edifício e relva à volta, a desvanecer para o fundo da página.
   ui(T, m), corUI(T, css)      materiais de interface (seleção, etiquetas): cor exata, sem tom de filme.
   preparar(mesh, chave)        sombras e ordem de desenho de uma malha segundo o papel.
   libertar()                   liberta texturas, ambientes, chãos e materiais criados aqui.

   Indicativo: o fotovoltaico, a mobília que não está no projeto e os sensores não são desenhados aqui como certos;
   os materiais 'pv' e de mobiliário trazem userData.indicativo = true para as páginas o dizerem. */
var POLI_MAT = (function () {
  'use strict';
  var RAD = Math.PI / 180;
  /* Tudo o que este módulo cria e tem de libertar */
  var REG = {tex: [], mat: [], env: [], chao: []}, CACHE = {}, ATUAL = {q: null};
  /* Exposição calibrada: a parede branca ao sol fica quase branca, a da sombra num cinzento claro frio */
  var EXPOSICAO = 1.0;

  function TT(T) { return T || window.THREE; }
  function cl(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  function suave(t) { t = cl(t); return t * t * (3 - 2 * t); }
  function mix(a, b, t) { return a + (b - a) * t; }
  function mixc(a, b, t) { return [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)]; }
  function geo() { return window.POLI_GEO || null; }

  /* ========== Qualidade ========== */

  var PERFIS = {
    alta: {textura: 512, sombra: 2048, teto: 2, rede: 'alpha', aniso: 8},
    media: {textura: 512, sombra: 2048, teto: 1.5, rede: 'alpha', aniso: 4},
    baixa: {textura: 256, sombra: 1024, teto: 1.25, rede: 'cor', aniso: 2}
  };
  function qualidade(opc) {
    opc = opc || {};
    if (PERFIS[opc.forcar]) return opc.forcar;
    try { var m = /[?&]qualidade=(alta|media|baixa)\b/.exec(location.search); if (m) return m[1]; } catch (e) { /* sem location */ }
    var n = navigator, toque = !!(window.matchMedia && matchMedia('(pointer: coarse)').matches);
    if (n.connection && n.connection.saveData) return 'baixa';
    var w = Math.min(window.innerWidth || 1024, (window.screen && screen.width) || 1e4);
    var nucleos = n.hardwareConcurrency || 4, mem = n.deviceMemory || (toque ? 4 : 8), p = toque ? 0 : 2;
    p += nucleos >= 8 ? 1 : nucleos <= 2 ? -2 : nucleos <= 4 ? -1 : 0;
    p += mem >= 8 ? 1 : mem <= 2 ? -2 : mem < 4 ? -1 : 0;
    if (w < 600) p -= 1;
    return p >= 3 ? 'alta' : p >= 1 ? 'media' : 'baixa';
  }
  function perfil(q) {
    var P = PERFIS[q] || PERFIS.media, o = {q: PERFIS[q] ? q : 'media'};
    for (var k in P) o[k] = P[k];
    return o;
  }

  /* ========== Renderizador ========== */

  /* opc: qualidade, exposicao, sombraManual (o mapa de sombras só se refaz com renderer.shadowMap.needsUpdate = true) */
  function configurar(ren, opc) {
    opc = opc || {};
    var T = TT(opc.T), P = perfil(opc.qualidade || ATUAL.q || qualidade());
    /* Sem WebGL 2, ou com texturas pequenas, desce um degrau */
    if (!ren.capabilities.isWebGL2 && P.q === 'alta') P = perfil('media');
    if (ren.capabilities.maxTextureSize < 4096) { P.sombra = Math.min(P.sombra, 1024); P.textura = Math.min(P.textura, 256); }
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
    ren.setPixelRatio(Math.min(P.teto, window.devicePixelRatio || 1));
    ATUAL.q = P.q; ATUAL.P = P; ATUAL.exposicao = ren.toneMappingExposure;
    return P;
  }
  function perfilAtual() { var o = {}, P = ATUAL.P || perfil(ATUAL.q || qualidade()); for (var k in P) o[k] = P[k]; return o; }

  /* ========== Luz: céu procedimental, sol e luz de céu ========== */

  /* Cores lineares do céu e do sol para a elevação do sol (graus) e o tema. De dia: céu azul pálido, sol branco quente;
     com o sol baixo a luz aquece pouco, para as paredes não ficarem castanhas; de noite não há sol e a exposição sobe,
     com um céu azulado, para o edifício continuar legível. */
  function luzDe(el, tema) {
    var dia = suave((el + 3) / 11), alto = suave((el - 2) / 28), esc = tema === 'escuro';
    var solCor = mixc([1.0, 0.86, 0.70], [1.0, 0.965, 0.92], alto);
    return {
      dia: dia,
      sol: solCor,
      solInt: 3.0 * dia,
      zen: mixc([0.05, 0.075, 0.14], [0.19, 0.255, 0.38], dia),
      hor: mixc([0.07, 0.085, 0.12], mixc([0.60, 0.56, 0.50], [0.54, 0.56, 0.59], alto), dia),
      chao: mixc([0.03, 0.032, 0.036], [0.19, 0.18, 0.165], dia),
      ceuInt: mix(0.55, 0.12, dia),
      exp: mix(2.4, 1, dia) * (esc ? 0.94 : 1)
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
    'varying vec3 vDir;',
    'void main() {',
    '  vec3 d = normalize( vDir );',
    '  float h = d.y;',
    '  vec3 c = mix( uHor, uZen, pow( clamp( h, 0.0, 1.0 ), 0.5 ) );',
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
      uSol: {value: new T.Vector3(0, 1, 0)}, uSolCor: {value: new T.Color()}, uDisco: {value: 0}};
    var ceuCena = new T.Scene(), ceuGeo = new T.SphereGeometry(40, 48, 24);
    var ceuMat = new T.ShaderMaterial({uniforms: U, vertexShader: CEU_V, fragmentShader: CEU_F, side: T.BackSide, depthWrite: false});
    ceuCena.add(new T.Mesh(ceuGeo, ceuMat));
    var pmrem = new T.PMREMGenerator(ren), alvo = null;
    /* Sol com sombra; luz de céu fraca para os materiais que não leem o ambiente */
    var sol = new T.DirectionalLight(0xffffff, 2.6);
    sol.castShadow = true;
    sol.shadow.mapSize.set(P.sombra, P.sombra);
    sol.shadow.bias = -0.0004;
    sol.shadow.normalBias = 0.025;
    var ceu = new T.HemisphereLight(0xdfe8f2, 0x5f5a52, 0.22);
    sol.name = 'poli-sol'; ceu.name = 'poli-ceu';
    cena.add(sol, sol.target, ceu);

    function gerarAmbiente(L, d) {
      U.uZen.value.setRGB(L.zen[0], L.zen[1], L.zen[2]);
      U.uHor.value.setRGB(L.hor[0], L.hor[1], L.hor[2]);
      U.uChao.value.setRGB(L.chao[0], L.chao[1], L.chao[2]);
      U.uSol.value.copy(d);
      U.uSolCor.value.setRGB(L.sol[0] * L.solInt, L.sol[1] * L.solInt, L.sol[2] * L.solInt);
      U.uDisco.value = 14 * L.dia;
      var novo = pmrem.fromScene(ceuCena, 0.0, 0.1, 100);
      if (alvo) alvo.dispose();
      alvo = novo;
      cena.environment = alvo.texture;
      est.envAz = est.az; est.envEl = est.el; est.envTema = est.tema;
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
    }
    function aplicar(forcarAmbiente) {
      var L = luzDe(est.el, est.tema), d = direcao(T, est.az, est.el, est.norte);
      sol.color.setRGB(L.sol[0], L.sol[1], L.sol[2]);
      sol.intensity = L.solInt;
      sol.visible = L.solInt > 0.001;
      ceu.intensity = (opc.ceu !== undefined ? opc.ceu : 1) * L.ceuInt;
      ren.toneMappingExposure = expBase * L.exp;
      ajustarSombra();
      /* O ambiente só se refaz quando o sol mexe o bastante ou o tema muda: custa uma passagem do PMREM */
      var dAng = est.envAz === null ? 999 : Math.max(Math.abs(est.az - est.envAz), Math.abs(est.el - est.envEl) * 1.5);
      if (forcarAmbiente || dAng > 7 || est.envTema !== est.tema || (est.envEl > 0) !== (est.el > 0)) gerarAmbiente(L, d);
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
  function tela(w, h) { var c = document.createElement('canvas'); c.width = w; c.height = h || w; return c; }
  function lerDados(c) { return c.getContext('2d').getImageData(0, 0, c.width, c.height).data; }
  /* Ruído de valor periódico: grelha sx por sy de valores ao acaso com interpolação suave (smoothstep), que repete sem costura.
     Calcula-se numa grelha pequena (seis píxeis por célula) e amplia-se no canvas, com margem do outro lado da textura. */
  function ruido(w, h, sx, sy, r) {
    var v = new Float32Array(sx * sy), i, x, y;
    for (i = 0; i < sx * sy; i++) v[i] = r();
    var fw = Math.min(w, Math.max(sx * 6, 16)), fh = Math.min(h, Math.max(sy * 6, 16)), f = new Float32Array(fw * fh);
    for (y = 0; y < fh; y++) {
      var gy = y / fh * sy, iy = Math.floor(gy), ty = gy - iy, y0 = (iy % sy) * sx, y1 = ((iy + 1) % sy) * sx;
      ty = ty * ty * (3 - 2 * ty);
      for (x = 0; x < fw; x++) {
        var gx = x / fw * sx, ix = Math.floor(gx), tx = gx - ix, x0 = ix % sx, x1 = (ix + 1) % sx;
        tx = tx * tx * (3 - 2 * tx);
        var a = v[y0 + x0] + (v[y0 + x1] - v[y0 + x0]) * tx, b = v[y1 + x0] + (v[y1 + x1] - v[y1 + x0]) * tx;
        f[y * fw + x] = a + (b - a) * ty;
      }
    }
    return fw === w && fh === h ? f : ampliar(f, fw, fh, w, h);
  }
  /* Amplia um campo periódico no canvas: a margem de duas células com os valores do outro lado fecha a costura */
  function ampliar(f, fw, fh, w, h) {
    var px = fw + 4, py = fh + 4, p = tela(px, py), g = p.getContext('2d'), im = g.createImageData(px, py), x, y;
    for (y = 0; y < py; y++) for (x = 0; x < px; x++) {
      var o = (y * px + x) * 4, val = f[((y - 2 + fh) % fh) * fw + (x - 2 + fw) % fw] * 255;
      im.data[o] = im.data[o + 1] = im.data[o + 2] = val; im.data[o + 3] = 255;
    }
    g.putImageData(im, 0, 0);
    var c = tela(w, h), gc = c.getContext('2d'), kx = w / fw, ky = h / fh;
    gc.imageSmoothingEnabled = true;
    gc.drawImage(p, -2.5 * kx, -2.5 * ky, px * kx, py * ky);
    var d = lerDados(c), out = new Float32Array(w * h);
    for (var i = 0; i < w * h; i++) out[i] = d[i * 4] / 255;
    return out;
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
  /* Grão fino de píxel a píxel, de 0 a 1 */
  function grao(n, r) { var f = new Float32Array(n), i; for (i = 0; i < n; i++) f[i] = r(); return f; }
  /* Poros: pequenas depressões redondas, com as coordenadas a dar a volta nas bordas */
  function poros(f, w, h, qtd, raio, r) {
    var m = new Float32Array(w * h);
    for (var k = 0; k < qtd; k++) {
      var cx = r() * w, cy = r() * h, rr = raio * (0.4 + r() * 0.9), R = Math.ceil(rr);
      for (var dy = -R; dy <= R; dy++) for (var dx = -R; dx <= R; dx++) {
        var d = Math.sqrt(dx * dx + dy * dy) / rr;
        if (d >= 1) continue;
        var x = ((Math.floor(cx) + dx) % w + w) % w, y = ((Math.floor(cy) + dy) % h + h) % h, i = y * w + x;
        m[i] = Math.max(m[i], 1 - d * d);
      }
    }
    return m;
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

  /* Geradores: cada um devolve {cor, dados, metros}. dados leva relevo no vermelho, rugosidade no verde e metal no azul
     (como o three lê bumpMap.r, roughnessMap.g e metalnessMap.b). metros: o tamanho real que a textura cobre;
     null quando as UV vêm de 0 a 1 por caixa (vidro, fotovoltaico). */
  var GERA = {
    /* Reboco branco mate: grão fino, quase sem manchas */
    reboco: function (n, r, o) {
      var base = o.base || [236, 234, 229], lo = campo(n, n, [[3, 3, 0.6], [9, 9, 0.4]], r), md = campo(n, n, [[48, 48, 1]], r), gr = grao(n * n, r);
      var h = new Float32Array(n * n), i;
      for (i = 0; i < n * n; i++) h[i] = 0.45 * gr[i] + 0.35 * md[i] + 0.2 * lo[i];
      return {
        metros: [1, 1],
        cor: pintar(n, n, function (i, x, y, px) {
          var k = 1 + 0.022 * (lo[i] - 0.5) + 0.03 * (h[i] - 0.5);
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k);
        }),
        dados: pintar(n, n, function (i, x, y, px) { px[0] = h[i] * 255; px[1] = b8((0.9 + 0.08 * (lo[i] - 0.5)) * 255); px[2] = 0; })
      };
    },
    /* Betão pré-fabricado: manchas suaves, poros, grão. o.metros: tamanho coberto; o.base: cor sRGB */
    betao: function (n, r, o) {
      var base = o.base || [182, 180, 175], lo = campo(n, n, [[2, 2, 0.5], [4, 4, 0.3], [9, 9, 0.2]], r), md = campo(n, n, [[22, 22, 0.6], [60, 60, 0.4]], r);
      var gr = grao(n * n, r), po = poros(null, n, n, Math.round(n * n / 520 * (o.poros || 1)), Math.max(0.8, n / 420), r), i, h = new Float32Array(n * n);
      for (i = 0; i < n * n; i++) h[i] = 0.55 + 0.25 * (gr[i] - 0.5) + 0.2 * (md[i] - 0.5) - 0.45 * po[i];
      var cm = o.manchas || 0.12;
      return {
        metros: o.metros || [2.4, 2.4],
        cor: pintar(n, n, function (i, x, y, px) {
          var k = 1 + cm * (lo[i] - 0.5) + 0.05 * (md[i] - 0.5) + 0.035 * (gr[i] - 0.5) - 0.18 * po[i];
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k * 0.998); px[2] = b8(base[2] * k * 0.995);
        }),
        dados: pintar(n, n, function (i, x, y, px) { px[0] = b8(h[i] * 255); px[1] = b8((0.82 + 0.1 * (lo[i] - 0.5) + 0.08 * po[i]) * 255); px[2] = 0; })
      };
    },
    /* Cobertura: acabamento cinzento claro, gravilha fina */
    cobertura: function (n, r) {
      var base = [192, 191, 187], lo = campo(n, n, [[3, 3, 0.6], [8, 8, 0.4]], r), gr = grao(n * n, r), md = campo(n, n, [[n / 6, n / 6, 1]], r), i, h = new Float32Array(n * n);
      for (i = 0; i < n * n; i++) h[i] = 0.6 * md[i] + 0.4 * gr[i];
      return {
        metros: [1.2, 1.2],
        cor: pintar(n, n, function (i, x, y, px) {
          var k = 1 + 0.06 * (lo[i] - 0.5) + 0.12 * (h[i] - 0.5);
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k * 0.995);
        }),
        dados: pintar(n, n, function (i, x, y, px) { px[0] = h[i] * 255; px[1] = b8(0.93 * 255); px[2] = 0; })
      };
    },
    /* Alumínio natural escovado: riscos ao comprido (v), cor quase neutra */
    alu: function (n, r) {
      var base = [206, 209, 212], ri = campo(n, n, [[n / 2, 3, 0.6], [n / 8, 2, 0.4]], r), lo = campo(n, n, [[3, 3, 1]], r);
      return {
        metros: [0.5, 0.5],
        cor: pintar(n, n, function (i, x, y, px) {
          var k = 1 + 0.05 * (ri[i] - 0.5) + 0.03 * (lo[i] - 0.5);
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k);
        }),
        dados: pintar(n, n, function (i, x, y, px) { px[0] = ri[i] * 255; px[1] = b8((0.34 + 0.12 * ri[i]) * 255); px[2] = b8(0.88 * 255); })
      };
    },
    /* Metal distendido: losangos abertos de 62 por 25 mm, fio de cerca de 7 mm. Branco é metal, preto é vazio (alphaMap).
       A textura cobre dois losangos em largura e dois em altura (com os do meio), 0,124 por 0,05 m */
    rede: function (n, r) {
      var c = tela(n), g = c.getContext('2d');
      g.fillStyle = '#ffffff'; g.fillRect(0, 0, n, n);
      g.fillStyle = '#000000';
      var a = 0.5 * (1 - 0.3), b = 0.5 * (1 - 0.4);
      for (var j = -1; j <= 2; j++) for (var i = -1; i <= 2; i++) {
        [[0, 0], [0.5, 0.5]].forEach(function (s) {
          var cx = (i + s[0]) * n / 2, cy = (j + s[1]) * n / 2, hx = a * n / 2, hy = b * n / 2;
          g.beginPath(); g.moveTo(cx - hx, cy); g.lineTo(cx, cy - hy); g.lineTo(cx + hx, cy); g.lineTo(cx, cy + hy); g.closePath(); g.fill();
        });
      }
      return {metros: [0.124, 0.05], alfa: c};
    },
    /* Vão: caixilho de alumínio natural à volta e vidro escuro. UV de 0 a 1 por caixa, para 0,9 por 2,6 m */
    janela: function (n, r) {
      var w = Math.max(64, n / 4), h = Math.round(w * 2.6 / 0.9), fx = 0.06 / 0.9 * w, fy = 0.06 / 2.6 * h, gx = 0.022 / 0.9 * w, gy = 0.022 / 2.6 * h;
      var lo = campo(w, h, [[2, 5, 0.6], [4, 10, 0.4]], r);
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
      return {
        metros: null,
        cor: pintar(w, h, function (i, x, y, px) {
          var z = Z[i];
          if (z === 1) { var k = (1 + 0.08 * (lo[i] - 0.5)) * (1.1 - 0.2 * y / h); px[0] = 56 * k; px[1] = 62 * k; px[2] = 68 * k; return; }
          var c = z === 2 ? 168 : z === 3 ? 178 : z === 4 ? 200 : 198;
          px[0] = c; px[1] = c + 2; px[2] = c + 5;
        }),
        dados: pintar(w, h, function (i, x, y, px) {
          var z = Z[i];
          px[0] = z === 1 ? 128 : z === 3 ? 90 : 160;
          px[1] = z === 1 ? 16 : 95;
          px[2] = z === 1 ? 0 : 225;
        })
      };
    },
    /* Módulo fotovoltaico indicativo de 1 por 2 m: moldura de alumínio, células azul-escuro quase pretas (6 por 12) */
    pv: function (n, r) {
      var w = Math.max(64, n / 2), h = w * 2, f = 0.035 * w, nc = 6, nl = 12, cw = (w - 2 * f) / nc, ch = (h - 2 * f) / nl;
      var lo = campo(w, h, [[3, 6, 1]], r), var_ = [];
      for (var k = 0; k < nc * nl; k++) var_.push(1 + 0.06 * (r() - 0.5));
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
          var c = Math.floor((x - f) / cw) + Math.floor((y - f) / ch) * nc, k = (var_[c] || 1) * (1 + 0.05 * (lo[i] - 0.5));
          if (z === 4) { px[0] = 40 * k; px[1] = 45 * k; px[2] = 56 * k; return; }
          px[0] = 13 * k; px[1] = 17 * k; px[2] = 27 * k;
        }),
        dados: pintar(w, h, function (i, x, y, px) {
          var z = zona(x, y);
          px[0] = z === 2 ? 200 : z === 3 ? 90 : 128; px[1] = z === 2 ? 90 : 64; px[2] = z === 2 ? 230 : 0;
        })
      };
    },
    /* Madeira de carvalho claro. o.tabuas: soalho de tábuas de 0,18 por 1,2 m com juntas; sem elas, folha de mobiliário */
    madeira: function (n, r, o) {
      var base = o.base || [204, 176, 136], vei = campo(n, n, [[n / 3, 2, 0.5], [n / 10, 1, 0.3], [n / 2, 6, 0.2]], r), lo = campo(n, n, [[4, 4, 1]], r);
      var tab = o.tabuas, M = tab ? 1.2 : 1, nt = tab ? Math.round(M / 0.18) : 0, tonsT = [];
      for (var k = 0; k < 64; k++) tonsT.push(1 + 0.1 * (r() - 0.5));
      function info(x, y) {
        if (!tab) return {t: 0, j: 0};
        var fy = y / n * nt, t = Math.floor(fy), off = (t % 2) * 0.5 + (t % 3) * 0.17, fx = (x / n + off) % 1;
        var j = (fy - t) * n / nt < 1 || fx * n < 1 ? 1 : 0;
        return {t: t * 3 + Math.floor(x / n + off), j: j};
      }
      return {
        metros: [M, M],
        cor: pintar(n, n, function (i, x, y, px) {
          var q = info(x, y), k = (tab ? tonsT[q.t % 64] : 1) * (1 + 0.14 * (vei[i] - 0.5) + 0.05 * (lo[i] - 0.5)) * (q.j ? 0.72 : 1);
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k);
        }),
        dados: pintar(n, n, function (i, x, y, px) { var q = info(x, y); px[0] = q.j ? 40 : 128 + 40 * (vei[i] - 0.5); px[1] = b8((0.5 + 0.1 * vei[i]) * 255); px[2] = 0; })
      };
    },
    /* Tecido: trama fina e quase sem brilho */
    tecido: function (n, r, o) {
      var base = o.base || [150, 146, 138], gr = grao(n * n, r), lo = campo(n, n, [[5, 5, 1]], r);
      return {
        metros: [0.25, 0.25],
        cor: pintar(n, n, function (i, x, y, px) {
          var t = ((x >> 1) + (y >> 1)) % 2 ? 1.03 : 0.97, k = t * (1 + 0.06 * (gr[i] - 0.5) + 0.05 * (lo[i] - 0.5));
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k);
        }),
        dados: pintar(n, n, function (i, x, y, px) { px[0] = ((x >> 1) + (y >> 1)) % 2 ? 160 : 96; px[1] = 245; px[2] = 0; })
      };
    },
    /* Folhagem para plantas: verde natural com manchas de luz */
    vegetal: function (n, r) {
      var lo = campo(n, n, [[8, 8, 0.5], [24, 24, 0.5]], r);
      return {
        metros: [0.6, 0.6],
        cor: pintar(n, n, function (i, x, y, px) { var k = 0.75 + 0.5 * lo[i]; px[0] = b8(70 * k); px[1] = b8(98 * k); px[2] = b8(54 * k); }),
        dados: pintar(n, n, function (i, x, y, px) { px[0] = lo[i] * 255; px[1] = 190; px[2] = 0; })
      };
    },
    /* Pavimento exterior: lajetas de betão claro de 0,4 m com juntas */
    pavExt: function (n, r) {
      var base = [206, 202, 194], lo = campo(n, n, [[3, 3, 0.6], [12, 12, 0.4]], r), gr = grao(n * n, r), tons = [];
      for (var k = 0; k < 9; k++) tons.push(1 + 0.05 * (r() - 0.5));
      var p = n / 3;
      return {
        metros: [1.2, 1.2],
        cor: pintar(n, n, function (i, x, y, px) {
          var jx = x % p, jy = y % p, j = Math.min(jx, p - 1 - jx, jy, p - 1 - jy) < Math.max(1, n / 300) ? 0.78 : 1;
          var k = tons[Math.floor(x / p) + 3 * Math.floor(y / p)] * j * (1 + 0.06 * (lo[i] - 0.5) + 0.05 * (gr[i] - 0.5));
          px[0] = b8(base[0] * k); px[1] = b8(base[1] * k); px[2] = b8(base[2] * k);
        })
      };
    },
    /* Relva: verde natural, pouco saturado, com tufos e manchas secas */
    relva: function (n, r) {
      var md = campo(n, n, [[n / 16, n / 16, 0.5], [n / 6, n / 6, 0.5]], r), gr = grao(n * n, r), lo = campo(n, n, [[6, 6, 1]], r);
      return {
        metros: [2, 2],
        cor: pintar(n, n, function (i, x, y, px) {
          var s = 0.25 * lo[i] + 0.35 * md[i] + 0.4 * gr[i], c = mixc([66, 86, 46], [92, 102, 60], gr[i] * gr[i]);
          var k = 0.8 + 0.4 * s;
          px[0] = b8(c[0] * k); px[1] = b8(c[1] * k); px[2] = b8(c[2] * k);
        })
      };
    }
  };

  /* Textura three a partir de um canvas: repetição, mipmaps e anisotropia; a cor em sRGB, os dados lineares */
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
  var INTERIOR = ['parInt', 'pavInt', 'tecido', 'madeira', 'lacado', 'louca', 'colchao', 'vegetal'];

  function lin(T, c) { return new T.Color(c[0] / 255, c[1] / 255, c[2] / 255).convertSRGBToLinear(); }
  /* Material base com cor e dados; na qualidade baixa sem relevo (poupa derivadas e uma leitura de textura por píxel) */
  function padrao(T, s, o, P) {
    var m = new T.MeshStandardMaterial({color: 0xffffff, roughness: 1, metalness: 0});
    if (s.cor) m.map = s.cor;
    if (s.dados) m.roughnessMap = s.dados;
    if (s.dados && !(P && P.q === 'baixa')) { m.bumpMap = s.dados; m.bumpScale = o.relevo !== undefined ? o.relevo : 0.02; }
    m.envMapIntensity = o.env !== undefined ? o.env : 1;
    return m;
  }
  /* Fábrica de cada material: f(T, P, opc) */
  var FAB = {
    parede: function (T, P) { return padrao(T, texturas(T, 'reboco', P), {relevo: 0.012, env: 0.95}, P); },
    parInt: function (T, P) { var m = padrao(T, texturas(T, 'reboco', P), {relevo: 0.006, env: 0.9}, P); m.color.setRGB(1.01, 1.01, 1.01); return m; },
    painel: function (T, P, opc) {
      var m = padrao(T, texturas(T, 'painel', P, {gerador: 'betao', base: [180, 178, 173], metros: [3.2, 3.2], manchas: 0.08}), {relevo: 0.02, env: 0.95}, P);
      var G = geo();
      /* Juntas verticais das empenas, só na face exterior (|x| acima da face interior das empenas) */
      if (G && opc.juntas !== false) juntas(T, m, {eixoN: 'x', eixoL: 'z', valores: G.dados.empenas.juntas, largura: 0.02, forca: 0.5, tom: 0.07, faixa: [G.dados.empenas.x[0] + 0.1, 99]});
      return m;
    },
    laje: function (T, P, opc) {
      var m = padrao(T, texturas(T, 'laje', P, {gerador: 'betao', base: [196, 194, 189], metros: [2.4, 2.4], manchas: 0.08, poros: 0.7}), {relevo: 0.015, env: 0.95}, P);
      var G = geo();
      /* Juntas entre as pranchas pré-fabricadas, no topo das lajes à vista nas varandas */
      if (G && opc.juntas !== false) juntas(T, m, {eixoN: 'z', eixoL: 'x', valores: G.dados.juntasLaje, largura: 0.012, forca: 0.35, faixa: [G.dados.pegada.z - 0.05, G.dados.pegada.z + 0.05]});
      return m;
    },
    cobertura: function (T, P) { return padrao(T, texturas(T, 'cobertura', P), {relevo: 0.02, env: 0.9}, P); },
    alu: function (T, P) { var s = texturas(T, 'alu', P), m = padrao(T, s, {relevo: 0.002, env: 1}, P); m.metalnessMap = s.dados; m.metalness = 1; return m; },
    rede: function (T, P) {
      var m = new T.MeshStandardMaterial({color: lin(T, [156, 159, 163]), roughness: 0.5, metalness: 0.5, side: T.DoubleSide, transparent: true, depthWrite: false});
      m.envMapIntensity = 1;
      m.userData.semTampa = true;
      if (P.rede === 'alpha') {
        var s = texturas(T, 'rede', P);
        m.alphaMap = s.alfa;
        /* A sombra da malha: o mesmo desenho com losangos ao dobro do tamanho, recortado a meio. Com o filtro das sombras
           dá meia sombra com o desenho da malha, sem o serrilhado que os losangos verdadeiros dariam no mapa de sombras */
        var sa = s.alfa.clone();
        sa.repeat.set(0.5 / s.metros[0], 0.5 / s.metros[1]);
        sa.needsUpdate = true;
        REG.tex.push(sa);
        var d = new T.MeshDepthMaterial({depthPacking: T.RGBADepthPacking, alphaMap: sa, alphaTest: 0.5, side: T.DoubleSide});
        m.userData.profundidade = d;
        REG.mat.push(d);
      } else {
        m.opacity = 0.6;
      }
      return m;
    },
    janela: function (T, P) {
      /* Vidro com reflexo um pouco acima do dielétrico simples (vidro duplo); na qualidade baixa, material padrão */
      var s = texturas(T, 'janela', P), m = P.q === 'baixa' ? new T.MeshStandardMaterial({color: 0xffffff, roughness: 1, metalness: 1})
        : new T.MeshPhysicalMaterial({color: 0xffffff, roughness: 1, metalness: 1, reflectivity: 0.9});
      m.map = s.cor; m.roughnessMap = s.dados; m.metalnessMap = s.dados;
      m.envMapIntensity = 1.15;
      return m;
    },
    pv: function (T, P) {
      var s = texturas(T, 'pv', P), m = P.q === 'baixa' ? new T.MeshStandardMaterial({color: 0xffffff, roughness: 1, metalness: 1})
        : new T.MeshPhysicalMaterial({color: 0xffffff, roughness: 1, metalness: 1, clearcoat: 0.5, clearcoatRoughness: 0.12});
      m.map = s.cor; m.roughnessMap = s.dados; m.metalnessMap = s.dados;
      m.envMapIntensity = 0.75;
      m.userData.indicativo = true;
      return m;
    },
    pavInt: function (T, P) { return padrao(T, texturas(T, 'soalho', P, {gerador: 'madeira', tabuas: true}), {relevo: 0.004, env: 0.8}, P); },
    madeira: function (T, P) { return padrao(T, texturas(T, 'madeira', P, {base: [196, 166, 124]}), {relevo: 0.003, env: 0.8}, P); },
    tecido: function (T, P, opc) { var m = padrao(T, texturas(T, 'tecido', P, {n: Math.min(256, P.textura)}), {relevo: 0.004, env: 0.7}, P); if (opc.corTecido) m.color.copy(lin(T, opc.corTecido)).multiplyScalar(255 / 150); return m; },
    colchao: function (T, P) { return padrao(T, texturas(T, 'colchao', P, {gerador: 'tecido', base: [232, 230, 224], n: Math.min(256, P.textura)}), {relevo: 0.003, env: 0.7}, P); },
    lacado: function (T) { var m = new T.MeshStandardMaterial({color: lin(T, [236, 235, 231]), roughness: 0.32, metalness: 0}); return m; },
    louca: function (T) { return new T.MeshStandardMaterial({color: lin(T, [246, 246, 243]), roughness: 0.14, metalness: 0}); },
    vegetal: function (T, P) { var m = padrao(T, texturas(T, 'vegetal', P, {n: Math.min(256, P.textura)}), {relevo: 0.01, env: 0.6}, P); m.side = T.DoubleSide; m.userData.semTampa = true; return m; }
  };

  /* opc: qualidade, papeis (lista a criar já; por omissão o exterior), juntas (false tira as juntas desenhadas), corTecido [r, g, b] */
  function materiais(T, opc) {
    T = TT(T); opc = opc || {};
    var P = opc.qualidade ? perfil(opc.qualidade) : perfilAtual(), M = {};
    if (opc.aniso) P.aniso = opc.aniso;
    function obter(k) {
      if (M[k]) return M[k];
      if (!FAB[k]) return null;
      var m = FAB[k](T, P, opc);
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

  /* Plano de chão: pavimento claro em volta do edifício (margem), lancil, relva à volta, e a relva desvanece até ao
     fundo da página (o canvas é transparente: o fundo continua a ser o da página). Recebe sombra.
     opc: limites ({x, z} da planta, um ou vários blocos), y (cota; por omissão o terreno), margem (pavimento, m),
     desvanecer [início, fim] em metros a partir do pavimento, qualidade. */
  function chao(T, opc) {
    T = TT(T); opc = opc || {};
    var P = opc.qualidade ? perfil(opc.qualidade) : perfilAtual(), G = geo();
    var L = opc.limites || (G && G.limites) || {x: [-10, 10], z: [-10, 10]};
    var y = opc.y !== undefined ? opc.y : (G ? G.limites.terreno : 0), margem = opc.margem !== undefined ? opc.margem : 2.2;
    /* No tema escuro o chão acaba mais perto, para não parecer um foco de luz sobre o fundo escuro */
    var fade = opc.desvanecer || (opc.tema === 'escuro' ? [1.5, 8] : [2.5, 12]);
    var sp = texturas(T, 'pavExt', P), sr = texturas(T, 'relva', P);
    var U = {uPav: {value: sp.cor}, uRelva: {value: sr.cor}, uPavM: {value: new T.Vector2(sp.metros[0], sp.metros[1])}, uRelvaM: {value: new T.Vector2(sr.metros[0], sr.metros[1])},
      uRet: {value: new T.Vector4()}, uFade: {value: new T.Vector2(fade[0], fade[1])}, uRaio: {value: 1.2}, uTom: {value: 1}};
    var m = new T.MeshStandardMaterial({color: 0xffffff, roughness: 0.9, metalness: 0, transparent: true});
    m.envMapIntensity = 0.85;
    m.userData.semTampa = true;
    m.onBeforeCompile = function (sh) {
      Object.keys(U).forEach(function (k) { sh.uniforms[k] = U[k]; });
      sh.vertexShader = 'varying vec3 vPoliMundo;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPoliMundo = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
      sh.fragmentShader = [
        'varying vec3 vPoliMundo;',
        'uniform sampler2D uPav; uniform sampler2D uRelva; uniform vec2 uPavM; uniform vec2 uRelvaM; uniform vec4 uRet; uniform vec2 uFade; uniform float uRaio; uniform float uTom;',
        'float poliRet( vec2 p ) { vec2 c = ( uRet.xy + uRet.zw ) * 0.5; vec2 h = ( uRet.zw - uRet.xy ) * 0.5 - uRaio; vec2 q = abs( p - c ) - h;',
        '  return length( max( q, 0.0 ) ) + min( max( q.x, q.y ), 0.0 ) - uRaio; }',
        sh.fragmentShader].join('\n')
        .replace('#include <map_fragment>', [
          'vec2 pw = vPoliMundo.xz;',
          'float dR = poliRet( pw );',
          'vec3 cPav = sRGBToLinear( texture2D( uPav, pw / uPavM ) ).rgb;',
          'vec3 cRel = sRGBToLinear( texture2D( uRelva, pw / uRelvaM ) ).rgb;',
          'float macro = sRGBToLinear( texture2D( uRelva, pw / ( uRelvaM * 7.3 ) + 0.37 ) ).g / 0.1;',
          'cRel *= mix( 0.82, 1.12, clamp( macro - 0.6, 0.0, 1.0 ) );',
          'float fw = max( fwidth( dR ), 1e-4 );',
          'float mRel = smoothstep( 0.12 - fw, 0.12 + fw, dR );',
          'float lancil = smoothstep( -fw, fw, dR ) * ( 1.0 - mRel );',
          'vec3 cor = mix( cPav, cRel, mRel );',
          'cor = mix( cor, cPav * 1.08, lancil );',
          'diffuseColor.rgb *= cor * mix( 1.0, uTom, mRel );',
          'diffuseColor.a *= 1.0 - smoothstep( uFade.x, uFade.y, dR );'].join('\n'))
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix( 0.86, 0.98, mRel );');
    };
    m.customProgramCacheKey = function () { return 'poli:chao'; };
    m.extensions = {derivatives: true};
    var g = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), mesh = new T.Mesh(g, m);
    mesh.receiveShadow = true;
    mesh.castShadow = false;
    mesh.renderOrder = -1;
    mesh.name = 'poli-chao';
    function definirLimites(lim) {
      L = lim || L;
      var x0 = L.x[0] - margem, x1 = L.x[1] + margem, z0 = L.z[0] - margem, z1 = L.z[1] + margem, f = U.uFade.value.y + 1;
      U.uRet.value.set(x0, z0, x1, z1);
      mesh.scale.set(x1 - x0 + 2 * f, 1, z1 - z0 + 2 * f);
      mesh.position.set((x0 + x1) / 2, y, (z0 + z1) / 2);
      mesh.updateMatrixWorld();
    }
    definirLimites(L);
    if (opc.tema === 'escuro') U.uTom.value = 0.7;
    function libertarChao() {
      if (mesh.parent) mesh.parent.remove(mesh);
      g.dispose(); m.dispose();
      var i = REG.chao.indexOf(libertarChao); if (i >= 0) REG.chao.splice(i, 1);
    }
    REG.chao.push(libertarChao);
    return {
      malha: mesh, material: m,
      definirLimites: definirLimites,
      definirAltura: function (v) { y = v; definirLimites(L); },
      definirDesvanecer: function (a, b) { U.uFade.value.set(a, b); definirLimites(L); },
      /* No tema escuro a relva escurece um pouco, para se fundir com o fundo escuro sem parecer um foco de luz */
      definirTema: function (t) { U.uTom.value = t === 'escuro' ? 0.7 : 1; },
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
  /* Sombras e ordem de desenho segundo o papel: a malha desenha-se depois do resto e faz meia sombra (com alphaMap) */
  function preparar(mesh, chave) {
    var m = mesh.material || {}, ud = m.userData || {};
    chave = chave || ud.papel;
    mesh.receiveShadow = true;
    mesh.castShadow = chave !== 'janela' && chave !== 'rede';
    if (chave === 'rede') {
      mesh.renderOrder = 2;
      if (ud.profundidade) { mesh.customDepthMaterial = ud.profundidade; mesh.castShadow = true; }
    }
    return mesh;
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
    versao: '1.0',
    qualidade: qualidade,
    perfil: perfil,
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
    /* Tempos de geração das texturas (ms), para medir */
    tempos: function () { var o = {}; Object.keys(CACHE).forEach(function (k) { o[k] = Math.round(CACHE[k].ms); }); return o; },
    libertar: libertar
  };
  return api;
})();
