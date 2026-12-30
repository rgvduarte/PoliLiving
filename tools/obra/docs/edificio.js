/* Dados de um edifício PoliLiving para os documentos técnicos (caderno de encargos, mapa de quantidades, especialidades,
   pré-certificado energético). Tudo sai da geometria mestre (docs/geometria.js) e das decisões do cliente registadas em CLAUDE.md
   e HANDOFF.md. Um só edifício: sem arruamentos, sem movimentação de terras além das fundações, sem ramais nem taxas.

   Decisões de 26 a 30 dez 2026 que entram aqui: tudo elétrico, sem gás; termoacumulador elétrico; ar condicionado na sala e
   pré-instalação nos quartos; fotovoltaico na cobertura (só fotovoltaico, sem solar térmico); estores exteriores manuais; vidro duplo
   sem controlo solar; XPS na cobertura; lã de rocha; cobertura com tela asfáltica de xisto branco (sem gravilha); guardas em barras
   verticais; rodapé em PVC branco; fachada em painel Baupanel (o mapa de quantidades vai com Baupanel, decisão de 28 dez 2026; a
   variante B em betão pré-fabricado de 20 cm fica como alternativa com a mesma área). */
'use strict';
const fs = require('fs'), path = require('path');
const RAIZ = path.resolve(__dirname, '../../..');
const texto = fs.readFileSync(path.join(RAIZ, 'docs/geometria.js'), 'utf8');
const D = JSON.parse(/var D = (\{.*?\});\n/s.exec(texto)[1]);

const N = D.niveis, PP = N.pp, PD = N.teto;           /* piso a piso 3,24; pé-direito 2,70 */
const PISOS = 4;                                       /* piso 0 e três pisos */
const INT = { x: 2 * D.interior.x, z: 2 * D.interior.faceInt };      /* 19,20 x 14,63 pelo interior das fachadas */
const EXT = { x: 2 * D.pegada.x, z: 2 * D.interior.z };              /* 19,60 x 15,29 pelo exterior das paredes */
const VARANDA_PROF = D.pegada.z - D.interior.z;                      /* 1,155 m */
const VAO = { l: 0.9, h: D.verga };                                  /* vãos de 0,90 x 2,60, do pavimento à verga */

const r2 = v => Math.round(v * 100) / 100, r1 = v => Math.round(v * 10) / 10, r0 = v => Math.round(v);
const area = p => Math.abs(p.reduce((s, [x, z], i) => { const [x2, z2] = p[(i + 1) % p.length]; return s + x * z2 - x2 * z; }, 0)) / 2;
const perimetro = p => p.reduce((s, [x, z], i) => { const [x2, z2] = p[(i + 1) % p.length]; return s + Math.hypot(x2 - x, z2 - z); }, 0);

/* As quatro frações de um piso tipo, com a envolvente de cada uma medida pelo interior */
const tipos = {};
for (const f of D.fracoes) {
  const larg = D.lados[f.tipo][1] - D.lados[f.tipo][0];           /* frente de fachada: T1 8,00, T2 11,00 */
  const vaos = f.vaos.length, Aw = vaos * VAO.l * VAO.h;
  const empena = D.interior.faceInt - (f.tipo === 'T1' ? 0 : 0);  /* a empena cobre toda a profundidade da fração (7,315) */
  /* paredes para o núcleo (circulação comum): troço da caixa do núcleo que toca a fração */
  const nucleo = f.tipo === 'T1' ? (5.3 - 1.6) + 1.4 : (5.3 - 1.4) + 1.4;
  tipos[f.id] = {
    id: f.id, tipo: f.tipo, lado: f.lado, Ap: D.areas[f.tipo].util, bruta: D.areas[f.tipo].bruta, varanda: D.areas[f.tipo].varanda,
    ocupantes: f.tipo === 'T1' ? 2 : 3, divisoes: f.divisoes.map(d => ({ nome: d.nome, area: d.area, tipo: d.tipo })),
    frente: larg, vaos, Aw: r2(Aw), fachadaOpaca: r2(larg * PD - Aw), empena: r2(empena * PD), nucleo: r2(nucleo * PD),
    perimetroExt: r2(larg + empena),
    salaArea: f.divisoes.filter(d => d.tipo === 'sala').reduce((s, d) => s + d.area, 0),
    quartosArea: f.divisoes.filter(d => d.tipo === 'quarto').reduce((s, d) => s + d.area, 0),
  };
}

/* As dezasseis frações: pisos 0 a 3, quatro por piso. No piso 0 a fração da frente direita está desenhada como T1 (por validar). */
const fracoes = [];
for (let p = 0; p < PISOS; p++) for (const id of ['T1-tras', 'T1-frente', 'T2-tras', 'T2-frente']) {
  const t = tipos[id], p0 = p === 0 && id === 'T2-frente';
  const base = p0 ? { ...tipos['T1-frente'], id: 'P0-frente-direita', nota: 'desenhada como T1, tipologia por validar' } : t;
  fracoes.push({ ...base, piso: p, nome: `Piso ${p}, ${base.lado === 'frente' ? 'frente' : 'tardoz'}, ${base.tipo === 'T1' ? 'lado nascente' : 'lado poente'}`.replace('lado nascente', base.tipo === 'T1' ? 'T1' : 'T2').replace('lado poente', 'T2'),
    cobertura: p === PISOS - 1, terreo: p === 0 });
}
for (const f of fracoes) f.nome = `Piso ${f.piso}, ${f.lado === 'frente' ? 'frente' : 'tardoz'}, ${f.tipo}${f.nota ? ' (' + f.nota + ')' : ''}`;

/* Quantidades do edifício inteiro */
const lajeInterior = INT.x * INT.z;                                    /* 280,9 m² por piso, pelo interior */
const lajeVarandas = 2 * INT.x * VARANDA_PROF;                         /* 44,4 m² por piso */
const nucleoArea = area(D.nucleo.caixa);                               /* 29,7 m² */
const vaosPorPiso = D.fracoes.reduce((s, f) => s + f.vaos.length, 0); /* 14 por piso (7 por fachada) */
const porta = D.piso0.porta, portaEntrada = (porta.x[1] - porta.x[0]) * porta.verga;
const vaosTotal = vaosPorPiso * PISOS - 1;                             /* no piso 0 a porta de entrada ocupa um vão */
const AwTotal = vaosTotal * VAO.l * VAO.h;
const fachadaBruta = 2 * INT.x * PP * PISOS;
const empenaAlt = N.cumeeira - N.terreno;                             /* 13,79 m, do terreno à cumeeira */
const empenas = 2 * EXT.z * empenaAlt;
const coberturaArea = EXT.x * EXT.z;                                   /* laje de cobertura, pelo exterior */
const pisos = fracoes.length;
const ApTotal = fracoes.reduce((s, f) => s + f.Ap, 0);
const ocupantes = fracoes.reduce((s, f) => s + f.ocupantes, 0);

const edificio = {
  nome: 'Edifício PoliLiving, 16 habitações', pisos: PISOS, fracoes, tipos, ocupantes,
  dimensoes: { interior: INT, exterior: EXT, pisoAPiso: PP, peDireito: PD, laje: N.laje, varanda: VARANDA_PROF, altura: r2(N.topo - N.terreno), alturaUltimoPiso: r2(3 * PP) },
  areas: {
    ApTotal: r2(ApTotal), brutaTotal: r2(fracoes.reduce((s, f) => s + f.bruta, 0)), varandasTotal: r2(fracoes.reduce((s, f) => s + f.varanda, 0)),
    implantacao: r2(EXT.x * (EXT.z + 2 * VARANDA_PROF)), lajePiso: r2(lajeInterior), lajeVarandas: r2(lajeVarandas), nucleo: r2(nucleoArea),
    cobertura: r2(coberturaArea), coberturaVarandas: r2(lajeVarandas), empenas: r2(empenas), fachadaBruta: r2(fachadaBruta), vaos: r2(AwTotal + portaEntrada),
    fachadaOpaca: r2(fachadaBruta - AwTotal - portaEntrada), paredeCentral: r2(2 * (8.8 - 1.4) * PP * PISOS), nucleoParedes: r2(perimetro(D.nucleo.caixa) * PP * PISOS),
  },
  contagens: { vaos: vaosTotal, portasSacada: vaosTotal, T1: fracoes.filter(f => f.tipo === 'T1').length, T2: fracoes.filter(f => f.tipo === 'T2').length,
    empenaPaineis: 14, postes: D.pilaretes.x.length * 2, quartos: fracoes.reduce((s, f) => s + f.divisoes.filter(d => d.tipo === 'quarto').length, 0),
    casasBanho: pisos, cozinhas: pisos },
  vao: VAO, portaEntrada: { l: r2(porta.x[1] - porta.x[0]), h: porta.verga },
  r2, r1, r0,
};
module.exports = edificio;
if (require.main === module) {
  const e = edificio;
  console.log(JSON.stringify({ dimensoes: e.dimensoes, areas: e.areas, contagens: e.contagens, ocupantes: e.ocupantes }, null, 1));
  console.log(Object.values(e.tipos).map(t => `${t.id}: Ap ${t.Ap} frente ${t.frente} vaos ${t.vaos} Aw ${t.Aw} opaca ${t.fachadaOpaca} empena ${t.empena} nucleo ${t.nucleo} sala ${t.salaArea} quartos ${t.quartosArea}`).join('\n'));
  console.log(e.fracoes.map(f => f.nome).join(' | '));
}
