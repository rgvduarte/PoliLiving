/* Cálculo térmico simplificado pelo REH (Decreto-Lei 118/2013; Portaria 349-B/2013 com os valores de referência de 2016;
   Despachos 15793-F, I e K/2013 da DGEG) para cada fração do edifício PoliLiving em Pombal.
   É uma simulação de projeto: não substitui o certificado do SCE, que só um perito qualificado emite com a folha de cálculo oficial.
   Fórmulas: Nic = (Qtr,i + Qve,i - ηi Qg,i)/Ap; Nvc = (1 - ηv) Qg,v/Ap; Ntc pelo n.º 3.1 do Despacho 15793-I; classe pelo Despacho 15793-J.

     node tools/obra/docs/reh.js [--kwp N] [--multisplit] [--altitude Z]        imprime a tabela por fração e o resumo */
'use strict';
const E = require('./edificio.js');

/* ---- clima: NUTS III Pinhal Litoral (Pombal), Despacho 15793-F/2013, tabelas 04 e 05, ajustado à altitude ---- */
function clima(z = 80) {
  const dz = (z - 126) / 1000;                                  /* desvio à altitude de referência, em km */
  const GD = 1323 + 1900 * dz, Ti = 9.6 - 5 * dz, M = 6.6, Tv = 20.1 - 2 * dz;
  return { nuts: 'Pinhal Litoral', z, GD: Math.round(GD), M, Text_i: Math.round(Ti * 10) / 10, GSul: 140,
    zonaI: GD <= 1300 ? 'I1' : GD <= 1800 ? 'I2' : 'I3', zonaV: Tv <= 20 ? 'V1' : Tv <= 22 ? 'V2' : 'V3',
    Text_v: Math.round(Tv * 10) / 10, Lv: 2928, Isol: { H: 830, N: 225, NE: 360, E: 500, SE: 495, S: 415, SW: 495, W: 500, NW: 360 } };
}
/* Valores de referência (Portaria 349-B/2013, tabela I.01, coluna de 31 dez 2015) */
const UREF = { I1: { parede: 0.40, cobertura: 0.35, paredeInt: 0.80, pavInt: 0.70, vao: 2.80, solo: 0.50 }, I2: { parede: 0.35, cobertura: 0.30, paredeInt: 0.70, pavInt: 0.60, vao: 2.40, solo: 0.50 } };
const UMAX = { I1: { parede: 1.75, cobertura: 1.25 }, I2: { parede: 1.60, cobertura: 1.00 } };
const PSIREF = { fachadaPavTerreo: 0.5, fachadaCobertura: 0.5, fachadaPavIntermedio: 0.5, fachadaVaranda: 0.5, canto: 0.4, caixilho: 0.2 };
const X = { N: 0.27, NE: 0.33, NW: 0.33, S: 1, SE: 0.84, SW: 0.84, E: 0.56, W: 0.56 };           /* tabela 01 do Despacho I */
const FMV = { N: 0, NE: 0.4, NW: 0.4, S: 0.6, SE: 0.7, SW: 0.7, E: 0.6, W: 0.6 };                 /* tabela 14 do Despacho K */
const FWV = { N: 0.80, NE: 0.85, NW: 0.85, S: 0.75, SE: 0.85, SW: 0.85, E: 0.85, W: 0.85 };       /* tabela 21, vidro duplo */
const FO_I = { 0: 1, 30: { N: 1, S: 0.73, E: 0.84 }, 45: { N: 1, S: 0.59, E: 0.74 }, 60: { N: 1, S: 0.44, E: 0.64 } };
const FO_V = { 0: 1, 30: { N: 0.98, S: 0.63, E: 0.75 }, 45: { N: 0.97, S: 0.55, E: 0.64 }, 60: { N: 0.94, S: 0.52, E: 0.55 } };
const FH20 = { N: 1, S: 0.90, E: 0.84, W: 0.84 };                                                /* horizonte a 20°, tabela 15 */
const FPU = 2.5;                                                                                  /* eletricidade, kWhEP/kWh */
const CLASSES = [['A+', 0.25], ['A', 0.50], ['B', 0.75], ['B-', 1.00], ['C', 1.50], ['D', 2.00], ['E', 2.50], ['F', Infinity]];

/* ---- soluções construtivas (U em W/m²°C, calculados pela EN ISO 6946 com Rsi/Rse da tabela 01 do Despacho K) ---- */
function U(camadas, rsi, rse) { return 1 / (rsi + rse + camadas.reduce((s, [e, l]) => s + e / l, 0)); }
const SOL = {
  /* fachada: painel Baupanel com núcleo de EPS de 120 mm (λ 0,036) e 2 x 40 mm de microbetão projetado (λ 1,65) */
  fachada: { nome: 'Fachada em painel Baupanel, EPS 120 mm, 2 x 40 mm de microbetão projetado, pintura branca', U: U([[0.04, 1.65], [0.12, 0.036], [0.04, 1.65]], 0.13, 0.04) },
  /* alternativa B: betão pré-fabricado de 20 cm com lã de rocha de 100 mm (λ 0,035) pelo interior e gesso cartonado de 12,5 mm */
  fachadaB: { nome: 'Variante B: betão pré-fabricado 200 mm, lã de rocha 100 mm pelo interior, gesso cartonado 12,5 mm', U: U([[0.20, 2.0], [0.10, 0.035], [0.0125, 0.25]], 0.13, 0.04) },
  empena: { nome: 'Empena em betão pré-fabricado 200 mm, lã de rocha 100 mm pelo interior, gesso cartonado 12,5 mm', U: U([[0.20, 2.0], [0.10, 0.035], [0.0125, 0.25]], 0.13, 0.04) },
  cobertura: { nome: 'Cobertura plana invertida: laje pré-fabricada 250 mm, XPS 120 mm (λ 0,036), tela asfáltica com acabamento de xisto branco', U: U([[0.25, 2.0], [0.12, 0.036]], 0.10, 0.04) },
  nucleo: { nome: 'Parede para a circulação comum: betão pré-fabricado 200 mm, lã de rocha 60 mm, gesso cartonado 12,5 mm', U: U([[0.20, 2.0], [0.06, 0.035], [0.0125, 0.25]], 0.13, 0.13) },
  pavTerreo: { nome: 'Pavimento térreo: laje sobre o terreno com XPS 50 mm sob a betonilha (Rf 1,4 m²°C/W; tabela 03 do Despacho K, B\' 8,3 m)', U: 0.22 },
  vao: { nome: 'Caixilharia de alumínio com corte térmico, vidro duplo baixo-emissivo 4-16 (árgon)-4, sem controlo solar; estore exterior de réguas de alumínio, cor clara, manual', Uw: 1.8, Uwdn: 1.6, g: 0.62, gTvc: 0.04, Fg: 0.70 },
};
for (const k of ['fachada', 'fachadaB', 'empena', 'cobertura', 'nucleo']) SOL[k].U = Math.round(SOL[k].U * 100) / 100;
const BTR_NUCLEO = 0.6;      /* circulação comum fechada, V > 200 m³, Ai/Au elevado: tabela 22 do Despacho K, com margem */
const INERCIA = { classe: 'Média', a: 2.6 };   /* lajes de betão à vista nos tetos e grés nos pavimentos; isolamento pelo interior nas paredes pesadas */

/* ---- sistemas ---- */
const SIS = {
  ac: { nome: 'Ar condicionado split ar-ar na sala, classe A++ (SCOP 4,0, SEER 6,1); quartos com pré-instalação, sem unidade', SCOP: 4.0, SEER: 6.1 },
  multisplit: { nome: 'Ar condicionado multisplit ar-ar na sala e nos quartos, classe A++ (SCOP 4,0, SEER 6,1)', SCOP: 4.0, SEER: 6.1 },
  aqs: { nome: 'Termoacumulador elétrico de 80 l (T1) ou 100 l (T2), perdas estáticas Qpr < 1 kWh/24h, tubagem isolada', eta: 0.97 },
  aqsRef: 0.95, acRef: { COP: 3.4, EER: 3.0 },          /* Nt: limite inferior da classe B, tabela I.11 */
  feh: 0.90,                                              /* chuveiros com rótulo de eficiência hídrica A (ANQIP) */
  ventilacao: { nome: 'Ventilação híbrida de baixa pressão: extração nas instalações sanitárias e na cozinha, admissão autorregulável nos caixilhos', Rph_i: 0.6, Rph_v: 0.6, hibrida: true },
  pv: { nome: 'Fotovoltaico na cobertura, partilhado pelas frações por permilagem através da plataforma', producao: 1400 /* kWh/kWp.ano, PVGIS para Pombal, a confirmar */ },
};

/* ---- cálculo de uma fração ---- */
function fracao(f, op) {
  const C = op.clima, Z = C.zonaI, ref = UREF[Z], S = SOL, V = S.vao;
  const Ap = f.Ap, Pd = E.dimensoes.peDireito, orient = f.lado === 'frente' ? op.frente : op.tras;
  const fach = op.varianteB ? S.fachadaB : S.fachada;
  /* envolvente exterior */
  const ext = [
    { el: 'Fachada opaca', A: f.fachadaOpaca, U: fach.U, Uref: ref.parede, alfa: 0.4 },
    { el: 'Empena', A: f.empena, U: S.empena.U, Uref: ref.parede, alfa: 0.4 },
    { el: 'Vãos envidraçados', A: f.Aw, U: V.Uwdn, Uref: ref.vao, vao: true },
  ];
  if (f.cobertura) ext.push({ el: 'Cobertura', A: Ap, U: S.cobertura.U, Uref: ref.cobertura, alfa: 0.4, H: true });
  const solo = f.terreo ? { el: 'Pavimento térreo', A: Ap, U: S.pavTerreo.U, Uref: ref.solo } : null;
  const enu = { el: 'Parede para a circulação comum', A: f.nucleo, U: S.nucleo.U, Uref: ref.paredeInt, btr: BTR_NUCLEO };
  /* pontes térmicas lineares (tabela 07 do Despacho K, isolamento interior; fachada Baupanel conta como isolamento repartido) */
  const Bfach = f.frente + f.empena / Pd, Bvaos = f.vaos * 2 * (E.vao.l + E.vao.h);
  const ptl = [
    { lig: 'Fachada com pavimento intermédio', B: f.terreo || f.cobertura ? Bfach : 2 * Bfach, psi: 0.5, psiRef: PSIREF.fachadaPavIntermedio },
    { lig: 'Fachada com varanda', B: f.frente, psi: 0.55, psiRef: PSIREF.fachadaVaranda },
    { lig: 'Duas paredes em ângulo saliente', B: Pd, psi: 0.4, psiRef: PSIREF.canto },
    { lig: 'Fachada com caixilharia', B: Bvaos, psi: 0.25, psiRef: PSIREF.caixilho },
  ];
  if (f.terreo) ptl.push({ lig: 'Fachada com pavimento térreo', B: Bfach, psi: 0.8, psiRef: PSIREF.fachadaPavTerreo });
  if (f.cobertura) ptl.push({ lig: 'Fachada com cobertura', B: Bfach, psi: 0.7, psiRef: PSIREF.fachadaCobertura });
  const Hext = ext.reduce((s, e) => s + e.A * e.U, 0) + ptl.reduce((s, p) => s + p.B * p.psi, 0);
  const Hecs = solo ? solo.A * solo.U : 0, Henu = enu.btr * enu.A * enu.U;
  const Htr_i = Hext + Henu + Hecs, Htr_v = Hext + Henu + Hecs;
  const Hve = 0.34 * SIS.ventilacao.Rph_i * Ap * Pd, Hve_v = 0.34 * SIS.ventilacao.Rph_v * Ap * Pd;
  /* ganhos de inverno */
  const Qtr_i = 0.024 * C.GD * Htr_i, Qve_i = 0.024 * C.GD * Hve, Qint_i = 0.72 * 4 * C.M * Ap;
  const o = orient, Fh = FH20[o] ?? 0.88, Fo_i = (FO_I[45][o] ?? FO_I[45].E), Fs_i = Math.min(Fh * Fo_i, 0.9 * Fh);
  const gi = 0.9 * V.g, As_i = f.Aw * V.Fg * gi;
  const Qsol_i = C.GSul * X[o] * Fs_i * As_i * C.M;
  const Qg_i = Qint_i + Qsol_i, gama_i = Qg_i / (Qtr_i + Qve_i), a = INERCIA.a;
  const eta = g => g === 1 ? a / (a + 1) : g > 0 ? (1 - Math.pow(g, a)) / (1 - Math.pow(g, a + 1)) : 1 / g;
  const eta_i = eta(gama_i), Nic = (Qtr_i + Qve_i - eta_i * Qg_i) / Ap;
  /* verão */
  const dT = 25 - C.Text_v, Qtr_v = Htr_v * dT * C.Lv / 1000, Qve_v = Hve_v * dT * C.Lv / 1000;
  const Qint_v = 4 * Ap * C.Lv / 1000;
  const gT = V.gTvc / 0.75 * V.g, gTp = FWV[o] * V.g, gv = FMV[o] * gT + (1 - FMV[o]) * gTp;
  const Fo_v = FO_V[45][o] ?? FO_V[45].E, Fs_v = Math.min(Fh * Fo_v, 0.9);
  const Qsol_env = C.Isol[o] * Fs_v * f.Aw * V.Fg * gv;
  const Qsol_op = ext.filter(e => e.alfa).reduce((s, e) => s + (e.H ? C.Isol.H : C.Isol[o === 'S' || o === 'N' ? o : o]) * e.alfa * e.U * e.A * 0.04, 0);
  const Qg_v = Qint_v + Qsol_env + Qsol_op, gama_v = Qg_v / (Qtr_v + Qve_v), eta_v = eta(gama_v), Nvc = (1 - eta_v) * Qg_v / Ap;
  /* referência: Ni, Nv */
  const Hext_ref = ext.reduce((s, e) => s + e.A * e.Uref, 0) + ptl.reduce((s, p) => s + p.B * p.psiRef, 0) + (solo ? solo.A * solo.Uref : 0) + enu.btr * enu.A * enu.Uref;
  const Qtr_ref = 0.024 * C.GD * Hext_ref, Qve_ref = 0.024 * C.GD * 0.34 * Math.min(SIS.ventilacao.Rph_i, 0.6) * Ap * Pd;
  const Qsol_ref = C.GSul * 0.182 * 0.2 * Ap * C.M, Ni = (Qtr_ref + Qve_ref - 0.6 * (Qint_i + Qsol_ref)) / Ap;
  const eta_vref = dT > 1 ? 0.52 + 0.22 * Math.log(dT) : dT > 0 ? 0.45 : 0.30;
  const Qg_vref = 4 * C.Lv / 1000 + C.Isol.W * 0.2 * 0.43, Nv = (1 - eta_vref) * Qg_vref;
  /* AQS */
  const MAQS = 40 * f.ocupantes * SIS.feh, Qa = MAQS * 4187 * 35 * 365 / 3600000;
  /* sistemas: fração dos compartimentos principais servida pelo ar condicionado */
  const serv = op.multisplit ? 1 : f.salaArea / (f.salaArea + f.quartosArea), ac = op.multisplit ? SIS.multisplit : SIS.ac;
  const Eaq = Nic * (serv / ac.SCOP + (1 - serv) / 1), Ear = Nvc * (serv / ac.SEER + (1 - serv) / SIS.acRef.EER);
  const delta = eta_v > eta_vref ? 0 : 1;
  const Eaqs = Qa / SIS.aqs.eta / Ap;
  const Vf = SIS.ventilacao.Rph_i * Ap * Pd, Wvm = (SIS.ventilacao.hibrida ? 0.03 : 0.3) * Vf * 8760 / 1000 / Ap;
  const consumo = Eaq + delta * Ear + Eaqs + Wvm;                                   /* kWh/m².ano de eletricidade dos usos regulados */
  const pvFr = op.kwp * SIS.pv.producao * (Ap / E.areas.ApTotal) / Ap;              /* por permilagem de área útil, kWh/m².ano */
  const Eren = Math.min(pvFr, consumo);                                               /* só a energia consumida (n.º 3.1, al. b) */
  const Ntc = (consumo - Eren) * FPU;
  const Nt = (Ni * (serv / SIS.acRef.COP + (1 - serv) / 1) + Nv / SIS.acRef.EER + Qa / SIS.aqsRef / Ap) * FPU;
  const R = Ntc / Nt, classe = CLASSES.find(c => R <= c[1])[0];
  const pvParaClasse = lim => Math.max(0, consumo - lim * Nt / FPU) * Ap / (SIS.pv.producao * Ap / E.areas.ApTotal);  /* kWp do edifício para R = lim */
  return { f, Ap, orient: o, ext, solo, enu, ptl, Htr_i, Hve, Qtr_i, Qve_i, Qint_i, Qsol_i, Qg_i, gama_i, eta_i, Nic, Ni,
    Qtr_v, Qve_v, Qint_v, Qsol_env, Qsol_op, Qg_v, gama_v, eta_v, eta_vref, Nvc, Nv, delta, MAQS, Qa, serv, Eaq, Ear, Eaqs, Wvm, consumo, pvFr, Eren, Ntc, Nt, R, classe,
    kwpAmais: pvParaClasse(0.25), kwpA: pvParaClasse(0.50), semPV: (() => { const R0 = consumo * FPU / Nt; return { R: R0, classe: CLASSES.find(c => R0 <= c[1])[0] }; })(),
    gT, gTmax: 0.56, gTok: gT * Fo_v <= 0.56 };
}

function edificio(op = {}) {
  const o = { kwp: 0, multisplit: false, altitude: 80, frente: 'S', tras: 'N', varianteB: false, ...op, clima: clima(op.altitude ?? 80) };
  const fr = E.fracoes.map(f => fracao(f, o));
  const soma = k => fr.reduce((s, r) => s + r[k] * r.Ap, 0) / E.areas.ApTotal;
  const kwpAmais = Math.max(...fr.map(r => r.kwpAmais)), kwpA = Math.max(...fr.map(r => r.kwpA));
  return { op: o, clima: o.clima, fracoes: fr, medias: { Nic: soma('Nic'), Ni: soma('Ni'), Nvc: soma('Nvc'), Nv: soma('Nv'), Ntc: soma('Ntc'), Nt: soma('Nt'), R: soma('Ntc') / soma('Nt') },
    kwpAmais, kwpA, piorR: Math.max(...fr.map(r => r.R)), classes: fr.map(r => r.classe), SOL, SIS, UREF: UREF[o.clima.zonaI], UMAX: UMAX[o.clima.zonaI], INERCIA, FPU, CLASSES,
    /* contribuição renovável mínima equivalente ao sistema solar térmico padrão (Portaria 349-B, 5.1): 0,65 m² por ocupante, cerca de 520 kWh/m².ano úteis em Pombal */
    solarPadrao: { m2: 0.65 * E.ocupantes, kwh: Math.round(0.65 * E.ocupantes * 520), kwpEquivalente: Math.round(0.65 * E.ocupantes * 520 / SIS.pv.producao * 10) / 10 } };
}
module.exports = { edificio, fracao, clima, SOL, SIS, UREF, UMAX, INERCIA, CLASSES, FPU };

if (require.main === module) {
  const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
  const r = edificio({ kwp: +arg('--kwp', 0), multisplit: process.argv.includes('--multisplit'), altitude: +arg('--altitude', 80), varianteB: process.argv.includes('--b') });
  const f1 = v => v.toFixed(1), f2 = v => v.toFixed(2);
  console.log(`Clima: ${r.clima.nuts}, z ${r.clima.z} m, GD ${r.clima.GD}, ${r.clima.zonaI} ${r.clima.zonaV}, Text,v ${r.clima.Text_v}. U: fachada ${SOL.fachada.U} (B ${SOL.fachadaB.U}), empena ${SOL.empena.U}, cobertura ${SOL.cobertura.U}, núcleo ${SOL.nucleo.U}, vão ${SOL.vao.Uwdn}`);
  console.log('fração                              Ap    Nic    Ni   Nvc   Nv  ηv/ηvref δ  Qa    cons  pvFr  Ntc    Nt    R   classe  semPV  kWp(A+) kWp(A)');
  for (const x of r.fracoes) console.log(`${x.f.nome.padEnd(36)}${f1(x.Ap).padStart(5)} ${f1(x.Nic).padStart(6)} ${f1(x.Ni).padStart(5)} ${f1(x.Nvc).padStart(5)} ${f1(x.Nv).padStart(4)}  ${f2(x.eta_v)}/${f2(x.eta_vref)} ${x.delta} ${f1(x.Qa).padStart(5)} ${f1(x.consumo).padStart(5)} ${f1(x.pvFr).padStart(5)} ${f1(x.Ntc).padStart(5)} ${f1(x.Nt).padStart(5)} ${f2(x.R)} ${x.classe.padEnd(3)} ${x.semPV.classe}(${f2(x.semPV.R)}) ${f1(x.kwpAmais).padStart(5)} ${f1(x.kwpA).padStart(5)}`);
  console.log(`Médias: Nic ${f1(r.medias.Nic)} Ni ${f1(r.medias.Ni)} Nvc ${f1(r.medias.Nvc)} Nv ${f1(r.medias.Nv)} Ntc ${f1(r.medias.Ntc)} Nt ${f1(r.medias.Nt)} R ${f2(r.medias.R)}; pior R ${f2(r.piorR)}`);
  console.log(`kWp do edifício para A+ em todas as frações: ${f1(r.kwpAmais)}; para A: ${f1(r.kwpA)}; solar térmico padrão equivalente: ${r.solarPadrao.m2.toFixed(1)} m², ${r.solarPadrao.kwh} kWh/ano, ${r.solarPadrao.kwpEquivalente} kWp`);
}
