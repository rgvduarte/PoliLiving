/* As folhas 05 a 07 do PDF das plantas: implantação no terreno da Rua Quinta dos Pereiras, corte transversal e alçados.
   Só para o PDF (folha-plantas.js); o visor da página mostra as quatro folhas das plantas. Usado por gerar-plantas.js, que passa a
   geometria mestre e as funções de desenho. Convenção das coordenadas do desenho: x para a direita, z para baixo na folha; nos cortes e
   alçados z = -altura, na implantação z = -norte. Tudo em metros; só o gancho extra desenha em milímetros.
   Implantação: lê implantacao-folha.json (escrito por implantacao-folha.py a partir do estudo do terreno). Corte e alçados: só a geometria
   mestre (docs/geometria.js); nada se desenha que não esteja medido no projeto (portas interiores e elevador sem altura: não se desenham). */
'use strict';
const fs = require('fs'), path = require('path');

module.exports = ({ G, num, ret, pol, lin, cir, R, nota }) => {
  const D = G.dados, N = D.niveis, L = D.interior, P = D.pilaretes, MA = D.malha, PE = D.piso0;
  const n3 = v => String(Math.round(v * 1000) / 1000 + 0);
  /* Retângulo e polígono dados em alturas (y para cima): passam a z = -y */
  const alt = (h0, h1, y0, y1) => ret(R(h0, h1, -y1, -y0));
  const polA = p => pol(p.map(q => [q[0], -q[1]]));
  const linA = (...p) => lin(...p.map(q => [q[0], -q[1]]));
  const g = (cl, d) => d ? `<path class="vp-${cl}" d="${d}"/>` : '';
  const cotaA = (a, b) => ({ a: [a[0], -a[1]], b: [b[0], -b[1]], t: num(Math.hypot(b[0] - a[0], b[1] - a[1])) });
  /* Marca de nível: traço curto, triângulo aberto e o valor, em milímetros na folha */
  const niveis = (h, lista, lado = 1) => ({ X, Z, T, f2 }) => lista.map(y => {
    const x = X(h), yy = Z(-y), k = 1.3;
    /* a cota do terreno, colada à do piso 0, escreve-se por baixo do traço */
    const baixo = y === Math.min(...lista) && lista.some(v => v !== y && Math.abs(v - y) < 1);
    return `<path d="M${f2(x - 4 * lado)} ${f2(yy)}h${f2(5 * lado)}M${f2(x)} ${f2(yy)}l${f2(-k * .8)} ${f2(-k)}h${f2(k * 1.6)}Z" fill="none" stroke="#141414" stroke-width=".15"/>` +
      `<text x="${f2(x - 1.4 * lado)}" y="${f2(baixo ? yy + 3.6 : yy - 2)}" font-size="2.5" style="text-anchor:${lado > 0 ? 'end' : 'start'}">${num(y)}</text>`;
  }).join('');

  /* ---------- 05 Implantação ---------- */
  function implantacao() {
    const J = JSON.parse(fs.readFileSync(path.join(__dirname, 'implantacao-folha.json'), 'utf8'));
    const pN = p => [p[0], -p[1]], polN = p => pol(p.map(pN)), linN = p => lin(...p.map(pN));
    const [x0, y0, x1, y1] = J.janela;
    let s = `<defs><pattern id="trama-verde" patternUnits="userSpaceOnUse" width=".9" height=".9" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".9" stroke="#c9d5bd" stroke-width=".07"/></pattern></defs>`;
    s += g('verde', J.verde.map(polN).join('')) + g('casa', J.casas.map(polN).join('')) + g('nivel', J.niveis.map(l => linN(l.p)).join(''));
    s += g('berma', J.ruas.map(linN).join('')) + g('arvore', J.arvores.map(a => cir(a[0], -a[1], a[2])).join(''));
    s += g('verde-borda', J.verde_borda.map(linN).join('')) + g('berma', J.via.concat(J.passeio).map(linN).join(''));
    s += g('lugar', J.lugares_frente.concat(J.lugares_tras).map(polN).join(''));
    s += g('linha-at', J.at.map(linN).join('')) + g('linha-mt', J.mt.map(linN).join(''));
    s += g('terreno', polN(J.terreno)) + g('bloco', J.blocos.map(polN).join(''));
    /* a entrada de cada bloco, do lado da rua: triângulo laranja a apontar para a fachada */
    s += g('entrada', J.entradas.map(e => { const m = e.p, u = e.u, w = e.w, q = (a, b) => [m[0] + u[0] * a + w[0] * b, m[1] + u[1] * a + w[1] * b]; return polN([q(-.75, -1.4), q(.75, -1.4), q(0, 0)]); }).join(''));
    const rb = -Math.atan2(J.bloco.ub[1], J.bloco.ub[0]) * 180 / Math.PI;
    const r = (x, y, l, k, o) => Object.assign(nota(x, -y, 0, 0, l, k), o || {});
    const rotulos = [
      r(J.bloco.rotulos[0][0], J.bloco.rotulos[0][1], [['Bloco 1', 600], ['16 casas', 400]], 'nota', { r: rb, cor: '#fff', s: 2.6 }),
      r(J.bloco.rotulos[1][0], J.bloco.rotulos[1][1], [['Bloco 2', 600], ['16 casas', 400]], 'nota', { r: rb, cor: '#fff', s: 2.6 }),
      r(-46.2, -6, 'Rua Quinta dos Pereiras', 'ctx', { r: -86 }), r(36, 10, 'Zona verde', 'ctx'),
      r(-10, 31, [['Terreno', 600], [`2 158 m²`, 400]], 'nota', { anc: 'start' }),
      r(-56, -28, [['17 lugares', 600], ['à face da rua', 400]], 'nota', { anc: 'end' }),
      r(27, -33, [['30 lugares', 600], ['dentro do terreno', 400]], 'nota', { anc: 'start' }),
      r(-8, -47.6, 'Entrada de carros', 'ctx', { anc: 'end' }),
      r(6.6, -58.5, 'Alta tensão', 'ctx'), r(-50, -23.8, 'Média tensão', 'ctx', { anc: 'end' })
    ];
    const chamadas = [[[-10.6, 29.4], [-8, 14.1]], [[-55.2, -27.6], [-41.6, -26.4]], [[26.2, -32.2], [-.6, -27.2]], [[-26.8, -47.2], [-35.6, -43.8]]];
    const extra = ({ X, Z, f2 }) => chamadas.map(([a, b]) => `<path d="M${f2(X(a[0]))} ${f2(Z(-a[1]))}L${f2(X(b[0]))} ${f2(Z(-b[1]))}" fill="none" stroke="#141414" stroke-width=".15"/><circle cx="${f2(X(b[0]))}" cy="${f2(Z(-b[1]))}" r=".5" fill="#141414"/>`).join('') +
      /* norte, no canto livre em baixo à direita */
      (() => { const x = X(43), y = Z(52); return `<path d="M${f2(x)} ${f2(y + 7)}V${f2(y - 5)}M${f2(x - 1.8)} ${f2(y - 1.6)}L${f2(x)} ${f2(y - 5.6)}L${f2(x + 1.8)} ${f2(y - 1.6)}" fill="none" stroke="#141414" stroke-width=".2"/><text x="${f2(x)}" y="${f2(y - 8)}" font-size="2.6" font-weight="600" letter-spacing=".3">N</text>`; })();
    const leg = [
      ['<rect width="9" height="4" fill="#141414"/>', 'Blocos propostos'],
      ['<path d="M.2 2H8.8" stroke="#cd500e" stroke-width=".5" stroke-dasharray="1.6 .8"/>', 'Limite do terreno'],
      ['<rect x=".2" y=".2" width="8.6" height="3.6" fill="#f6dccd" stroke="#cd500e" stroke-width=".15"/>', 'Lugares de estacionamento'],
      ['<rect x=".2" y=".2" width="8.6" height="3.6" fill="url(#trama-legenda)" stroke="#b9c8ab" stroke-width=".15"/><defs><pattern id="trama-legenda" patternUnits="userSpaceOnUse" width=".9" height=".9" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".9" stroke="#c9d5bd" stroke-width=".18"/></pattern></defs>', 'Zona verde'],
      ['<rect width="9" height="4" fill="#e9e7e2"/>', 'Edifícios vizinhos'],
      ['<path d="M.2 2H8.8" stroke="#8a8780" stroke-width=".3" stroke-dasharray="1.2 .8"/>', 'Linhas elétricas'],
      ['<path d="M3 .3L6.4 2L3 3.7Z" fill="#cd500e"/>', 'Entrada de cada bloco']
    ];
    return { id: 'implantacao', n: '05', titulo: 'Implantação', resumo: 'Dois blocos no terreno da Rua Quinta dos Pereiras.', desenho: 'Planta de implantação', escala: 500,
      caixa: [x0, -y1, x1, -y0], svg: s, rotulos, cotas: [], regua: { passo: 10, segmentos: 5 }, legenda: leg, extra,
      quadro: { titulo: 'O terreno e os blocos', linhas: [['Área do terreno', `2 158`], ['Blocos de 19,6 x 17,6 m', '2', ''], ['Casas', '32', ''], ['Lugares à face da rua', '17', ''], ['Lugares dentro do terreno', '30', '']], total: ['Lugares', '47', ''] },
      notas: ['Estudo preliminar. Limites, cotas e lugares a confirmar no levantamento topográfico.', 'Os blocos repetem o edifício das folhas 01 a 04, lado a lado, com a entrada virada à rua.',
        'Linhas elétricas de alta e média tensão a tracejado, a confirmar com o operador.'] };
  }

  /* ---------- 06 Corte transversal pelo elevador ---------- */
  function corte() {
    /* Plano x = -4,1, pela caixa do elevador e pelas portas de sacada; vê-se para +x. z para a direita: a frente fica à direita */
    const E = D.nucleo.elevador, zi = R(0, 0, E.int[0][1], E.int[2][1]).z, ze = R(0, 0, E.ext[0][1], E.ext[2][1]).z, Zp = D.pegada.z;
    const c = { estrutura: '', leve: '', caixilho: '', rede: '', poste: '', exterior: '', fino: '', terra: '' };
    c.estrutura += alt(-Zp, Zp, G.baseLaje(0), 0);
    for (let n = 1; n <= 3; n++) c.estrutura += alt(-Zp, ze[0], G.baseLaje(n), G.pavimento(n)) + alt(ze[1], Zp, G.baseLaje(n), G.pavimento(n));
    c.estrutura += alt(-Zp, Zp, N.cobBase, N.cobTopo) + alt(ze[0], zi[0], 0, N.cobBase) + alt(zi[1], ze[1], 0, N.cobBase);
    const cal = D.cobertura.caleiras[0];
    c.exterior += polA([[-cal[1], N.cobTopo], [cal[1], N.cobTopo], [cal[1], N.caleira], [cal[0], N.caleira], [0, N.cumeeira], [-cal[0], N.caleira], [-cal[1], N.caleira]]);
    for (let n = 0; n <= 3; n++) {
      const B = G.pavimento(n);
      [1, -1].forEach(s => {
        const zf = s > 0 ? [L.faceInt, L.z] : [-L.z, -L.faceInt];
        c.leve += alt(zf[0], zf[1], B + D.verga, B + N.sobLaje);                                  /* a verga sobre a porta de sacada */
        const zc = s > 0 ? [L.z - .075, L.z - .015] : [-L.z + .015, -L.z + .075];
        c.caixilho += alt(zc[0], zc[1], B, B + D.verga);
        const zm = s > 0 ? [MA.z - MA.e, MA.z] : [-MA.z, -MA.z + MA.e];
        c.rede += alt(zm[0], zm[1], B + MA.banda[0], B + MA.banda[1]);
        c.fino += linA([s * ze[1], B + N.teto], [s * L.faceInt, B + N.teto]);                     /* teto falso */
      });
    }
    [1, -1].forEach(s => {
      const zm = s > 0 ? [MA.z - MA.e, MA.z] : [-MA.z, -MA.z + MA.e], h = P.seccao / 2;
      c.rede += alt(zm[0], zm[1], MA.cobertura[0], MA.cobertura[1]);
      c.poste += alt(s * P.z - h, s * P.z + h, P.base, P.topo);
    });
    const pat = R(PE.patamar.p[0][0], PE.patamar.p[2][0], PE.patamar.p[0][1], PE.patamar.p[2][1]), deg = R(PE.degrau.p[0][0], PE.degrau.p[2][0], PE.degrau.p[0][1], PE.degrau.p[2][1]);
    c.exterior += alt(pat.z[0], pat.z[1], N.terreno, PE.patamar.y);
    c.fino += linA([deg.z[0], PE.degrau.y], [deg.z[1], PE.degrau.y]);
    c.terra += linA([-11.4, N.terreno], [12.4, N.terreno]);
    const svg = g('terra', c.terra) + g('exterior', c.exterior) + g('fino', c.fino) + g('leve', c.leve) + g('estrutura', c.estrutura) + g('caixilho', c.caixilho) + g('rede', c.rede) + g('poste', c.poste);
    const B1 = G.pavimento(1), B2 = G.pavimento(2), zs = (ze[1] + L.faceInt) / 2;
    const rotulos = [nota(0, -(B1 + 1.45), 0, 0, 'Elevador'), nota(zs, -(B1 + 1.45), 0, 0, 'Sala e cozinha'), nota(-zs, -(B2 + 1.45), 0, 0, 'Sala e cozinha'),
      nota((L.z + Zp) / 2, -(B1 + 1.45), 0, 0, 'Varanda'), nota(-4.4, 2.3, 0, 0, 'Tardoz', 'lado'), nota(4.4, 2.3, 0, 0, 'Frente, lado da entrada', 'lado'), nota(0, -14.5, 0, 0, 'Cobertura')];
    const cotas = [cotaA([-Zp, -1.3], [Zp, -1.3]), cotaA([11.0, B1], [11.0, B1 + N.teto]), cotaA([12.0, B1], [12.0, B2])];
    const leg = [
      ['<rect width="9" height="4" fill="#141414"/>', 'Betão pré-fabricado'],
      ['<rect x=".1" y=".1" width="8.8" height="3.8" fill="#8e8a84" stroke="#141414" stroke-width=".2"/>', 'Fachada'],
      ['<rect y="1.7" width="9" height=".45" fill="#8e8a84"/><rect x="1.4" y="1.15" width=".8" height=".8" fill="#141414"/><rect x="6.8" y="1.15" width=".8" height=".8" fill="#141414"/>', 'Rede e postes de alumínio'],
      ['<rect x=".2" y=".2" width="8.6" height="3.6" fill="#fff" stroke="#141414" stroke-width=".18"/>', 'Caixilhos'],
      ['<rect x=".2" y=".2" width="8.6" height="3.6" fill="#d8d5cf" stroke="#4c4b4b" stroke-width=".13"/>', 'Cobertura e acessos exteriores']
    ];
    return { id: 'corte', n: '06', titulo: 'Corte transversal', resumo: 'Pelo elevador: piso 0, três pisos, varandas e cobertura.', desenho: 'Corte transversal pelo elevador', escala: 100,
      caixa: [-11.6, -14.8, 12.6, 2.6], svg, rotulos, cotas, legenda: leg, extra: niveis(-10.1, [N.terreno, 0, G.pavimento(1), G.pavimento(2), G.pavimento(3), N.cobTopo, N.topo]),
      quadro: { titulo: 'Níveis', linhas: [['Terreno', num(N.terreno), 'm'], ['Piso 0', num(0), 'm'], ['Piso 1', num(G.pavimento(1)), 'm'], ['Piso 2', num(G.pavimento(2)), 'm'], ['Piso 3', num(G.pavimento(3)), 'm'], ['Laje de cobertura', num(N.cobTopo), 'm'], ['Topo da rede', num(N.topo), 'm']] },
      notas: [`Pé-direito de ${num(N.teto)} m sob o teto falso, ${num(N.sobLaje)} m até à laje. Lajes com ${num(N.laje)} m.`,
        `Rede de ${num(MA.banda[1] - MA.banda[0])} m por piso, desde o fundo da laje. Na cobertura a rede é a própria platibanda, sem guarda acima.`,
        'Postes de 65 x 65 mm, contínuos do chão à cobertura.'] };
  }

  /* ---------- 07 Alçados: principal e lateral ---------- */
  function alcados() {
    const OFF = 25.2, Xe = D.empenas.x, Zp = D.pegada.z, c = { terra: '', contorno: '', painel: '', junta: '', malha: '', vidro: '', fino: '', estrutura: '', poste: '', exterior: '', entrada: '' };
    const topo = N.topo, base = G.baseLaje(0);
    /* Alçado principal, visto da frente: x para a direita */
    c.terra += linA([-11.6, N.terreno], [11.6, N.terreno]) + linA([OFF - 10.6, N.terreno], [OFF + 10.6, N.terreno]);
    c.contorno += alt(-Xe[1], Xe[1], base, topo);
    c.painel += alt(-Xe[1], -Xe[0], base, topo) + alt(Xe[0], Xe[1], base, topo);
    for (let n = 0; n <= 3; n++) {
      const B = G.pavimento(n), vaos = n === 0 ? D.vaos.filter(v => v[1] < D.central.x[0]).concat(PE.fracaoFrenteDireita.vaos, [PE.porta.x]) : D.vaos;
      vaos.forEach(v => { c.vidro += alt(v[0], v[1], B, B + D.verga); c.fino += linA([(v[0] + v[1]) / 2, B], [(v[0] + v[1]) / 2, B + D.verga]); });
      /* a parede central pré-fabricada aparece entre as varandas, acima da rede */
      c.painel += alt(D.central.x[0], D.central.x[1], n ? B + MA.banda[1] : B, B + N.sobLaje);
      if (n === 0) c.estrutura += alt(MA.piso0SemMalha[0], MA.piso0SemMalha[1], base, 0);
      const ext = n === 0 ? [[MA.extensoes[0][0], MA.extensoes[0][1]], [MA.piso0SemMalha[1], MA.extensoes[1][1]]] : MA.extensoes;
      ext.forEach(x => { c.malha += alt(x[0], x[1], B + MA.banda[0], B + MA.banda[1]); });
    }
    c.malha += alt(-L.x, L.x, MA.cobertura[0], MA.cobertura[1]) + alt(PE.malhaLateral.x[0], PE.malhaLateral.x[1], 0, MA.banda[1]);
    const h = P.seccao / 2;
    P.x.forEach(x => { c.poste += alt(x - h, x + h, PE.postesInterrompidos.includes(x) ? G.pavimento(1) + MA.banda[0] : P.base, P.topo); });
    const pat = R(PE.patamar.p[0][0], PE.patamar.p[2][0], PE.patamar.p[0][1], PE.patamar.p[2][1]), deg = R(PE.degrau.p[0][0], PE.degrau.p[2][0], PE.degrau.p[0][1], PE.degrau.p[2][1]), rp = R(PE.rampa.p[0][0], PE.rampa.p[2][0], PE.rampa.p[0][1], PE.rampa.p[2][1]);
    c.exterior += alt(pat.x[0], pat.x[1], N.terreno, PE.patamar.y) + alt(deg.x[0], deg.x[1], N.terreno, PE.degrau.y) + polA([[rp.x[0], PE.rampa.y[0]], [rp.x[1], PE.rampa.y[1]], [rp.x[0], PE.rampa.y[1]]]);
    const xe = (PE.porta.x[0] + PE.porta.x[1]) / 2;
    c.entrada += polA([[xe, N.terreno - .5], [xe - .3, N.terreno - 1.0], [xe + .3, N.terreno - 1.0]]);
    /* Alçado lateral, visto da direita: a frente fica à esquerda (h = OFF - z) */
    const hz = z => OFF - z;
    c.contorno += alt(hz(Zp), hz(-Zp), base, topo);
    c.painel += alt(hz(Zp), hz(-Zp), base, topo);
    D.empenas.juntas.slice(1, -1).forEach(z => { c.junta += linA([hz(z), base], [hz(z), topo]); });
    [1, -1].forEach(s => {
      c.poste += alt(hz(s * (P.z + h)), hz(s * (P.z - h)), P.base, P.topo);
      const zm = s > 0 ? [MA.z - MA.e, MA.z] : [-MA.z, -MA.z + MA.e];
      for (let n = 0; n <= 3; n++) c.malha += alt(hz(zm[1]), hz(zm[0]), G.pavimento(n) + MA.banda[0], G.pavimento(n) + MA.banda[1]);
      c.malha += alt(hz(zm[1]), hz(zm[0]), MA.cobertura[0], MA.cobertura[1]);
    });
    c.exterior += alt(hz(rp.z[1]), hz(Zp), N.terreno, PE.patamar.y);
    const svg = g('terra', c.terra) + g('contorno', c.contorno) + g('estrutura', c.estrutura) + g('vidro', c.vidro) + g('fino', c.fino) + g('painel', c.painel) + g('junta', c.junta) + g('malha', c.malha) + g('exterior', c.exterior) + g('poste', c.poste) + g('entrada', c.entrada);
    const rotulos = [nota(0, 3.4, 0, 0, 'Alçado principal', 'lado'), nota(OFF, 3.4, 0, 0, 'Alçado lateral', 'lado'), nota(3.7, 1.0, 0, 0, 'Rampa, sobe 5,7 %'),
      nota(hz(Zp - 1.2), -14.6, 0, 0, 'Frente', 'mini'), nota(hz(-Zp + 1.2), -14.6, 0, 0, 'Tardoz', 'mini')];
    const cotas = [cotaA([-Xe[1], -2.3], [Xe[1], -2.3]), cotaA([hz(Zp), -2.3], [hz(-Zp), -2.3])];
    const leg = [
      ['<rect width="9" height="4" fill="#8e8a84"/><path d="M4.5 0V4" stroke="#fff" stroke-width=".25"/>', 'Painéis pré-fabricados, com junta'],
      ['<rect width="9" height="4" fill="#d8d5cf"/>', 'Rede de alumínio'],
      ['<rect x="4.2" width=".6" height="4" fill="#141414"/>', 'Postes de alumínio'],
      ['<rect x=".2" y=".2" width="8.6" height="3.6" fill="#f1efeb" stroke="#141414" stroke-width=".18"/>', 'Caixilhos'],
      ['<path d="M3 .3L6.4 2L3 3.7Z" fill="#cd500e"/>', 'Entrada do edifício']
    ];
    return { id: 'alcados', n: '07', titulo: 'Alçados', resumo: 'Alçado principal, com a entrada, e alçado lateral.', desenho: 'Alçado principal e alçado lateral', escala: 150,
      caixa: [-12.6, -15.6, OFF + 10.6, 4.2], svg, rotulos, cotas, regua: { passo: 2, segmentos: 5 }, legenda: leg, extra: niveis(-10.9, [0, N.topo]),
      quadro: { titulo: 'Medidas', linhas: [['Comprimento', num(2 * Xe[1]), 'm'], ['Profundidade', num(2 * Zp), 'm'], ['Topo dos painéis e da rede', num(N.topo), 'm'], ['Vãos, altura', num(D.verga), 'm'], ['Postes', '65 x 65', 'mm'], ['Painéis por empena', String(D.empenas.juntas.length - 1), '']] },
      notas: ['Empenas cegas: sete painéis pré-fabricados de altura total por lado, com juntas verticais.', 'Rede de 1,50 m por piso e na cobertura, onde é a platibanda.',
        'Postes contínuos do chão à cobertura; em frente ao átrio arrancam sob a rede do piso 1.'] };
  }

  return [implantacao(), corte(), alcados()];
};
