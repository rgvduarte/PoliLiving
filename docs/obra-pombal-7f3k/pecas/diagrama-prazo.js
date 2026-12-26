/* Diagrama do prazo: barras horizontais sobre um eixo de meses, sem dependências.

   var d = diagramaPrazo(el, {dados, escolher, calmo})
     el        elemento vazio com largura e altura; a letra preferida é o font-size dele (na página, var(--fs-p)). Encolhe se for preciso,
               nunca abaixo de 12 px, e o desenho fica centrado na altura que sobrar
     dados     o conteúdo de prazo.json; cada fase pode trazer um nome curto (curto), para quando o espaço não chega
     escolher  escolher(i): chamada quando se toca na barra da fase i. Não muda nada sozinha: quem a recebe decide e responde com d.escolher(i)
     calmo     true para não haver transições nem cursor (prefers-reduced-motion)

   d.escolher(i)   põe a fase i em destaque; -1 tira o destaque
   d.cursor(t)     filme em t (0 a 1): o cursor vai ao mês que se está a ver e as barras enchem-se à passagem; null acaba o filme de uma vez,
                   com tudo cheio e sem cursor
   d.terminar(ms)  no fim do filme: o cursor desliza de onde está até ao último mês e desaparece. Devolve uma promessa
   d.mes(t)        o mês que corresponde ao instante t do filme
   d.tamanho()     volta a medir; chamar quando o espaço muda
   d.destruir()    desfaz tudo */
(function(){
  'use strict';
  function no(t, c, x){ var e = document.createElement(t); if(c) e.className = c; if(x != null) e.textContent = x; return e; }
  function lim(v, a, b){ return Math.max(a, Math.min(b, v)); }

  /* Curva que passa pelas marcas sem parar nem andar para trás (cúbica monótona) */
  function curva(p){
    var n = p.length, d = [], m = [], i;
    for(i = 0; i < n - 1; i++) d.push((p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]));
    for(i = 0; i < n; i++) m.push(i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]));
    return function(x){
      x = lim(x, p[0][0], p[n - 1][0]);
      for(var i = 0; i < n - 2 && x > p[i + 1][0];) i++;
      var h = p[i + 1][0] - p[i][0], u = (x - p[i][0]) / h, v = u * u, w = v * u;
      return (2 * w - 3 * v + 1) * p[i][1] + (w - 2 * v + u) * h * m[i] + (3 * v - 2 * w) * p[i + 1][1] + (w - v) * h * m[i + 1];
    };
  }

  window.diagramaPrazo = function(el, o){
    var D = o.dados, F = D.fases, M = D.meses, calmo = !!o.calmo, escolhida = -1, agora = null, corre = 0, larg = 0, alt = 0;
    var doFilme = D.filme && D.filme.marcas ? curva(D.filme.marcas) : function(t){ return t * M; };
    var raiz = no('div', 'dprazo' + (calmo ? ' calmo' : '')), campo = no('div', 'dprazo-campo'), janela = no('div', 'dprazo-entrega'), lista = no('ol', 'dprazo-fases'),
      eixo = no('div', 'dprazo-eixo'), cursor = no('div', 'dprazo-cursor'), marca = no('span', '', D.entrega[0] + ' a ' + D.entrega[1] + ' meses'), nums = [], caixas = [];
    raiz.setAttribute('role', 'group');
    raiz.setAttribute('aria-label', 'Fases da obra ao longo de ' + M + ' meses. Entrega entre o mês ' + D.entrega[0] + ' e o mês ' + D.entrega[1] + '.');
    [janela, eixo, cursor].forEach(function(e){ e.setAttribute('aria-hidden', 'true'); });
    janela.style.left = 100 * D.entrega[0] / M + '%'; janela.style.width = 100 * (D.entrega[1] - D.entrega[0]) / M + '%';
    janela.appendChild(marca);
    for(var i = 0; i <= M; i++){ var tr = no('i'); tr.style.left = 100 * i / M + '%'; eixo.appendChild(tr); }
    for(i = 0; i <= M; i++){
      var b = no('b', i === 0 ? 'p' : i === M ? 'u' : '', i === M ? M + ' meses' : String(i));
      b.style.left = 100 * i / M + '%'; eixo.appendChild(b); nums.push(b);
    }
    function dito(m){ return String(m).replace('.', ','); }
    F.forEach(function(f, i){
      var li = no('li'), b = no('button', 'dprazo-fase'), s = no('span'), n = no('b', '', f.rotulo), c = no('b', '', f.curto || f.rotulo), e = no('i'); e.setAttribute('aria-hidden', 'true');
      b.type = 'button'; b.setAttribute('aria-pressed', 'false');
      b.setAttribute('aria-label', f.rotulo + ', do mês ' + dito(f.inicio) + ' ao mês ' + dito(f.fim));
      s.appendChild(n); s.appendChild(c); b.appendChild(s); b.appendChild(e); li.appendChild(b); lista.appendChild(li);
      b.addEventListener('click', function(ev){ if(o.escolher) o.escolher(i); else escolher(i === escolhida ? -1 : i); if(ev.detail) b.blur(); });
      caixas.push({li: li, b: b, s: s, n: n, c: c, e: e, f: f});
    });
    campo.appendChild(janela); campo.appendChild(lista); campo.appendChild(eixo); campo.appendChild(cursor); raiz.appendChild(campo); el.appendChild(raiz);

    /* ---------- Medidas ---------- */

    /* As fases repartem-se por três linhas, pela ordem: a seguinte desce sempre um degrau. Com pouca altura e muita largura são duas, cada
       fase na primeira linha livre. Se os dados mudarem e duas fases se tocarem, há mais linhas.
       Devolve a linha de cada fase e a posição do nome, em píxeis, ou null se algum nome não couber */
    function arrumar(k, W, nomes, f){
      var postas = [], folga = .9 * f;
      function livre(q){ return postas.every(function(p){ return p.k !== q.k || (q.x0 >= p.x1 - .5 || q.x1 <= p.x0 + .5) && (q.a >= p.b + folga || q.b + folga <= p.a); }); }
      return F.every(function(fase, i){
        var x0 = fase.inicio / M * W, x1 = fase.fim / M * W, n = nomes[i] * f, a = x0;
        if(a + n > W) a = Math.max(0, Math.max(x1, n) - n);                     /* não cabe até ao bordo: acaba onde acaba a barra */
        var q = {i: i, k: k > 2 ? i % k : 0, a: a, b: a + n, x0: x0, x1: x1, n: a};
        for(var v = 0; v < k && !livre(q); v++) q.k = (q.k + 1) % k;             /* o degrau dela está ocupado: a linha livre seguinte */
        if(!livre(q)) return false;
        /* na primeira linha, o nome de uma fase não pode bater no da janela de entrega */
        if(q.k === 0 && fase.inicio < D.entrega[0] && q.b + .6 * f > D.entrega[0] / M * W) return false;
        return postas.push(q);
      }) ? postas : null;
    }
    /* A maior letra, até à preferida, com que k linhas cabem na altura, com o alvo mínimo do toque, e os nomes na largura */
    function melhor(k, W, H, nomes, quer, alvo){
      for(var f = Math.max(12, Math.round(quer * 2) / 2); f >= 12; f -= .5){
        var e = Math.ceil(1.75 * f), l = Math.floor((H - e) / k), a;
        if(l >= Math.max(alvo, 2.45 * f) && (a = arrumar(k, W, nomes, f))) return {k: k, f: f, e: e, l: l, a: a};
      }
      return null;
    }
    function tamanho(){
      var W = larg = raiz.clientWidth, H = alt = raiz.clientHeight;
      if(!W || !H) return;
      var quer = parseFloat(getComputedStyle(el).fontSize) || 16, f, k, a, l, e;
      /* mede os nomes uma vez, numa letra de referência */
      raiz.style.setProperty('--f', '100px');
      function mede(q){ return caixas.map(function(c){ return c[q].getBoundingClientRect().width / 100; }); }
      raiz.classList.remove('curtos'); var nomes = mede('n'); raiz.classList.add('curtos'); var curtos = mede('c'); raiz.classList.remove('curtos');
      var entrega = marca.getBoundingClientRect().width / 100, num = nums[M].getBoundingClientRect().width / 100;
      function tenta(nomes){
        var r = melhor(3, W, H, nomes, quer, 44), s2 = r && r.f >= Math.max(.92 * quer, Math.min(quer, 22)) ? null : melhor(2, W, H, nomes, quer, 44);
        return s2 && (!r || s2.f > r.f) ? s2 : r;
      }
      /* Os nomes inteiros se couberem com a letra preferida; se não, os curtos, quando com eles a letra é maior */
      var r = tenta(nomes), c2 = r && r.f >= .92 * quer ? null : tenta(curtos);
      if(c2 && (!r || c2.f > r.f)){ r = c2; nomes = curtos; raiz.classList.add('curtos'); }
      if(!r){ nomes = curtos; raiz.classList.add('curtos'); }
      for(k = 4; k <= F.length && !r; k++) r = melhor(k, W, H, nomes, quer, 44);
      for(k = 3; k <= F.length && !r; k++) r = melhor(k, W, H, nomes, quer, 0);   /* não há altura para alvos de 44 px: os maiores possíveis */
      if(!r){                                                                     /* espaço a menos: uma linha por fase, com a letra mínima */
        f = 12; k = F.length; e = 21; l = Math.max(20, Math.floor((H - e) / k));
        r = {k: k, f: f, e: e, l: l, a: F.map(function(q, i){ return {i: i, k: i, n: Math.min(q.inicio / M * W, W - nomes[i] * f)}; })};
      }
      f = r.f; k = r.k; e = r.e; l = Math.min(r.l, Math.round(4 * f)); a = r.a;
      var barra = Math.round(lim((l - 1.45 * f) * .66, .5 * f, 1.35 * f)), pe = Math.round(Math.min(l - barra - 1.45 * f, .95 * f));
      function por(n, v){ raiz.style.setProperty(n, v + 'px'); }
      por('--f', f); por('--linha', l); por('--barra', barra); por('--pe', pe); por('--eixo', e); por('--topo', l - barra - pe - 1.42 * f); por('--alto', l * k + e);
      a.forEach(function(q){
        var c = caixas[q.i], x0 = c.f.inicio / M * W, x1 = c.f.fim / M * W, ini = Math.min(q.n, x0), fim = Math.max(q.n + nomes[q.i] * f, x1);
        /* o alvo do toque cobre o nome e a barra, com 44 px no mínimo */
        if(fim - ini < 44){ var g = (44 - fim + ini) / 2; ini = Math.max(0, ini - g); fim = Math.min(W, ini + 44); }
        c.li.style.left = ini + 'px'; c.li.style.width = fim - ini + 'px'; c.li.style.top = q.k * l + 'px';
        c.s.style.left = q.n - ini + 'px'; c.e.style.left = x0 - ini + 'px'; c.e.style.width = x1 - x0 - (a.some(function(p){ return p.k === q.k && Math.abs(F[p.i].inicio - c.f.fim) < 1e-6; }) ? 2 : 0) + 'px';
      });
      /* os números do eixo: todos, ou só os pares quando não há largura */
      var passo = W / M > (num + .8) * f ? 1 : 2;
      nums.forEach(function(b, i){ b.hidden = i % passo !== 0 || i === M - 1 && i / M * W + .8 * f > W - num * f;      /* o penúltimo não encosta a "8 meses" */ b.style.display = b.hidden ? 'none' : ''; });
      marca.hidden = marca.style.display = '';
      /* o nome da janela sai quando não cabe, ou quando a última fase fica na linha dele e a linha é baixa: o traço laranja e o título dizem o mesmo */
      if((entrega + .8) * f > (D.entrega[1] - D.entrega[0]) / M * W || a.some(function(q){ return q.k === 0 && q.n + nomes[q.i] * f > D.entrega[0] / M * W; }) && l - barra - pe < 3.2 * f) marca.style.display = 'none';
      mostrar(agora);
      return {letra: f, linhas: k, linha: l, barra: barra, eixo: e, alto: l * k + e};
    }

    /* ---------- Estados ---------- */

    /* m: mês em que se está, ou null para tudo cheio e sem cursor */
    function mostrar(m){
      agora = m;
      caixas.forEach(function(c){ c.b.classList.toggle('falta', m != null && m < c.f.inicio); c.e.style.setProperty('--cheia', m == null ? 1 : lim((m - c.f.inicio) / (c.f.fim - c.f.inicio), 0, 1).toFixed(4)); });
      nums.forEach(function(b, i){ b.classList.toggle('v', m == null ? i === D.entrega[0] || i === D.entrega[1] : i <= m + .02); });
      janela.classList.toggle('v', m == null || m >= D.entrega[0]);
      cursor.classList.toggle('v', m != null && !calmo);
      if(m != null) cursor.style.transform = 'translateX(' + (m / M * larg).toFixed(2) + 'px)';
    }
    function escolher(i){
      escolhida = i == null || !F[i] ? -1 : i;
      raiz.classList.toggle('com-escolha', escolhida >= 0);
      caixas.forEach(function(c, k){ c.b.setAttribute('aria-pressed', String(k === escolhida)); });
      if(escolhida >= 0 && agora != null){ cancelAnimationFrame(corre); mostrar(null); }        /* escolher uma fase acaba o filme */
    }
    function por(t){ cancelAnimationFrame(corre); mostrar(t == null || calmo ? null : doFilme(t)); }
    function terminar(ms){
      cancelAnimationFrame(corre);
      if(agora == null || calmo){ mostrar(null); return Promise.resolve(); }
      return new Promise(function(ok){
        var de = agora, t0 = 0, T = ms || 1100;
        corre = requestAnimationFrame(function passo(t){
          t0 = t0 || t;
          var u = Math.min(1, (t - t0) / T);
          mostrar(de + (M - de) * (1 - Math.pow(1 - u, 2)));                    /* continua ao passo do filme e abranda até ao fim */
          if(u < 1) corre = requestAnimationFrame(passo); else{ mostrar(null); ok(); }
        });
      });
    }
    var olha = window.ResizeObserver ? new ResizeObserver(function(){ if(raiz.clientWidth !== larg || raiz.clientHeight !== alt) tamanho(); }) : null;
    if(olha) olha.observe(raiz);
    var vivo = true, r = tamanho();
    if(document.fonts && document.fonts.ready) document.fonts.ready.then(function(){ if(vivo) tamanho(); });
    return {escolher: escolher, cursor: por, terminar: terminar, mes: doFilme, tamanho: tamanho, medidas: r,
      destruir: function(){ vivo = false; cancelAnimationFrame(corre); if(olha) olha.disconnect(); raiz.remove(); }};
  };
})();
