/* Visor das plantas: desenha as folhas de plantas-dados.js, aproxima-se de cada casa e deixa ampliar com os dedos, o rato ou as teclas.
   Só trata do desenho. O título, a frase e as pílulas das folhas são da página, como nos outros capítulos.

     var v = visorPlantas(elemento, {inicio: 'pisos-1-a-3', sair: function (sentido) {}});
     v.ir('t1')        muda de folha: 'piso-0', 'pisos-1-a-3', 't1' ou 't2'
     v.ir('piso-0', 'T2-tras')  muda de folha e aproxima-se de uma casa
     v.voltar()        desfaz a ampliação; devolve true se havia alguma coisa para desfazer
     v.tecla(evento)   trata uma tecla (+, -, 0, Esc e Maiúsculas com setas) e devolve true se a usou, para a página não a usar também
     v.destruir()

   Preenche o elemento todo e adapta-se à medida dele. Avisa cada mudança com o evento 'visorplantas' no elemento (detail: {folha, casa,
   ampliado}). A roda é sempre da página. O arrasto vertical também, menos com o desenho ampliado à mão: aí o dedo move o desenho e, quando
   já não há mais desenho para esse lado, chama-se sair(1) ou sair(-1). */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg', NOTA_MOB = 'Mobiliário indicativo.';

  function criar(nome, classe, pai, html) { var e = document.createElement(nome); if (classe) e.className = classe; if (html != null) e.innerHTML = html; if (pai) pai.appendChild(e); return e; }
  function criarSvg(nome, atrib, pai) { var e = document.createElementNS(NS, nome); for (var k in atrib) e.setAttribute(k, atrib[k]); if (pai) pai.appendChild(e); return e; }
  function limitar(v, a, b) { return Math.max(a, Math.min(b, v)); }
  /* A letra da marca não tem o expoente: levanta-se o 2 */
  var M2 = 'm<sup>2</sup>';
  /* O mesmo traço dos sinais das pílulas da página */
  function sinal(d) { return '<svg viewBox="0 0 20 20" aria-hidden="true" focusable="false"><path d="' + d + '" fill="none" stroke="currentColor" stroke-width="2"/></svg>'; }
  /* A câmara anda com a curva e os tempos da página: cubic-bezier(.4,0,.1,1), 950 ms a aproximar e 800 a afastar */
  var CHEGA = 950, AFASTA = 800;
  function curva(p) {
    for (var t = p, i = 0; i < 8; i++) { var u = 1 - t; t = limitar(t - (1.2 * u * u * t + .3 * u * t * t + t * t * t - p) / Math.max(1.2 * u * u - 1.8 * u * t + 2.7 * t * t, .05), 0, 1); }
    return t * t * (3 - 2 * t);
  }

  window.visorPlantas = function (elemento, opcoes) {
    opcoes = opcoes || {};
    var DADOS = window.POLI_PLANTAS;
    if (!elemento || !DADOS) throw new Error('visorPlantas: falta o elemento ou plantas-dados.js');
    var folhas = DADOS.folhas, por = {}; folhas.forEach(function (f) { por[f.id] = f; });
    var suave = window.matchMedia('(prefers-reduced-motion:reduce)'), rato = window.matchMedia('(hover:hover)');

    /* ---------- Estrutura ---------- */
    var raiz = criar('div', 'vp-visor'), palco = criar('div', 'vp-palco', raiz);
    if (!elemento.hasAttribute('aria-label')) { raiz.setAttribute('role', 'region'); raiz.setAttribute('aria-label', 'Plantas do edifício'); }
    var svg = criarSvg('svg', {'class': 'vp-svg', 'aria-hidden': 'true', focusable: 'false'}, palco);
    var mundo = criarSvg('g', {}, svg), desenho = criarSvg('g', {}, mundo), veu = criarSvg('path', {'class': 'vp-veu', 'fill-rule': 'evenodd'}, mundo), realce = criarSvg('path', {'class': 'vp-realce'}, mundo);
    var letras = criarSvg('g', {'class': 'vp-letras'}, svg), alvos = criar('div', 'vp-alvos', palco);
    var pe = criar('div', 'vp-pe', palco), mob = criar('span', '', pe, NOTA_MOB), regua = criar('div', 'vp-regua', pe, '<span></span><i></i>');
    regua.setAttribute('aria-hidden', 'true');
    var zoom = criar('div', 'vp-zoom', palco); zoom.setAttribute('role', 'group'); zoom.setAttribute('aria-label', 'Ampliação');
    var tudo = botao(sinal('M4.5 4.5l11 11M15.5 4.5l-11 11') + '<span>Ver tudo</span>', '', function (ev) { voltar(!ev.detail); });
    tudo.classList.add('vp-tudo');
    var passos = criar('div', 'vp-passos', zoom), menos = botao(sinal('M3.5 10h13'), 'Afastar', function () { passo(1 / 1.6); }, passos), mais = botao(sinal('M10 3.5v13M3.5 10h13'), 'Aproximar', function () { passo(1.6); }, passos);
    /* O cartucho da folha, à direita, quando há largura para ele. A marca, a nota e o PDF estão no texto da página */
    var cart = criar('aside', 'vp-cart', raiz), numero = criar('p', 'vp-numero', cart), quadro = criar('table', 'vp-quadro', cart), campos;
    cart.setAttribute('aria-label', 'Folha de desenho');
    criar('div', 'vp-legenda', cart, '<i style="background:var(--ink)"></i><span>Betão pré-fabricado</span><i style="background:var(--vp-leve)"></i><span>Fachada e paredes interiores</span>');
    campos = criar('dl', 'vp-campos', cart);

    function botao(html, nome, acao, pai) {
      var e = criar('button', 'pilula vp-bot', pai || zoom, html); e.type = 'button'; if (nome) e.setAttribute('aria-label', nome);
      /* Com o rato, o foco sai do botão: o espaço volta a ser da página */
      e.addEventListener('click', function (ev) { if (e.getAttribute('aria-disabled') !== 'true') acao(ev); if (ev.detail) e.blur(); });
      return e;
    }

    /* ---------- Estado ---------- */
    var W = 0, H = 0, b = 16, M = [16, 16], bot = 44, canto = 0, pilha = false, cotado = false, amplo = false, folha = null, casa = null, cam = null, meta = null, inteira = null, kMax = 400, passoAnim = 0, rotulos = [], cotas = [], listaAlvos = [], medidor = document.createElement('canvas').getContext('2d'), vivo = true, larguras = {};
    function ampliado() { return !!(inteira && meta && meta.k > inteira.k * 1.02); }

    /* ---------- Câmara: k em píxeis por metro, x e z o ponto do edifício no centro do palco ---------- */
    function enquadrar(cx, ex) {
      /* ex: folga em píxeis [cima, direita, baixo, esquerda] */
      var esq = ex.length > 3 ? ex[3] : ex[1], w = W - ex[1] - esq, h = H - ex[0] - ex[2], k = Math.min(w / (cx[2] - cx[0]), h / (cx[3] - cx[1]));
      return {k: k, x: (cx[0] + cx[2]) / 2 + (ex[1] - esq) / 2 / k, z: (cx[1] + cx[3]) / 2 + (ex[2] - ex[0]) / 2 / k};
    }
    /* O piso inteiro fica por cima dos botões ou, num palco largo e baixo, ao lado deles: o que o deixar maior. Nunca por baixo */
    function acima(c) { return enquadrar(c, [cotado ? .5 * b : 1.7 * b, Math.max(10, .8 * b), Math.max(M[1] + bot + .5 * b, 1.7 * b)]); }
    function aoLado(c) { return enquadrar(c, [cotado ? .5 * b : 1.7 * b, M[0] + bot + .6 * b, Math.max(M[1], 1.7 * b)]); }
    function comMedidas(f) {
      var c = f.caixa.slice();
      if (cotado) f.cotas.forEach(function (q) { [q.a, q.b].forEach(function (p) { c[0] = Math.min(c[0], p[0] - .35); c[1] = Math.min(c[1], p[1] - .5); c[2] = Math.max(c[2], p[0] + .35); c[3] = Math.max(c[3], p[1] + .2); }); });
      return c;
    }
    function verTudo() { return (pilha ? aoLado : acima)(comMedidas(folha)); }
    function verCaixa(q, folga) { var e = Math.max(8, b * .7), v = enquadrar([q[0] - folga, q[1] - folga, q[2] + folga, q[3] + folga], [e, pilha ? M[0] + bot + .5 * b : e, M[1] + bot + .5 * b, e]); v.k = limitar(v.k, inteira.k, kMax); return conter(v); }
    /* O desenho não foge do palco: em cada eixo, ou cabe e fica ao centro, ou tapa o palco de ponta a ponta */
    function conter(v) {
      var c = folha.caixa, m = [W / 2 / v.k, H / 2 / v.k], f = Math.min(W, H) * .18 / v.k, r = {k: v.k, x: v.x, z: v.z}, t = inteira;
      [['x', 0, 2, 0], ['z', 1, 3, 1]].forEach(function (q) {
        var a = c[q[1]] - f + m[q[3]], z = c[q[2]] + f - m[q[3]];
        r[q[0]] = a > z ? (t && v.k <= t.k * 1.001 ? t[q[0]] : (a + z) / 2) : limitar(v[q[0]], a, z);
      });
      return r;
    }
    function mover(v, ms, fim) {
      cancelAnimationFrame(passoAnim);
      meta = v; estado();
      if (!cam || !ms || suave.matches) { cam = v; pintar(); if (fim) fim(); return; }
      var a = cam, t0 = 0, lk = Math.log(v.k / a.k), perto = Math.abs(lk) < .02;
      /* A aproximação faz-se à volta de um ponto fixo no ecrã, para o olhar não perder o sítio */
      var fx = perto ? 0 : (v.x * v.k - a.x * a.k) / (v.k - a.k), fz = perto ? 0 : (v.z * v.k - a.z * a.k) / (v.k - a.k);
      passoAnim = requestAnimationFrame(function quadro(t) {
        t0 = t0 || t; var p = Math.min(1, (t - t0) / ms), e = curva(p);
        if (p >= 1) cam = v;
        else if (perto) cam = {k: a.k * Math.exp(lk * e), x: a.x + (v.x - a.x) * e, z: a.z + (v.z - a.z) * e};
        else { var k = a.k * Math.exp(lk * e); cam = {k: k, x: fx - (fx - a.x) * a.k / k, z: fz - (fz - a.z) * a.k / k}; }
        pintar();
        if (p < 1) passoAnim = requestAnimationFrame(quadro); else if (fim) fim();
      });
    }
    function parar() { cancelAnimationFrame(passoAnim); if (cam) meta = cam; }
    /* Ampliar por um fator, com o ponto (px, py) do palco parado */
    function ampliar(f, px, py, ms, solto) {
      var a = ms ? meta : cam, k = limitar(a.k * f, inteira.k * (solto ? .8 : 1), kMax), x = a.x + (px - W / 2) / a.k, z = a.z + (py - H / 2) / a.k;
      var v = {k: k, x: x - (px - W / 2) / k, z: z - (py - H / 2) / k};
      if (k <= inteira.k * 1.001 && !solto) { largar(); v = inteira; } else if (!solto) v = conter(v);
      mover(v, ms);
    }
    function passo(f) { ampliar(f, W / 2, H / 2, 350); }
    function voltar(foco) {
      if (!folha || !(ampliado() || casa)) return false;
      var antes = casa; largar();
      if (foco === true) { var i = folha.casas.indexOf(antes); if (alvos.children[i < 0 ? 0 : i]) alvos.children[i < 0 ? 0 : i].focus({preventScroll: true}); }
      mover(inteira, AFASTA); return true;
    }

    /* ---------- Folhas e casas ---------- */
    function ir(id, idCasa) {
      var f = por[id]; if (!f) return;
      var mudou = f !== folha; folha = f;
      if (mudou) {
        if (casa) { casa = null; raiz.removeAttribute('data-casa'); veu.classList.remove('vp-ve'); }
        trocar(f);
        montarLetras(); montarAlvos();
        numero.innerHTML = '<b>' + f.n + '</b><span>de 0' + folhas.length + '</span>';
        quadrar();
        campos.innerHTML = [['Projeto', DADOS.projeto], ['Local', DADOS.local], ['Escala', '1:' + f.escala + ' em A3'], ['Data', DADOS.data]].filter(function (q) { return q[1]; }).map(function (q) { return '<dt>' + q[0] + '</dt><dd>' + q[1] + '</dd>'; }).join('');
      }
      largar();
      if (W) { caberCartucho(); inteira = verTudo(); }
      var alvo = idCasa && f.casas.filter(function (c) { return c.id === idCasa; })[0];
      if (alvo) escolher(alvo); else if (W) mover(inteira, cam ? AFASTA : 0);
      avisar();
    }
    /* As folhas têm todas as mesmas coordenadas: a parte comum fica parada e só muda o resto. Um piso surge por cima do que lá estava; uma
       casa sozinha fica por baixo e é o piso que se desfaz */
    function trocar(f) {
      var velho = desenho.firstChild && !suave.matches ? desenho : null, piso = f.casas.length;
      [].forEach.call(mundo.querySelectorAll('.vp-velho'), function (g) { g.remove(); });
      desenho = criarSvg('g', {}); desenho.innerHTML = f.svg; desenho.toggleAttribute('data-tipo', !piso);
      if (!velho) { mundo.replaceChildren(desenho, veu, realce); return; }
      velho.setAttribute('class', 'vp-velho' + (piso ? '' : ' vp-sai')); if (piso) desenho.setAttribute('class', 'vp-entra');
      mundo.insertBefore(desenho, piso ? veu : velho);
      setTimeout(function () { velho.remove(); }, 450);
    }
    function quadrar() {
      var q = folha.quadro, l = function (r, c) { return '<tr' + (c ? ' class="vp-soma"' : '') + '><td>' + r[0] + '</td><td>' + r[1] + ' ' + M2 + '</td></tr>'; };
      quadro.innerHTML = '<caption>' + q.titulo + '</caption><tbody>' + q.linhas.map(function (r) { return l(r); }).join('') + (q.total ? l(q.total, 1) + l(q.varanda) + l(q.bruta) : '') + '</tbody>';
    }
    function escolher(c) {
      casa = c;
      veu.setAttribute('d', 'M-60 -60H60V60H-60Z' + c.zona); veu.classList.add('vp-ve'); realce.setAttribute('d', '');
      [].forEach.call(desenho.querySelectorAll('.vp-mobilia'), function (g) { g.classList.toggle('vp-ve', g.getAttribute('data-casa') === c.id); });
      marcar();
      if (W) mover(verCaixa(c.caixa, .3), CHEGA);
      avisar();
    }
    function largar() {
      if (!casa) return;
      casa = null; veu.classList.remove('vp-ve');
      [].forEach.call(desenho.querySelectorAll('.vp-mobilia'), function (g) { g.classList.remove('vp-ve'); });
      marcar();
      avisar();
    }
    function marcar() { raiz.toggleAttribute('data-casa', !!casa); folha.casas.forEach(function (c, i) { var e = alvos.children[i]; if (c === casa) e.setAttribute('aria-current', 'true'); else e.removeAttribute('aria-current'); }); }
    var ultimo = '';
    function avisar() {
      var d = {folha: folha.id, casa: casa ? casa.id : null, ampliado: ampliado()}, s = JSON.stringify(d);
      if (s === ultimo) return; ultimo = s;
      elemento.dispatchEvent(new CustomEvent('visorplantas', {bubbles: true, detail: d}));
    }
    function estado() {
      var a = ampliado() || !!casa;
      raiz.toggleAttribute('data-ampliado', a);
      palco.toggleAttribute('data-solto', meta.k > (casa ? verCaixa(casa.caixa, .3) : inteira).k * 1.02);
      menos.setAttribute('aria-disabled', meta.k <= inteira.k * 1.001 ? 'true' : 'false');
      mais.setAttribute('aria-disabled', meta.k >= kMax * .999 ? 'true' : 'false');
      avisar();
    }

    /* ---------- Alvos ---------- */
    function montarAlvos() {
      alvos.textContent = '';
      listaAlvos = (folha.casas.length ? folha.casas : folha.divisoes).map(function (c) {
        var e = criar('button', 'vp-alvo', alvos), forma = c.zona || 'M' + c.caixa[0] + ' ' + c.caixa[1] + 'H' + c.caixa[2] + 'V' + c.caixa[3] + 'H' + c.caixa[0] + 'Z';
        e.type = 'button'; e.setAttribute('aria-label', c.nome);
        /* O alvo tem a forma da casa, não a do retângulo à volta dela */
        if (c.zona) e.style.clipPath = 'polygon(' + c.zona.match(/-?[\d.]+ -?[\d.]+/g).map(function (p) { p = p.split(' '); return pc(p[0], 0) + ' ' + pc(p[1], 1); }).join(',') + ')';
        function pc(v, i) { return ((v - c.caixa[i]) / (c.caixa[i + 2] - c.caixa[i]) * 100).toFixed(2) + '%'; }
        e.addEventListener('click', function (ev) { realce.setAttribute('d', ''); if (c.zona) escolher(c); else mover(verCaixa(c.caixa, .5), CHEGA); if (ev.detail) e.blur(); });
        e.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse' && rato.matches && c !== casa && !raton) realce.setAttribute('d', forma); });
        e.addEventListener('pointerleave', function () { realce.setAttribute('d', ''); });
        e.addEventListener('focus', function () { if (e.matches(':focus-visible') && c !== casa) realce.setAttribute('d', forma); });
        e.addEventListener('blur', function () { realce.setAttribute('d', ''); });
        return {e: e, c: c.caixa};
      });
    }

    /* ---------- Letras: tamanho fixo no ecrã, e só aparecem onde cabem ---------- */
    var TAM = {div: .92, duche: .84, nota: .84, mini: .74, lado: .86, casa: 2.3, cota: .8};
    /* Num ecrã grande, com o cartucho à vista, a planta pode estar a ser vista a cinco metros: nenhuma letra do piso inteiro desce de .97, que são 24 px em
       1920. O que não couber assim não aparece */
    function corpo(k) { return amplo ? Math.max(TAM[k], .97) : TAM[k]; }
    function largura(t, peso, px) {
      var c = peso + t; if (!(c in larguras)) { medidor.font = peso + ' 100px Aileron, "Helvetica Neue", Arial, sans-serif'; larguras[c] = medidor.measureText(t.replace('²', '1')).width / 100; }
      return larguras[c] * px;
    }
    function escrever(g, t, y, em, classe, peso, halo) {
      function um(c) {
        var e = criarSvg('text', {x: 0, 'class': c, 'font-weight': peso}, g), p = t.split('²');
        e.textContent = p[0]; if (p.length > 1) { var s = criarSvg('tspan', {}, e); s.textContent = '2'; }
        return {e: e, y: y, em: em};
      }
      return (halo ? [um('vp-halo' + (halo > 1 ? ' vp-cinza' : ''))] : []).concat(um(classe));
    }
    function montarLetras() {
      letras.textContent = ''; rotulos = []; cotas = [];
      folha.rotulos.forEach(function (r) {
        var g = criarSvg('g', {}, letras), grande = r.k === 'casa', cinza = /Varanda|Duche|Elevador|Patamar|Átrio|Armários|Rampa|Sobe|Desce/.test(r.l[0]), h = r.k === 'div' ? (cinza ? 2 : 1) : 0, forte = r.k === 'div' || r.k === 'duche' || grande;
        var linhas = r.l.map(function (t) { return {t: t, em: 1, peso: forte ? 600 : 400, c: forte ? '' : 'vp-l2'}; });
        if (r.a) linhas.push({t: r.a + '\u00a0m²', em: grande ? .56 : 1, peso: 400, c: 'vp-l2', area: 1});
        var y = 0, partes = [], w = 0;
        linhas.forEach(function (q, i) { y += i ? 1.22 * q.em + (grande ? .04 : 0) : 0; partes.push({q: q, y: y}); w = Math.max(w, largura(q.t, q.peso, q.em)); });
        var wNome = Math.max.apply(null, linhas.filter(function (q) { return !q.area; }).map(function (q) { return largura(q.t, q.peso, q.em); })), alto = y + (linhas.length > 1 ? .9 : .8);
        var els = []; partes.forEach(function (p) { escrever(g, p.q.t, p.y - y / 2 + .34, p.q.em, p.q.c, p.q.peso, h).forEach(function (e) { e.area = p.q.area; els.push(e); }); });
        var o = {r: r, g: g, els: els, w: w, wNome: wNome, h: alto, s: 0, y: y};
        if (grande) { o.sinal = criarSvg('g', {'class': 'vp-mais'}, g); criarSvg('circle', {r: 11}, o.sinal); criarSvg('path', {d: 'M-5.5 0h11M0 -5.5v11'}, o.sinal); }
        rotulos.push(o);
      });
      folha.cotas.forEach(function (q) {
        var g = criarSvg('g', {}, letras), l = criarSvg('path', {'class': 'vp-cota'}, g), t = criarSvg('g', {}, g);
        cotas.push({q: q, g: g, l: l, t: t, els: escrever(t, q.t, 0, 1, 'vp-l2', 400, 0), h: Math.abs(q.a[1] - q.b[1]) < .01, m: Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1])});
      });
    }
    function tamanho(els, px) {
      els.forEach(function (p) {
        p.e.setAttribute('font-size', (p.em * px).toFixed(2)); p.e.setAttribute('y', (p.y * px).toFixed(2));
        if (p.e.classList.contains('vp-halo')) p.e.setAttribute('stroke-width', (px * .32).toFixed(2));
        var s = p.e.querySelector('tspan'); if (s) { s.setAttribute('font-size', (p.em * px * .62).toFixed(2)); s.setAttribute('dy', (-p.em * px * .34).toFixed(2)); }
      });
    }

    /* ---------- Pintar ---------- */
    function pintar() {
      if (!vivo || !cam || !W) return;
      var k = cam.k, tx = W / 2 - cam.x * k, tz = H / 2 - cam.z * k, X = function (x) { return x * k + tx; }, Z = function (z) { return z * k + tz; };
      mundo.setAttribute('transform', 'matrix(' + k.toFixed(4) + ' 0 0 ' + k.toFixed(4) + ' ' + tx.toFixed(2) + ' ' + tz.toFixed(2) + ')');
      var piso = folha.casas.length, perto = piso && !casa && k > inteira.k * 1.4 && k * 2.2 > b * 4.6;
      rotulos.forEach(function (o) {
        var r = o.r, ve, px = b * corpo(r.k), casaR = r.k === 'casa', rx = r.x, rz = r.z;
        if (casa) ve = r.casa === casa.id && !casaR;
        else if (!piso) ve = true;
        else ve = r.casa ? casaR !== !!perto : true;
        if (ve) {
          var cabe = r.w * k / o.w, cabeNome = r.w * k / o.wNome, minimo = casaR ? .3 : amplo && piso && !r.casa ? .99 : Math.max(r.k === 'duche' ? .64 : .68, 10.5 / px), alto = r.h * k / o.h;
          /* O sinal de mais por baixo da área diz que a casa se abre. Se não couber, a área fica com o espaço dele */
          if (casaR) { var e = Math.max(.8, b / 16 * .95), sobra = (4.4 * k - 24 * e - 4) / o.h * .56 >= 10.5; alto = (4.4 * k - (sobra ? 24 * e + 4 : .8 * k)) / o.h; }
          var s = Math.min(px, cabe, alto), semArea = false;
          if (s < px * minimo && !casaR) { s = Math.min(px, cabeNome, r.h * k / (o.h - (r.a ? 1.22 : 0))); semArea = true; }
          if (s < px * minimo) ve = false;
          else {
            if (Math.abs(s - o.s) > .2) { tamanho(o.els, s); o.s = s; }
            if (semArea !== o.semArea) { o.els.forEach(function (e) { if (e.area) e.e.style.display = semArea ? 'none' : ''; }); o.semArea = semArea; }
            o.g.setAttribute('transform', 'translate(' + X(rx).toFixed(1) + ' ' + (Z(rz) + (semArea ? .61 * s : 0)).toFixed(1) + ')' + (r.r ? ' rotate(' + r.r + ')' : ''));
            if (o.sinal) {
              var sobe = sobra ? 12 * e + 2 : 0;
              o.sinal.setAttribute('transform', 'translate(0 ' + ((o.y / 2 + .62) * s + 12 * e).toFixed(1) + ') scale(' + e.toFixed(2) + ')'); o.sinal.style.display = sobra ? '' : 'none';
              o.g.setAttribute('transform', 'translate(' + X(rx).toFixed(1) + ' ' + (Z(rz) - sobe).toFixed(1) + ')');
            }
          }
        }
        if (ve !== o.ve) { o.g.style.display = ve ? '' : 'none'; o.ve = ve; }
      });
      var cc = !casa && (cotado || (!piso && k > inteira.k * 1.5)), pc = b * corpo('cota');
      cotas.forEach(function (o) {
        var ax = X(o.q.a[0]), ay = Z(o.q.a[1]), bx = X(o.q.b[0]), by = Z(o.q.b[1]), d = b * .22, w = o.m * k, ve = cc && w > largura(o.q.t, 400, pc) + 4;
        o.g.style.display = ve ? '' : 'none'; if (!ve) return;
        o.l.setAttribute('d', 'M' + ax.toFixed(1) + ' ' + ay.toFixed(1) + 'L' + bx.toFixed(1) + ' ' + by.toFixed(1) + [[ax, ay], [bx, by]].map(function (p) { return 'M' + (p[0] - d).toFixed(1) + ' ' + (p[1] + d).toFixed(1) + 'l' + (2 * d).toFixed(1) + ' ' + (-2 * d).toFixed(1); }).join(''));
        if (o.s !== pc) { tamanho(o.els, pc); o.s = pc; }
        o.t.setAttribute('transform', 'translate(' + ((ax + bx) / 2).toFixed(1) + ' ' + ((ay + by) / 2).toFixed(1) + ')' + (o.h ? '' : ' rotate(-90)') + ' translate(0 ' + (-b * .3).toFixed(1) + ')');
      });
      listaAlvos.forEach(function (a) { var s = a.e.style; s.transform = 'translate(' + X(a.c[0]).toFixed(1) + 'px,' + Z(a.c[1]).toFixed(1) + 'px)'; s.width = ((a.c[2] - a.c[0]) * k).toFixed(1) + 'px'; s.height = ((a.c[3] - a.c[1]) * k).toFixed(1) + 'px'; });
      /* Régua: o comprimento redondo que melhor enche o canto */
      var m = [.5, 1, 2, 5].filter(function (v) { return v * k <= canto; }).pop() || .5;
      regua.style.width = (m * k).toFixed(1) + 'px';
      if (regua.m !== m) { regua.m = m; regua.firstChild.textContent = String(m).replace('.', ',') + '\u00a0m'; }
      mob.hidden = !!piso && !casa;
    }

    /* ---------- Medida ---------- */
    /* O corpo de letra e as margens são os da página (--fs-p, --mar): lê-se o que o CSS resolveu */
    function medir() {
      var r = raiz.getBoundingClientRect();
      if (!r.width || !r.height || !vivo) return;
      var estilo = getComputedStyle(raiz), z = getComputedStyle(zoom);
      b = parseFloat(estilo.fontSize); M = [parseFloat(z.right) || 0, parseFloat(z.bottom) || 0]; bot = mais.offsetHeight || 44;
      raiz.style.setProperty('--vp-t', limitar(b / 16, .9, 3.2).toFixed(2));
      cotado = r.width >= 700 && r.height >= 600;
      /* O cartucho entra se o desenho não perder com isso mais de um quarto */
      var larg = 15.6 * b, piso = comMedidas(por['pisos-1-a-3'] || folhas[0]);
      H = r.height; W = r.width; var k0 = Math.max(acima(piso).k, aoLado(piso).k); W = r.width - larg;
      var cartucho = H >= 600 && Math.max(acima(piso).k, aoLado(piso).k) >= .74 * k0;
      if (!cartucho) W = r.width;
      raiz.toggleAttribute('data-cart', cartucho); amplo = cartucho;
      pilha = aoLado(piso).k > acima(piso).k;
      raiz.toggleAttribute('data-pilha', pilha);
      /* O que sobra no canto da régua ao lado dos botões, já a contar com "Ver tudo". Se a nota não couber numa linha, fica em duas */
      canto = palco.clientWidth - parseFloat(getComputedStyle(pe).left) - M[0] - zoom.offsetWidth - .8 * b;
      raiz.toggleAttribute('data-justo', largura(NOTA_MOB, 400, corpo('nota') * b) + 2 > canto);
      canto = pilha ? M[0] + bot - b : Math.min(W * .3, b * 7, canto);
      caberCartucho();
      kMax = Math.max(W, H) / 2.6;
      if (!folha) return;
      var livre = cam && inteira && ampliado() && !casa ? {f: cam.k / inteira.k, x: cam.x, z: cam.z} : null;
      rotulos.forEach(function (o) { o.s = 0; }); cotas.forEach(function (o) { o.s = 0; });
      inteira = verTudo(); kMax = Math.max(kMax, inteira.k * 3);
      mover(casa ? verCaixa(casa.caixa, .3) : livre ? conter({k: limitar(livre.f * inteira.k, inteira.k, kMax), x: livre.x, z: livre.z}) : inteira, 0);
    }
    /* Quando a altura não chega: sai a legenda, o número sobe para o canto e saem os campos */
    function caberCartucho() {
      cart.dataset.corta = '';
      if (raiz.hasAttribute('data-cart')) for (var i = 1; i <= 3 && cart.scrollHeight > cart.clientHeight + 1; i++) cart.dataset.corta += ' ' + i;
    }

    /* ---------- Dedos ---------- */
    var toque = null, inercia = 0;
    function ponto(e) { var r = palco.getBoundingClientRect(); return {x: e.clientX - r.left, y: e.clientY - r.top}; }
    function par(ev) { var a = ponto(ev.touches[0]), c = ponto(ev.touches[1]); return {x: (a.x + c.x) / 2, y: (a.y + c.y) / 2, d: Math.max(20, Math.hypot(a.x - c.x, a.y - c.y))}; }
    function comecar(ev) {
      cancelAnimationFrame(inercia);
      if (zoom.contains(ev.target) || !cam) { toque = null; return; }
      if (ev.touches.length === 2) { if (ev.cancelable) ev.preventDefault(); parar(); var p = par(ev); toque = {n: 2, p: p, c: cam, moveu: true}; }
      else if (ev.touches.length === 1 && palco.hasAttribute('data-solto')) { var q = ponto(ev.touches[0]); toque = {n: 1, p: q, u: q, t: ev.timeStamp, vx: 0, vy: 0, moveu: false, fim: [acaba(-1), acaba(1)]}; }
      else toque = null;
    }
    /* Já não há desenho para cima (-1) ou para baixo (1)? */
    function acaba(d) { return Math.abs(conter({k: cam.k, x: cam.x, z: cam.z + d * 4 / cam.k}).z - cam.z) * cam.k < 1; }
    function arrastar(p, t, o) {
      var dx = p.x - o.u.x, dy = p.y - o.u.y, dt = Math.max(1, t - o.t);
      o.vx = .7 * dx / dt + .3 * o.vx; o.vy = .7 * dy / dt + .3 * o.vy; o.u = p; o.t = t;
      mover(conter({k: cam.k, x: cam.x - dx / cam.k, z: cam.z - dy / cam.k}), 0);
    }
    function mexer(ev) {
      if (!toque) return;
      if (toque.n === 2 && ev.touches.length === 2) {
        if (ev.cancelable) ev.preventDefault();
        var p = par(ev), c = toque.c, k = limitar(c.k * p.d / toque.p.d, inteira.k * .8, kMax);
        var x = c.x + (toque.p.x - W / 2) / c.k, z = c.z + (toque.p.y - H / 2) / c.k;
        mover({k: k, x: x - (p.x - W / 2) / k, z: z - (p.y - H / 2) / k}, 0);
      } else if (toque.n === 1 && ev.touches.length === 1) {
        var q = ponto(ev.touches[0]);
        if (!toque.moveu && Math.hypot(q.x - toque.p.x, q.y - toque.p.y) < 6) return;
        if (!toque.moveu) { parar(); toque.moveu = true; toque.u = q; toque.t = ev.timeStamp; }
        if (ev.cancelable) ev.preventDefault();
        arrastar(q, ev.timeStamp, toque);
      }
    }
    function acabar(ev) {
      if (!toque) return;
      var o = toque;
      if (o.n === 2) {
        toque = null;
        if (cam.k <= inteira.k * 1.04) { largar(); mover(inteira, 260); }
        else { mover(conter(cam), 220); if (ev.touches.length === 1) { var q = ponto(ev.touches[0]); toque = {n: 1, p: q, u: q, t: ev.timeStamp, vx: 0, vy: 0, moveu: false}; } }
        return;
      }
      toque = null;
      /* Um arrasto que já começou no fim do desenho passa à página, como numa lista dentro de outra */
      var dx = o.u.x - o.p.x, dy = o.u.y - o.p.y;
      if (o.fim && opcoes.sair && Math.abs(dy) > 70 && Math.abs(dy) > 1.6 * Math.abs(dx) && o.fim[dy < 0 ? 1 : 0]) { opcoes.sair(dy < 0 ? 1 : -1); return; }
      if (o.moveu && ev.timeStamp - o.t < 60) deslizar(o.vx, o.vy);
    }
    /* O arrasto acaba a abrandar, e um toque para-o */
    function deslizar(vx, vy) {
      if (suave.matches || Math.hypot(vx, vy) < .15) return;
      var t0 = 0;
      inercia = requestAnimationFrame(function quadro(t) {
        var dt = t0 ? Math.min(40, t - t0) : 16; t0 = t; var f = Math.exp(-dt / 180); vx *= f; vy *= f;
        var v = conter({k: cam.k, x: cam.x - vx * dt / cam.k, z: cam.z - vy * dt / cam.k}), parou = v.x === cam.x && v.z === cam.z;
        mover(v, 0);
        if (!parou && Math.hypot(vx, vy) > .02) inercia = requestAnimationFrame(quadro);
      });
    }

    /* ---------- Rato e roda ---------- */
    var raton = null, engolir = false;
    function carregar(ev) {
      engolir = false; cancelAnimationFrame(inercia);
      if (ev.button || !raiz.hasAttribute('data-ampliado') || zoom.contains(ev.target)) return;
      var p = ponto(ev); raton = {p: p, u: p, t: ev.timeStamp, vx: 0, vy: 0, moveu: false};
      window.addEventListener('mousemove', levar); window.addEventListener('mouseup', soltar);
    }
    function levar(ev) {
      if (!raton) return; var p = ponto(ev);
      if (!raton.moveu) { if (Math.hypot(p.x - raton.p.x, p.y - raton.p.y) < 4) return; raton.moveu = true; parar(); realce.setAttribute('d', ''); palco.toggleAttribute('data-arrasta', true); }
      ev.preventDefault(); arrastar(p, ev.timeStamp, raton);
    }
    function soltar(ev) {
      window.removeEventListener('mousemove', levar); window.removeEventListener('mouseup', soltar);
      var o = raton; raton = null; palco.toggleAttribute('data-arrasta', false);
      if (o && o.moveu) { engolir = true; setTimeout(function () { engolir = false; }, 0); if (ev && ev.timeStamp - o.t < 60) deslizar(o.vx, o.vy); }
    }
    function clicar(ev) { if (engolir) { ev.stopPropagation(); ev.preventDefault(); engolir = false; } }
    /* Tocar fora da casa aberta volta ao piso, como tocar na imagem nos outros capítulos */
    function fora(ev) {
      if (!casa || !cam || ev.target.closest('button')) return;
      var p = ponto(ev), x = cam.x + (p.x - W / 2) / cam.k, z = cam.z + (p.y - H / 2) / cam.k, c = casa.caixa;
      if (x < c[0] || x > c[2] || z < c[1] || z > c[3]) voltar();
    }
    /* Só a roda com Ctrl amplia (é também o que o trackpad manda ao beliscar). A roda simples segue para a página */
    function rodar(ev) {
      if (!ev.ctrlKey || !cam) return;
      ev.preventDefault(); ev.stopPropagation(); cancelAnimationFrame(inercia); parar();
      var p = ponto(ev), d = ev.deltaMode ? ev.deltaY * 16 : ev.deltaY; ampliar(Math.exp(-limitar(d, -60, 60) * .01), p.x, p.y, 0);
    }
    /* Safari no computador: beliscar no trackpad */
    var gesto = 1;
    function gestoInicio(ev) { ev.preventDefault(); gesto = 1; }
    function gestoMuda(ev) { ev.preventDefault(); if (toque || !cam || 'ontouchstart' in window) return; parar(); var p = ponto(ev); ampliar(ev.scale / gesto, p.x, p.y, 0); gesto = ev.scale; }

    /* ---------- Teclas ---------- */
    function tecla(ev) {
      if (!folha || !cam || ev.ctrlKey || ev.metaKey || ev.altKey) return false;
      var t = ev.key, d = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[t];
      if (t === '+' || t === '=') { passo(1.6); return true; }
      if (t === '-') { passo(1 / 1.6); return true; }
      if (t === '0') { voltar(); return true; }
      if (t === 'Escape') return voltar(raiz.contains(document.activeElement));
      /* Com Maiúsculas, as setas movem o desenho ampliado. Sem elas são sempre da página */
      if (d && ev.shiftKey && ampliado()) { mover(conter({k: meta.k, x: meta.x + d[0] * W * .25 / meta.k, z: meta.z + d[1] * H * .25 / meta.k}), 220); return true; }
      return false;
    }
    function teclaAqui(ev) { if (!ev.defaultPrevented && tecla(ev)) { ev.preventDefault(); ev.stopPropagation(); } }

    /* ---------- Ligar ---------- */
    var ouvidos = [[palco, 'touchstart', comecar, {passive: false}], [palco, 'touchmove', mexer, {passive: false}], [palco, 'touchend', acabar], [palco, 'touchcancel', acabar], [palco, 'mousedown', carregar], [palco, 'click', clicar, true], [palco, 'click', fora],
      [palco, 'wheel', rodar, {passive: false}], [palco, 'gesturestart', gestoInicio, {passive: false}], [palco, 'gesturechange', gestoMuda, {passive: false}], [raiz, 'keydown', teclaAqui]];
    ouvidos.forEach(function (o) { o[0].addEventListener(o[1], o[2], o[3]); });
    elemento.appendChild(raiz);
    ir(por[opcoes.inicio] ? opcoes.inicio : 'pisos-1-a-3', opcoes.casa);
    var olho = 'ResizeObserver' in window ? new ResizeObserver(medir) : null;
    if (olho) olho.observe(raiz); else window.addEventListener('resize', medir);
    medir();
    /* As larguras do texto só são certas depois de a letra chegar */
    if (document.fonts && document.fonts.load) Promise.all(['400', '600', '700'].map(function (p) { return document.fonts.load(p + ' 20px Aileron'); })).then(function () {
      if (!vivo) return; larguras = {}; montarLetras(); medir();
    }, function () {});

    return {
      ir: ir, voltar: function () { return voltar(); }, tecla: tecla,
      destruir: function () {
        if (!vivo) return; vivo = false; cancelAnimationFrame(passoAnim); cancelAnimationFrame(inercia);
        if (olho) olho.disconnect(); else window.removeEventListener('resize', medir);
        ouvidos.forEach(function (o) { o[0].removeEventListener(o[1], o[2], o[3]); });
        toque = raton = null;
        window.removeEventListener('mousemove', levar); window.removeEventListener('mouseup', soltar);
        raiz.remove();
      }
    };
  };
})();
