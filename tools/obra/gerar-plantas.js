#!/usr/bin/env node
/* Desenha as plantas do edifício a partir da geometria mestre e escreve:

     docs/obra-pombal-7f3k/plantas/plantas-dados.js        os desenhos que o visor da página mostra (visor.js)
   A pasta sai de POLI_PAGINA (por defeito docs/obra-pombal-7f3k). Com POLI_GENERICO=1 (apresentação genérica) o cartucho não tem
   o local e o PDF não tem a folha de implantação; o resultado para Pombal não muda.
     docs/obra-pombal-7f3k/plantas/PoliLiving-plantas.pdf  as sete folhas em A3 ao baixo (só com --pdf): as quatro plantas e, só no PDF,
                                                           a implantação, o corte transversal e os alçados (folhas-obra.js)

     node tools/obra/gerar-plantas.js [--pdf] [--folhas <pasta>] [--verificar]

   --pdf precisa do Playwright (NODE_PATH) para imprimir; o resto não precisa de nada além do Node.
   --folhas guarda a página HTML das sete folhas numa pasta, para se ver no navegador.
   --verificar não escreve: sai com erro se plantas-dados.js ou o PDF estiverem desatualizados. O PDF leva no fim uma linha com a
   assinatura das folhas de onde saiu, que os leitores ignoram: não é preciso imprimir outra vez para saber se está em dia.
   Os textos da página (gerar-pagina.js) saem de plantas-dados.js: correr esse gerador a seguir a este.

   Fontes: docs/geometria.js (paredes, divisões, vãos, varandas, mobiliário e áreas) e handoff/v2/geometria/geometria-mestre.json
   (dobradiça e sentido de cada porta). Nada se desenha que não esteja medido no projeto. O norte não está: não se desenha. */
'use strict';
const fs = require('fs'), path = require('path'), cripto = require('crypto');
const RAIZ = path.join(__dirname, '../..'), DOCS = path.join(RAIZ, 'docs'), SAIDA = path.join(process.env.POLI_PAGINA || path.join(DOCS, 'obra-pombal-7f3k'), 'plantas');
/* Apresentação genérica (POLI_GENERICO=1): sem o local no cartucho e sem a folha de implantação, que é do terreno de Pombal */
const GENERICO = process.env.POLI_GENERICO === '1';
const G = new Function(fs.readFileSync(path.join(DOCS, 'geometria.js'), 'utf8') + ';return POLI_GEO;')();
const M = JSON.parse(fs.readFileSync(path.join(RAIZ, 'handoff/v2/geometria/geometria-mestre.json'), 'utf8'));
const D = G.dados, L = D.interior, FP0 = D.piso0.fracaoFrenteDireita;
const opcao = n => process.argv.includes(n), valor = n => { const i = process.argv.indexOf(n); return i < 0 ? null : process.argv[i + 1]; };

/* ---------- Medidas e caminhos ---------- */
const n3 = v => String(Math.round(v * 1000) / 1000 + 0);
const ord = (a, b) => a < b ? [a, b] : [b, a];
const R = (x0, x1, z0, z1) => ({ x: ord(x0, x1), z: ord(z0, z1) });
const cai = p => R(Math.min(...p.map(q => q[0])), Math.max(...p.map(q => q[0])), Math.min(...p.map(q => q[1])), Math.max(...p.map(q => q[1])));
const ret = r => `M${n3(r.x[0])} ${n3(r.z[0])}H${n3(r.x[1])}V${n3(r.z[1])}H${n3(r.x[0])}Z`;
const pol = p => 'M' + p.map(q => n3(q[0]) + ' ' + n3(q[1])).join('L') + 'Z';
const lin = (...p) => 'M' + p.map(q => n3(q[0]) + ' ' + n3(q[1])).join('L');
const cir = (x, z, r) => `M${n3(x - r)} ${n3(z)}a${n3(r)} ${n3(r)} 0 1 0 ${n3(2 * r)} 0a${n3(r)} ${n3(r)} 0 1 0 ${n3(-2 * r)} 0Z`;
const area = p => Math.abs(p.reduce((s, q, i) => { const r = p[(i + 1) % p.length]; return s + q[0] * r[1] - r[0] * q[1]; }, 0)) / 2;
/* Número à portuguesa: 14,14. O acerto evita que 1,155 desça para 1,15 */
const NB = '\u00a0';
const num = (v, c = 2) => (Math.round(v * 10 ** c + 1e-6) / 10 ** c).toFixed(c).replace('.', ',');

/* Contorno único de um conjunto de retângulos, menos outros: as paredes ficam cheias, sem linhas nas emendas */
function uniao(mais, menos = []) {
  const eixo = k => [...new Set([].concat(...mais.concat(menos).map(r => r[k])).map(v => Math.round(v * 1e4) / 1e4))].sort((a, b) => a - b);
  const X = eixo('x'), Z = eixo('z'), em = (l, x, z) => l.some(r => x > r.x[0] && x < r.x[1] && z > r.z[0] && z < r.z[1]);
  const c = X.slice(1).map((x, i) => Z.slice(1).map((z, j) => em(mais, (x + X[i]) / 2, (z + Z[j]) / 2) && !em(menos, (x + X[i]) / 2, (z + Z[j]) / 2)));
  const cheio = (i, j) => !!(c[i] && c[i][j]), sai = new Map(), por = (a, b) => { const k = a.join(); if (!sai.has(k)) sai.set(k, []); sai.get(k).push(b); };
  for (let i = 0; i < X.length - 1; i++) for (let j = 0; j < Z.length - 1; j++) if (cheio(i, j)) {
    if (!cheio(i, j - 1)) por([i, j], [i + 1, j]);
    if (!cheio(i + 1, j)) por([i + 1, j], [i + 1, j + 1]);
    if (!cheio(i, j + 1)) por([i + 1, j + 1], [i, j + 1]);
    if (!cheio(i - 1, j)) por([i, j + 1], [i, j]);
  }
  let d = '';
  for (const [k0] of sai) while (sai.get(k0).length) {
    const v = [k0.split(',').map(Number)];
    for (let b = sai.get(k0).pop(); b.join() !== k0; b = sai.get(b.join()).pop()) v.push(b);
    const p = v.filter((q, i) => { const a = v[(i + v.length - 1) % v.length], s = v[(i + 1) % v.length]; return !((a[0] === q[0] && q[0] === s[0]) || (a[1] === q[1] && q[1] === s[1])); });
    d += pol(p.map(q => [X[q[0]], Z[q[1]]]));
  }
  return d;
}

/* ---------- As casas de um piso ---------- */
const POSICAO = { tras: 'tardoz', frente: 'frente' };
function casas(n) {
  return G.fracoes(n).map(f => {
    const dir = !!f.piso0, tipo = dir ? f.tipoDesenhado : f.tipo;
    const sx = f.contorno[0][0] + f.contorno[2][0] < 0 ? -1 : 1, sz = f.lado === 'frente' ? 1 : -1;
    const lugar = POSICAO[f.lado] + (n === 0 && f.lado === 'frente' ? (dir ? ', à direita' : ', à esquerda') : '');
    return { f, id: f.id, dir, tipo, sx, sz, lugar, area: Math.round(D.areas[tipo].cliente), nome: `${tipo}, ${lugar}, ${Math.round(D.areas[tipo].cliente)} m²`,
      moveis: dir ? FP0.moveisDerivados : f.moveis };
  });
}

/* ---------- Duche: o nicho fica aberto para a casa de banho, com a base ao nível do chão ---------- */
function humidos(c) {
  const [nicho, corete] = c.f.tecnicos.map(cai), s = c.sx, z = nicho.z, xi = 7.815;
  return { nicho: R(s * 7.015, s * xi, z[0], z[1]), corete, volta: R(s * 7, s * xi, c.sz * 0.105, c.sz * 1.3) };
}

/* ---------- Portas ---------- */
/* A folha aberta a 90 graus e o arco. d: dobradiça, u: da dobradiça para o batente, v: para onde abre */
function porta(d, u, v, l) {
  const e = 0.04, a = [d[0] + v[0] * l, d[1] + v[1] * l], b = [d[0] + u[0] * l, d[1] + u[1] * l], q = [d[0] + u[0] * e, d[1] + u[1] * e];
  return { folha: pol([d, a, [a[0] + u[0] * e, a[1] + u[1] * e], q]), arco: `M${n3(a[0])} ${n3(a[1])}A${n3(l)} ${n3(l)} 0 0 ${u[0] * v[1] - u[1] * v[0] > 0 ? 0 : 1} ${n3(b[0])} ${n3(b[1])}` };
}
const rumo = t => ({ '-x': [-1, 0], '+x': [1, 0], '-z': [0, -1], '+z': [0, 1] })[t.slice(0, 2)];
function portaMestre(p) {
  const v = rumo(p.abre_para), h = p.dobradica, c = p.centro, u = v[0] ? [0, Math.sign(c[1] - h[1])] : [Math.sign(c[0] - h[0]), 0];
  return porta(h, u, v, p.largura_livre);
}
function portas(n) {
  const out = [], tipo = M.fracoes.piso_tipo.fracoes, por = (casa, p) => out.push(Object.assign({ casa }, p));
  casas(n).forEach(c => {
    const de = c.dir ? 'T1-frente' : c.id;
    tipo.find(f => f.id === de).portas_interiores.forEach(p => por(c.id, portaMestre(!c.dir ? p :
      /* a casa da direita do piso 0 é o T1 da frente em espelho */
      { ...p, dobradica: [-p.dobradica[0], p.dobradica[1]], centro: [-p.centro[0], p.centro[1]], abre_para: p.abre_para.replace(/^[+-]x/, t => t === '+x' ? '-x' : '+x') })));
    por(c.id, portaMestre(c.dir ? M.piso0.fracao_frente_direita.porta_entrada : M.nucleo.portas_fracoes.find(p => p.fracao === c.id)));
  });
  const pe = M.nucleo.escada.porta;
  por('', portaMestre({ ...pe, centro: [0, (pe.z0 + pe.z1) / 2] }));
  return out;
}

/* ---------- Mobiliário ---------- */
/* Peças do projeto: cozinha, armário de entrada, lavatório, sanita e o círculo de rotação */
function fixos(c) {
  const o = { peca: '', vazio: '', rotacao: '' }, q = c.moveis.map(m => ({ n: m.n, r: m.p && cai(m.p), c: m.c, raio: m.r }));
  const de = re => q.filter(m => re.test(m.n));
  const b = de(/^(máquina|lava-loiça|bancada$|placa)/).map(m => m.r);
  const banca = R(Math.min(...b.map(r => r.x[0])), Math.max(...b.map(r => r.x[1])), Math.min(...b.map(r => r.z[0])), Math.max(...b.map(r => r.z[1])));
  o.peca += ret(banca);
  G.mobiliario(c.dir ? 0 : 1, { fracao: c.id, indicativos: false }).forEach(m => {
    if (/cuba$/.test(m.id)) o.peca += ret(m);
    if (/cozinha-placa$/.test(m.id)) {
      o.peca += ret(m);
      [[0.27, 0.26], [0.73, 0.26], [0.27, 0.74], [0.73, 0.74]].forEach(([i, j], k) => { o.peca += cir(m.x[0] + i * (m.x[1] - m.x[0]), m.z[0] + j * (m.z[1] - m.z[0]), k % 3 ? 0.075 : 0.1); });
    }
  });
  /* Os lugares da máquina de lavar e do frigorífico ficam a tracejado: são espaço livre */
  de(/^(máquina|frigorífico)/).forEach(m => { const d = 0.04; o.vazio += ret(R(m.r.x[0] + d, m.r.x[1] - d, m.r.z[0] + d, m.r.z[1] - d)); });
  de(/^armário/).forEach(m => { o.peca += ret(m.r); });
  de(/^bancada de/).forEach(m => { o.peca += ret(m.r); });
  de(/^lavatório/).forEach(m => { o.peca += cir(m.c[0], m.c[1], m.raio) + cir(m.c[0], m.c[1], 0.02); });
  de(/^sanita/).forEach(m => {
    const r = m.r, x = (r.x[0] + r.x[1]) / 2, w = (r.x[1] - r.x[0]) / 2, s = c.sz, z0 = s > 0 ? r.z[0] : r.z[1], z1 = s > 0 ? r.z[1] : r.z[0], zt = z0 + s * 0.15;
    o.peca += ret(R(r.x[0], r.x[1], z0, zt)) + `M${n3(x - w * 0.82)} ${n3(zt)}V${n3(z1 - s * w * 0.82)}A${n3(w * 0.82)} ${n3(w * 0.82)} 0 0 ${s > 0 ? 0 : 1} ${n3(x + w * 0.82)} ${n3(z1 - s * w * 0.82)}V${n3(zt)}`;
  });
  de(/^círculo/).forEach(m => { o.rotacao += cir(m.c[0], m.c[1], m.raio); });
  return o;
}
/* Mobiliário indicativo, em duas camadas: a de cima tapa a de baixo (o tampo da mesa tapa as cadeiras) */
function indicativo(c) {
  const o = ['', ''];
  G.mobiliario(c.dir ? 0 : 1, { fracao: c.id }).filter(m => m.indicativo).forEach(m => {
    const k = m.id.replace(/^.*?-p\d-/, '');
    if (/^sala-planta-1$/.test(k)) o[0] += cir((m.x[0] + m.x[1]) / 2, (m.z[0] + m.z[1]) / 2, 0.21) + cir((m.x[0] + m.x[1]) / 2, (m.z[0] + m.z[1]) / 2, 0.12);
    else if (/roupeiro$/.test(k)) {
      /* o varão a meio, como nas plantas correntes */
      const z = (m.z[0] + m.z[1]) / 2;
      o[0] += ret(m) + lin([m.x[0] + 0.06, z], [m.x[1] - 0.06, z]);
    }
    else if (/(cabeceira$|estrado|movel-tv|televisao|tapete|sofa|cadeira.*(assento|costas)$|mesa-cabeceira)/.test(k)) o[0] += ret(m);
    else if (/(colcha$|almofada|mesa-baixa-tampo|jantar-tampo|secretaria-tampo|varanda-mesa-tampo)/.test(k)) o[1] += ret(m);
  });
  return o;
}

/* ---------- O desenho de um piso, ou só de uma casa desse piso ---------- */
function desenho(n, so) {
  const cs = casas(n).filter(c => !so || c.id === so), dentro = r => !so || recorte.some(q => r.x[1] > q.x[0] && r.x[0] < q.x[1] && r.z[1] > q.z[0] && r.z[0] < q.z[1]);
  const c0 = cs[0], nu = D.nucleo, pe = D.piso0, recorte = [];
  if (so) {
    /* A casa, com as paredes que a fecham: empena, parede central, parede do núcleo e metade de fora da parede comum */
    const xe = c0.sx * 9.8, xc = c0.sx < 0 ? -1.4 : -1.6, xn = c0.sx * 5.1;
    recorte.push(R(xe, xn, c0.sz * 8.9, -c0.sz * 0.105), R(xn, xc, c0.sz * 8.9, c0.sz * 1.2));
  }
  const cortar = r => !so ? [r] : recorte.map(q => ({ x: [Math.max(r.x[0], q.x[0]), Math.min(r.x[1], q.x[1])], z: [Math.max(r.z[0], q.z[0]), Math.min(r.z[1], q.z[1])] })).filter(q => q.x[1] - q.x[0] > 1e-4 && q.z[1] - q.z[0] > 1e-4);
  const cam = { chao: '', varanda: '', comum: '', fino: '', tracejado: '', estrutura: '', leve: '', caixilho: '', junta: '', rede: '', poste: '', porta: '', arco: '', exterior: '', acesso: '' };
  const estrutura = [], leve = [], vazar = [], vazarLeve = [];

  /* Chãos */
  cs.forEach(c => { cam.chao += pol(c.f.contorno); cam.varanda += ret(cai(c.f.varanda)); });
  /* Estrutura pré-fabricada: empenas, parede central e caixas do elevador e da escada */
  [-1, 1].forEach(s => estrutura.push(R(s * 9.6, s * 9.8, -8.8, 8.8)));
  D.central.trocos.forEach(t => estrutura.push(R(D.central.x[0], D.central.x[1], t[0], t[1])));
  const E = nu.elevador, S = nu.escada, caixa = (e, i) => { estrutura.push(cai(e)); vazar.push(cai(i)); };
  caixa(E.ext, E.int); caixa(S.ext, S.int);
  vazar.push(R(E.int[1][0], E.ext[1][0], E.porta[0], E.porta[1]), R(S.ext[0][0], S.int[0][0], S.porta[0], S.porta[1]));
  /* Paredes do patamar, com a porta de cada casa; no piso 0 a da frente abre para o átrio */
  nu.paredesPatamar.forEach(w => leve.push(R(w.x[0], w.x[1], w.z[0], w.z[1])));
  nu.portas.forEach(p => { if (!(n === 0 && p.fracao === 'T2-frente')) vazarLeve.push(R(p.x[0], p.x[1], p.z - 0.2, p.z + 0.2)); });
  if (n === 0) {
    vazarLeve.push(R(D.central.x[1], -0.1, 1.15, 1.45));
    leve.push(R(pe.paredeAtrio.x[0], pe.paredeAtrio.x[1], pe.paredeAtrio.z[0], pe.paredeAtrio.z[1]));
    const p = FP0.portaEntrada; vazarLeve.push(R(1.3, 1.7, p.c[1] - p.l / 2, p.c[1] + p.l / 2));
    /* Topo da parede da cozinha da casa da direita, atrás do armário de entrada (folha 2 do projeto) */
    leve.push(R(1.625, 3.255, 3.015, 3.115));
  }
  /* Fachadas da frente e do tardoz, com as portas de sacada */
  [1, -1].forEach(s => {
    leve.push(R(-9.6, 9.6, s * L.faceInt, s * L.z));
    const vaos = n === 0 && s > 0 ? D.vaos.filter(v => v[1] < -1.6).concat(FP0.vaos, [pe.porta.x]) : D.vaos;
    vaos.forEach(v => {
      const r = R(v[0], v[1], s * L.faceInt, s * L.z);
      vazarLeve.push(r);
      if (!dentro(r)) return;
      cam.fino += lin([v[0], s * L.faceInt], [v[1], s * L.faceInt]) + lin([v[0], s * L.z], [v[1], s * L.z]);
      const z0 = s * (L.z - 0.075), z1 = s * (L.z - 0.015), zm = s * (L.z - 0.045), a = 0.07;
      cam.caixilho += ret(R(v[0], v[0] + a, z0, z1)) + ret(R(v[1] - a, v[1], z0, z1)) + lin([v[0] + a, zm], [v[1] - a, zm]);
    });
  });
  /* Paredes interiores e o nicho do duche */
  casas(n).forEach(c => {
    c.f.paredes.filter(w => w.e > 0.05).forEach(w => { const g = G.parede(w); leve.push({ x: g.x, z: g.z }); });
    const h = humidos(c);
    leve.push(h.volta); vazarLeve.push(h.nicho, h.corete);
    if (so && dentro(h.nicho)) cam.fino += lin([h.corete.x[0], -c.sz * 0.105], [h.corete.x[1], -c.sz * 0.105]);
    if (dentro(h.nicho)) {
      /* O nicho desenha-se em U, aberto para a casa de banho: a base é ao nível do chão, sem soleira. Dentro dele, o resguardo de vidro
         (cliente, 27 dez 2026): painel fixo do lado da corete e porta de correr do lado da entrada, a sobreporem-se 6 cm, como no filme */
      const xb = c.sx * 7.815, xo = c.sx * 7.015, zz = h.nicho.z, zc = (h.corete.z[0] + h.corete.z[1]) / 2;
      cam.comum += lin([xb, zz[0]], [xo, zz[0]]) + lin([xo, zz[0]], [xo, zz[1]]) + lin([xo, zz[1]], [xb, zz[1]]);
      const [zf, zp] = Math.abs(zz[0] - zc) < Math.abs(zz[1] - zc) ? [zz[0], zz[1]] : [zz[1], zz[0]], d = Math.sign(zp - zf);
      cam.fino += lin([xb - c.sx * 0.045, zf + d * 0.028], [xb - c.sx * 0.045, zf + d * 0.52]) + lin([xb - c.sx * 0.015, zp - d * 0.027], [xb - c.sx * 0.015, zp - d * 0.54]);
    }
  });
  leve.push(R(-9.6, -5.3, -0.105, 0.105), R(5.3, 9.6, -0.105, 0.105));
  const junta = l => [].concat(...l.map(cortar)), fechado = estrutura.map(r => r);
  /* A estrutura passa por cima das outras paredes: tira-se a essas o que ela ocupa */
  cam.leve = uniao(junta(leve), vazarLeve.concat(fechado));
  cam.estrutura = uniao(junta(estrutura), vazar);
  /* Juntas verticais dos painéis das empenas */
  D.empenas.juntas.slice(1, -1).forEach(z => [-1, 1].forEach(s => { if (dentro(R(s * 9.6, s * 9.8, z - 0.01, z + 0.01))) cam.junta += lin([s * 9.6, z], [s * 9.8, z]); }));
  /* Bordo da varanda, rede e postes */
  [1, -1].forEach(s => {
    const zr = [D.malha.z - D.malha.e, D.malha.z].map(z => s * z);
    D.malha.extensoes.forEach(x => {
      const partes = n === 0 && s > 0 && x[0] < 0 && x[1] > 0 ? [[D.malha.piso0SemMalha[1], x[1]]] : [x];
      partes.forEach(q => cortar(R(q[0], q[1], zr[0], zr[1])).forEach(r => { cam.rede += ret(r); }));
      cortar(R(x[0], x[1], s * 8.79, s * 8.8)).forEach(r => { cam.fino += lin([r.x[0], s * 8.8], [r.x[1], s * 8.8]); });
    });
    D.pilaretes.x.forEach(x => {
      if (n === 0 && s > 0 && pe.postesInterrompidos.includes(x)) return;
      const h = D.pilaretes.seccao / 2, r = R(x - h, x + h, s * D.pilaretes.z - h, s * D.pilaretes.z + h);
      if (dentro(r) && (!so || (c0.sx < 0 ? x < -1.5 : x > -1.5))) cam.poste += ret(r);
    });
  });
  /* Portas */
  portas(n).filter(p => !so || p.casa === so).forEach(p => { cam.porta += p.folha; cam.arco += p.arco; });
  if (!so) {
    const P = cai(nu.patamar);
    cam.comum += n === 0 ? pol(pe.atrio) : ret(R(P.x[0], P.x[1], -1.4, 1.4));
    if (n === 0) cam.comum += ret(cai(pe.alpendre));
    cam.comum += ret(cai(E.int)) + ret(cai(S.int)) + ret(R(E.int[1][0], E.ext[1][0], E.porta[0], E.porta[1])) + ret(R(S.ext[0][0], S.int[0][0], S.porta[0], S.porta[1]));
    /* Elevador: poço cruzado e porta de duas folhas */
    const i = cai(E.int), w = E.ext[1][0];
    cam.fino += lin([i.x[0], i.z[0]], [i.x[1], i.z[1]]) + lin([i.x[1], i.z[0]], [i.x[0], i.z[1]]);
    cam.porta += ret(R(w - 0.07, w - 0.04, E.porta[0], 0.01)) + ret(R(w - 0.13, w - 0.1, -0.01, E.porta[1]));
    /* Escada: o lanço da frente sobe para a direita (folha 12). Acima do corte, no piso 0, vai a tracejado */
    const [t, f] = S.lancos.map(cai), passo = (f.x[1] - f.x[0]) / S.degraus, corte = f.x[0] + passo * 4.5, g = cai(S.guarda), zf = f.z[1] / 2 + 0.05, zt = -zf;
    for (let k = 0; k <= S.degraus; k++) {
      const x = f.x[0] + k * passo;
      cam[n === 0 && x > corte ? 'tracejado' : 'fino'] += lin([x, g.z[1]], [x, f.z[1]]);
      cam[n === 0 ? 'tracejado' : 'fino'] += lin([x, t.z[0]], [x, g.z[0]]);
    }
    cam.fino += ret(g);
    const q = corte, z0 = g.z[1], z1 = f.z[1], zm = (z0 + z1) / 2;
    [0, 0.09].forEach(d => { cam.porta += lin([q - 0.16 + d, z1], [q - 0.02 + d, zm + 0.1], [q - 0.12 + d, zm + 0.02], [q + 0.1 + d, zm - 0.06], [q + d, zm - 0.12], [q + 0.16 + d, z0]); });
    const seta = (x0, x1, z) => { cam.fino += cir(x0, z, 0.05) + lin([x0 + 0.05, z], [x1, z]); cam.acesso += pol([[x1 + 0.12, z], [x1 - 0.08, z - 0.08], [x1 - 0.08, z + 0.08]]); };
    seta(f.x[0] + 0.02, corte - 0.42, zf);
    if (n > 0) seta(t.x[0] + 0.02, t.x[1] - 0.14, zt);
  }
  if (n === 0 && !so) {
    const a = cai(pe.armarios), d = (a.z[1] - a.z[0]) / 4, l = pe.malhaLateral;
    cam.fino += ret(a);
    for (let k = 1; k < 4; k++) cam.fino += lin([a.x[0], a.z[0] + k * d], [a.x[1], a.z[0] + k * d]);
    cam.rede += ret(R(l.x[0], l.x[1], l.z[0], l.z[1]));
    /* Patamar, degrau e rampa. A seta da rampa aponta para cima, como nas escadas */
    cam.exterior += ret(cai(pe.patamar.p)) + ret(cai(pe.degrau.p)) + ret(cai(pe.rampa.p));
    const r = cai(pe.rampa.p), z = (r.z[0] + r.z[1]) / 2 + 0.3;
    cam.fino += lin([r.x[1] - 0.25, z], [r.x[0] + 0.45, z]);
    cam.acesso += pol([[r.x[0] + 0.25, z], [r.x[0] + 0.5, z - 0.1], [r.x[0] + 0.5, z + 0.1]]);
  }
  /* Peças fixas e mobiliário */
  const pecas = cs.map(c => ({ id: c.id, ...fixos(c), mob: indicativo(c) }));
  const g = (cl, d) => d ? `<path class="vp-${cl}" d="${d}"/>` : '';
  /* Primeiro os chãos, depois as peças, por fim o que o corte apanha */
  const baixo = g('exterior', cam.exterior) + g('chao', cam.chao) + g('varanda', cam.varanda) + g('comum', cam.comum);
  const meio = pecas.map(p => `<g class="vp-mobilia" data-casa="${p.id}">${g('movel', p.mob[0])}${g('movel', p.mob[1])}</g>${g('rotacao', p.rotacao)}${g('peca', p.peca)}${g('vazio', p.vazio)}`).join('');
  const cima = g('fino', cam.fino) + g('tracejado', cam.tracejado) + g('arco', cam.arco) + g('porta', cam.porta) + g('leve', cam.leve) + g('estrutura', cam.estrutura) + g('junta', cam.junta) + g('caixilho', cam.caixilho) + g('rede', cam.rede) + g('poste', cam.poste) + g('acesso', cam.acesso);
  return baixo + meio + cima + entrada(n, so);
}
/* A única marca laranja da folha: por onde se entra */
function entrada(n, so) {
  const t = (x, z, dx, dz, k) => `<path class="vp-entrada" d="${pol([[x + dx * k, z + dz * k], [x - dz * k * 0.62, z + dx * k * 0.62], [x + dz * k * 0.62, z - dx * k * 0.62]])}"/>`;
  if (so) { const p = D.nucleo.portas.find(q => q.fracao === so), s = Math.sign(p.z); return t((p.x[0] + p.x[1]) / 2, s * 0.83, 0, s, 0.26); }
  return n === 0 ? t(-0.05, 8.35, 0, -1, 0.42) : '';
}

/* ---------- Nomes e áreas ---------- */
/* w e h: o espaço livre, em metros. O visor só mostra um nome quando ele cabe */
const NOME = { quarto: 'Quarto', is: 'Casa de banho', arrumo: 'Arrumo', sala: 'Sala e cozinha' };
function nomes(c) {
  const out = [], por = (x, z, w, h, l, a, k) => out.push({ x: +n3(x), z: +n3(z), w, h, l, a: a ? num(a) : '', casa: c.id, k: k || 'div' });
  const s = c.sx, z = v => c.sz * v;
  c.f.divisoes.forEach(d => {
    const r = cai(d.p), xm = (r.x[0] + r.x[1]) / 2;
    if (d.tipo === 'quarto') Math.abs(Math.abs(r.x[0] + r.x[1]) / 2 - 8.1) < 0.1 ? por(s * 8.2, z(5.4), 1.8, 1.5, ['Quarto'], d.area) : por(4.75, z(4.6), 1.9, 1.4, ['Quarto'], d.area);
    if (d.tipo === 'is') por(s * 8.574, z(1.188), 1.5, 1.2, ['Casa de', 'banho'], d.area);
    if (d.tipo === 'arrumo') por(xm, z(0.7), 1.5, 1.05, ['Arrumo'], d.area);
    if (d.tipo === 'sala') {
      /* entre o sofá e a mesa: a sala começa na divisória do quarto */
      const x0 = c.dir ? 6.5 : s < 0 ? -6.5 : 3.5;
      por(x0 + (x0 > 0 ? -1 : 1) * 1.5, z(4.26), 2.85, 1, ['Sala e cozinha'], d.area);
      /* no piso inteiro fica por baixo da tipologia */
      Object.assign(out[out.length - 1], { x2: +n3(casaRotulo(c).x), z2: c.sz < 0 ? -3.35 : 6.3 });
    }
  });
  const v = cai(c.f.varanda), h = humidos(c).nicho, va = (v.x[1] - v.x[0]) * (v.z[1] - v.z[0]);
  por((v.x[0] + v.x[1]) / 2, z(8.22), 3, 0.9, ['Varanda'], va);
  por((h.x[0] + h.x[1]) / 2, z(0.785), 0.76, 0.6, ['Duche'], 0, 'duche');
  return out;
}
function casaRotulo(c) {
  const r = cai(c.f.divisoes.find(d => d.tipo === 'sala').p), x = c.dir ? 4.6 : c.tipo === 'T1' ? -4.95 : 2;
  return { x, z: c.sz * 4.85, w: 2.6, h: 2.4, l: [c.tipo], a: String(c.area), casa: c.id, k: 'casa' };
}
const nota = (x, z, w, h, t, k, r) => ({ x, z, w, h, l: [].concat(t), a: '', casa: '', k: k || 'nota', ...(r ? { r } : {}) });
/* Cotas: [x0, z0, x1, z1, lado do texto] entre faces interiores */
const cota = (a, b) => ({ a, b, t: num(Math.hypot(b[0] - a[0], b[1] - a[1])) });

/* ---------- As quatro folhas ---------- */
const soma = l => l.reduce((s, q) => s + q[1], 0);
function areasTipo(id) {
  const c = casas(1).find(q => q.id === id), f = c.f, A = t => f.divisoes.filter(d => d.tipo === t), h = humidos(c).nicho, duche = (h.x[1] - h.x[0]) * (h.z[1] - h.z[0]);
  const q = A('quarto').sort((a, b) => b.area - a.area);
  const l = [[c.tipo === 'T1' ? 'Sala, cozinha e entrada' : 'Sala, cozinha, entrada e corredor', A('sala')[0].area]]
    .concat(q.length > 1 ? [['Quarto, junto à parede lateral', q[0].area], ['Quarto, ao centro', q[1].area]] : [['Quarto', q[0].area]])
    .concat([['Casa de banho', A('is')[0].area], ['Duche', duche], ['Arrumo', A('arrumo')[0].area]]);
  return { linhas: l.map(q => [q[0], num(q[1])]), total: ['Área útil', num(soma(l))], varanda: ['Varanda', num(D.areas[c.tipo].varanda)], bruta: ['Área bruta com varanda, cerca de', String(c.area)] };
}
/* Contorno de uma casa com as paredes que a fecham, para o visor a destacar inteira */
function comParedes(p) {
  const n = p.length, s = Math.sign(p.reduce((t, q, i) => { const r = p[(i + 1) % n]; return t + q[0] * r[1] - r[0] * q[1]; }, 0));
  const lado = p.map((q, i) => { const r = p[(i + 1) % n], h = q[1] === r[1], z = Math.abs(q[1]), d = !h ? 0.2 : z < 0.05 ? 0.105 : z < 0.2 ? 0.21 : z > 8 ? 0.1 : 0.2;
    return h ? { h, v: q[1] - s * Math.sign(r[0] - q[0]) * d } : { h, v: q[0] + s * Math.sign(r[1] - q[1]) * d }; });
  return p.map((q, i) => { const a = lado[(i + n - 1) % n], b = lado[i]; return a.h ? [b.v, a.v] : [a.v, b.v]; });
}
const casaDado = c => { const z = comParedes(G.zona(c.f)), r = cai(z); return { id: c.id, tipo: c.tipo, area: c.area, nome: c.nome, titulo: `${c.tipo}, ${c.lugar}`, zona: pol(z), caixa: [r.x[0], r.z[0], r.x[1], r.z[1]].map(v => +n3(v)) }; };
const comuns = n => [
  nota(-4.1, -0.86, 1.4, 0.5, 'Elevador'), nota(1.3, 0.86, 0.6, 0.3, 'Sobe', 'mini'),
  ...(n > 0 ? [nota(1.3, -0.42, 0.6, 0.3, 'Desce', 'mini'), nota(-1.5, 0, 1.6, 0.6, 'Patamar')] : [nota(0.35, 4.6, 1.8, 1.4, 'Átrio'), nota(-1.1, 5.2775, 0.55, 0.8, 'Armários', 'mini', -90), nota(-1.5, 0, 1.6, 0.6, 'Patamar'), nota(3.9, 9.35, 5, 0.5, 'Rampa, sobe 5,7 %')]),
  nota(0, -9.35, 8, 0.5, 'Tardoz', 'lado'), nota(n === 0 ? -5.6 : 0, n === 0 ? 9.35 : 9.35, 7, 0.5, 'Frente, lado da entrada', 'lado')
];
const quadroPiso = n => casas(n).map(c => [`${c.tipo}, ${c.lugar}`, String(c.area)]);
const incl = (D.piso0.rampa.y[0] - D.piso0.rampa.y[1]) / 6;
if (num(incl * 100, 1) !== '5,7') throw new Error('A inclinação da rampa mudou: rever o texto');

const VAOS = `Larguras livres: entrada ${num(D.nucleo.portas[0].x[1] - D.nucleo.portas[0].x[0])} m, portas interiores ${num(D.fracoes[0].portas[0].l)} m.`;
/* As paredes laterais levam por dentro uma forra que o desenho não mostra e cuja espessura se fecha no projeto de execução */
const FORRA = 'Áreas e cotas medidas ao betão, sem a forra interior das paredes laterais.', AVISO = 'Áreas e cotas ao betão, sem a forra das paredes laterais.';      /* o aviso toma o lugar da nota do capítulo, na página: cabe numa linha num telemóvel */
const FOLHAS = [
  { id: 'piso-0', n: '01', separador: 'Piso 0', titulo: 'Piso 0', resumo: 'Entrada, três T1 e um T2.', desenho: 'Planta do piso 0', escala: 100, piso: 0,
    caixa: [-9.8, -8.895, 9.8, 10.3],
    quadro: { titulo: 'Área bruta com varanda, cerca de', linhas: quadroPiso(0) },
    notas: ['Cota do pavimento: 0,00 m.', 'Rampa de 6,00 x 1,40 m, com 5,7 % de inclinação.'],
    cotas: [cota([-9.8, -9.75], [9.8, -9.75]), cota([-10.45, -8.8], [-10.45, 8.8]), cota([0.7, 11.1], [6.7, 11.1])] },
  { id: 'pisos-1-a-3', n: '02', separador: 'Pisos 1 a 3', titulo: 'Pisos 1 a 3', resumo: 'Três pisos iguais, com dois T1 e dois T2.', desenho: 'Planta dos pisos 1 a 3', escala: 100, piso: 1,
    caixa: [-9.8, -8.895, 9.8, 8.895],
    quadro: { titulo: 'Área bruta com varanda, cerca de', linhas: quadroPiso(1) },
    notas: [`Cotas dos pavimentos: ${num(G.pavimento(1))}${NB}m, ${num(G.pavimento(2))}${NB}m e ${num(G.pavimento(3))}${NB}m.`, 'No piso 3 a escada só desce.'],
    cotas: [cota([-9.8, -9.75], [9.8, -9.75]), cota([-10.45, -8.8], [-10.45, 8.8])] },
  { id: 't1', n: '03', separador: 'T1', titulo: 'T1', resumo: 'Um quarto, sala com cozinha e varanda.', desenho: 'Planta do T1', escala: 50, piso: 1, casa: 'T1-tras', caixa: [-9.8, -8.895, -1.4, 0.105],
    quadro: { titulo: 'Áreas', ...areasTipo('T1-tras') },
    aviso: AVISO, notas: [FORRA, 'Nove casas: três no piso 0 e duas em cada piso de 1 a 3. As da frente são o espelho desta.', 'No piso 0, à frente e à direita, a sala e a cozinha não têm divisória.', VAOS],
    cotas: [cota([-9.6, -9.4], [-6.6, -9.4]), cota([-6.5, -9.4], [-1.6, -9.4]), cota([-10.3, -8.8], [-10.3, -7.645]), cota([-10.3, -7.315], [-10.3, -2.6]), cota([-10.3, -2.5], [-10.3, -0.105]),
      cota([-9.6, 0.6], [-7.815, 0.6]), cota([-7.815, 0.6], [-7.015, 0.6]), cota([-6.9, 0.6], [-5.3, 0.6]), cota([-0.9, -7.315], [-0.9, -1.4]), cota([-4.2, -2.5], [-4.2, -1.4])] },
  { id: 't2', n: '04', separador: 'T2', titulo: 'T2', resumo: 'Dois quartos, sala com cozinha e varanda.', desenho: 'Planta do T2', escala: 50, piso: 1, casa: 'T2-tras', caixa: [-1.6, -8.895, 9.8, 0.105],
    quadro: { titulo: 'Áreas', ...areasTipo('T2-tras') },
    aviso: AVISO, notas: [FORRA, 'Sete casas: uma no piso 0 e duas em cada piso de 1 a 3. As da frente são o espelho desta.', VAOS],
    cotas: [cota([-1.4, -9.4], [3.5, -9.4]), cota([3.6, -9.4], [6.5, -9.4]), cota([6.6, -9.4], [9.6, -9.4]), cota([10.3, -8.8], [10.3, -7.645]), cota([10.3, -7.315], [10.3, -2.6]), cota([10.3, -2.5], [10.3, -0.105]),
      cota([7.815, 0.6], [9.6, 0.6]), cota([7.015, 0.6], [7.815, 0.6]), cota([5.3, 0.6], [6.9, 0.6]), cota([-2.1, -7.315], [-2.1, -1.4]), cota([2.2, -2.5], [2.2, -1.4])] }
].map(f => {
  const cs = casas(f.piso).filter(c => !f.casa || c.id === f.casa);
  f.svg = desenho(f.piso, f.casa);
  f.casas = f.casa ? [] : cs.map(casaDado);
  f.rotulos = [].concat(...cs.map(nomes)).concat(f.casa ? [nota(cs[0].sx < 0 ? -2.325 : -0.675, -0.36, 2, 0.5, 'Entrada')] : cs.map(casaRotulo).concat(comuns(f.piso)));
  /* Divisões que se podem tocar nas folhas T1 e T2 */
  f.divisoes = !f.casa ? [] : cs[0].f.divisoes.map(d => {
    /* a sala conta da divisória do quarto para o lado da cozinha; o corredor fica de fora */
    const r = cai(d.tipo === 'sala' ? d.p.filter(q => cs[0].sx < 0 ? q[0] >= -6.5 : q[0] <= 3.5) : d.p);
    return { nome: `${NOME[d.tipo]}, ${num(d.area)} m²`, caixa: [r.x[0], r.z[0], r.x[1], r.z[1]] };
  }).sort((a, b) => /^Sala/.test(b.nome) - /^Sala/.test(a.nome));
  return f;
});

/* ---------- As folhas só do PDF: implantação, corte e alçados ---------- */
const EXTRAS = require('./folhas-obra.js')({ G, num, ret, pol, lin, cir, R, nota }).filter(f => !GENERICO || f.id !== 'implantacao').map((f, i) => ({ ...f, n: String(FOLHAS.length + i + 1).padStart(2, '0') }));

/* ---------- Dados para o visor ---------- */
const NOTA = 'Desenho de apresentação. Projeto de execução em curso.';
const dados = { nota: NOTA, projeto: 'Habitação acessível', local: GENERICO ? '' : 'Pombal', data: 'dezembro de 2026', folhas: FOLHAS.map(({ id, n, separador, titulo, resumo, aviso, escala, caixa, quadro, notas, cotas, svg, casas, divisoes, rotulos }) => ({ id, n, separador, titulo, resumo, aviso, escala, caixa, quadro, notas, cotas, casas, divisoes, rotulos, svg })) };
const ficheiro = '/* Plantas do edifício: gerado por tools/obra/gerar-plantas.js a partir da geometria mestre. Não editar à mão. */\nwindow.POLI_PLANTAS=' + JSON.stringify(dados) + ';\n';
const ALVO = path.join(SAIDA, 'plantas-dados.js');
{
  const visivel = JSON.stringify(dados.folhas.concat(EXTRAS).map(f => ({ ...f, svg: '', extra: '' }))) + NOTA, m = /[\u2013\u2014]|--|!/.exec(visivel);
  if (m) throw new Error('Carácter fora das regras de escrita: ' + visivel.slice(Math.max(0, m.index - 30), m.index + 30));
}

/* ---------- As folhas em A3 ---------- */
const html = require('./folha-plantas.js')({ folhas: FOLHAS.concat(EXTRAS), nota: NOTA, projeto: dados.projeto, local: dados.local, data: dados.data, fontes: path.join(DOCS, 'fonts'), chave: chave() });
/* Planta-chave das folhas T1 e T2: o contorno de cada casa do piso tipo */
function chave() { return casas(1).map(c => ({ id: c.id, tipo: c.tipo, d: pol(G.zona(c.f)) })); }
const ALVO_PDF = path.join(SAIDA, 'PoliLiving-plantas.pdf'), ASSINATURA = '% folhas ' + cripto.createHash('sha1').update(html).digest('hex') + '\n';
if (opcao('--verificar')) {
  const mal = [];
  if (!fs.existsSync(ALVO) || fs.readFileSync(ALVO, 'utf8') !== ficheiro) mal.push('plantas-dados.js está desatualizado');
  if (!fs.existsSync(ALVO_PDF) || !fs.readFileSync(ALVO_PDF).subarray(-60).toString('latin1').endsWith(ASSINATURA)) mal.push('PoliLiving-plantas.pdf está desatualizado');
  if (mal.length) { console.error(mal.join(', ') + ': correr tools/obra/gerar-plantas.js --pdf'); process.exit(1); }
  console.log('Plantas em dia.'); process.exit(0);
}
fs.mkdirSync(SAIDA, { recursive: true });
fs.writeFileSync(ALVO, ficheiro);
console.log(path.relative(RAIZ, ALVO), Math.round(ficheiro.length / 1024) + ' kB');
const pasta = valor('--folhas');
if (pasta) { fs.mkdirSync(pasta, { recursive: true }); fs.writeFileSync(path.join(pasta, 'folhas.html'), html); console.log(path.join(pasta, 'folhas.html')); }
if (opcao('--pdf')) (async () => {
  const { chromium } = require('playwright'), b = await chromium.launch(), p = await b.newPage(), alvo = ALVO_PDF;
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: alvo, width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true, tagged: true });
  await b.close();
  fs.appendFileSync(alvo, '\n' + ASSINATURA);
  console.log(path.relative(RAIZ, alvo), Math.round(fs.statSync(alvo).size / 1024) + ' kB');
})().catch(e => { console.error(e.message); process.exit(1); });
