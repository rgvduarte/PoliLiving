#!/usr/bin/env node
/* Gera docs/geometria.js a partir da geometria mestre (handoff/v2/geometria/geometria-mestre.json).
   Uso: node tools/geometria/gerar.js
   O bloco de dados entre os marcadores DADOS é substituído; o resto do módulo fica como está. */
'use strict';
var fs = require('fs'), path = require('path');
var raiz = path.resolve(__dirname, '../..');
var G = JSON.parse(fs.readFileSync(path.join(raiz, 'handoff/v2/geometria/geometria-mestre.json'), 'utf8'));
var destino = path.join(raiz, 'docs/geometria.js');

function r(v) { return Math.round(v * 1000) / 1000; }
function pol(p) { return p.map(function (q) { return [r(q[0]), r(q[1])]; }); }
function tipoDiv(nome) {
  if (/sanit/.test(nome)) return 'is';
  if (/arrumo/.test(nome)) return 'arrumo';
  if (/quarto/.test(nome)) return 'quarto';
  if (/sala|cozinha/.test(nome)) return 'sala';
  return 'outro';
}
function seg(w) { return {a: [r(w.a[0]), r(w.a[1])], b: [r(w.b[0]), r(w.b[1])], e: r(w.espessura)}; }
function moveis(id) {
  var m = G.mobiliario.por_fracao.filter(function (x) { return x.fracao === id; })[0], out = [];
  if (!m) return out;
  m.itens.forEach(function (it) {
    if (it.modulos) it.modulos.forEach(function (q) { out.push({n: q.nome, p: pol(q.poligono)}); });
    else if (it.poligono) out.push({n: it.tipo.replace(/ \(.*$/, ''), p: pol(it.poligono)});
    else if (it.circulo) out.push({n: it.tipo.replace(/ \(.*$/, ''), c: [r(it.circulo.centro[0]), r(it.circulo.centro[1])], r: r(it.circulo.raio)});
  });
  return out;
}
var areas = {};
G.resumo_areas.forEach(function (a) { areas[a.tipologia] = {util: a.area_util_calculada, bruta: a.area_zona_bruta_com_varanda, varanda: a.varanda, cliente: a.area_cliente}; });

var fr = G.fracoes.piso_tipo.fracoes.map(function (f) {
  var lado = /frente/.test(f.id) ? 'frente' : 'tras';
  var varanda = G.implantacao.varandas.filter(function (v) { return v.id === 'varanda-' + f.tipologia + '-' + (lado === 'frente' ? 'frente' : 'tardoz'); })[0];
  return {
    id: f.id, tipo: f.tipologia, lado: lado,
    contorno: pol(f.contorno.poligono),
    divisoes: f.divisoes.map(function (d) { return {id: d.id, nome: d.nome, tipo: tipoDiv(d.nome), p: pol(d.poligono), area: d.area_calculada}; }),
    tecnicos: (f.espacos_tecnicos || []).map(function (d) { return pol(d.poligono); }),
    paredes: f.paredes_interiores.map(seg),
    portas: f.portas_interiores.map(function (p) { return {c: [r(p.centro[0]), r(p.centro[1])], l: r(p.largura_livre), eixo: /paralela a x/.test(p.parede) ? 'x' : 'z', para: p.para}; }),
    vaos: f.vaos_fachada.map(function (v) { return [r(v.x0), r(v.x1)]; }),
    varanda: varanda ? pol(varanda.poligono) : null,
    moveis: moveis(f.id)
  };
});

var p0 = G.piso0, fd = p0.fracao_frente_direita, ex = p0.exterior;
var c = G.fachadas.comum_frente_tardoz, mal = c.malha, pil = c.pilaretes, N = G.niveis, nu = G.nucleo;

/* Postes de 65 mm (secção fixada pelo cliente; o projeto desenha 50 mm). A face interior do poste fica no bordo da laje,
   como no desenho, e a malha passa para a face exterior do poste: plano exterior da malha a 8,80 + 0,065 + 0,03 = 8,895
   (no desenho, 8,88). A malha lateral do alpendre encosta à face do poste em x = 1,6. */
function r4(v) { return Math.round(v * 10000) / 10000; }
var BORDO = 8.8, SP = pil.seccao_cliente, zPoste = r4(BORDO + SP / 2), zMalha = r4(BORDO + SP + mal.espessura);
var mlat = p0.alpendre.malha_lateral, xPosteLat = pil.centros_x.reduce(function (m, x) { return Math.abs(x - mlat.x[1]) < Math.abs(m - mlat.x[1]) ? x : m; });
var malhaLateralX = [r4(xPosteLat - SP / 2 - (mlat.x[1] - mlat.x[0])), r4(xPosteLat - SP / 2)];

/* Piso 0, frente direita: a folha 2 dá as divisões, que são o espelho exato das do T1 da frente (quarto, instalação
   sanitária, arrumo e corete). As divisórias e a corete vêm desse espelho (x para -x), sem o septo e o remate da cozinha,
   que no piso 0 não estão medidos. Por validar com o projeto. */
var t1f = G.fracoes.piso_tipo.fracoes.filter(function (f) { return f.id === 'T1-frente'; })[0];
function espelho(p) { return p.map(function (q) { return [r(-q[0]), r(q[1])]; }); }
var fdParedes = t1f.paredes_interiores.filter(function (w) { return !/septo|remate|entre-fracoes/.test(w.id); })
  .map(function (w) { return {a: [r(-w.a[0]), r(w.a[1])], b: [r(-w.b[0]), r(w.b[1])], e: r(w.espessura)}; });
var fdTecnicos = (t1f.espacos_tecnicos || []).map(function (d) { return espelho(d.poligono); });

/* Piso 0, frente direita: portas interiores e mobiliário desenhados na folha 2, sem polígonos próprios no JSON mestre.
   Só os usa o mobiliário do módulo (fracoes(0) continua sem eles, para as plantas ficarem como estão). Por validar.
   - Portas interiores e louças: espelho das do T1 da frente, como as divisões.
   - Cozinha: a do T1 da frente espelhada e encostada à face da parede do átrio; tem de coincidir com a zona de cozinha
     que o JSON mestre dá na nota da sala.
   - Porta de entrada: a do JSON mestre, na parede do átrio.
   - Armário de entrada: lido nos vetores da folha 2 (1,63 x 0,225 m, quatro portas viradas para -z, encostado ao remate da cozinha). */
var t1fMoveis = moveis('T1-frente');
var COZ = ['máquina de lavar roupa', 'lava-loiça', 'bancada', 'placa', 'frigorífico'];
var notaCoz = fd.divisoes.filter(function (d) { return /sala/.test(d.nome); })[0].nota;
var zonaCoz = JSON.parse(/\[\[.*\]\]/.exec(notaCoz)[0]), xZona = Math.min.apply(null, zonaCoz.map(function (q) { return q[0]; }));
var cozEsp = t1fMoveis.filter(function (m) { return COZ.indexOf(m.n) >= 0; }).map(function (m) { return {n: m.n, p: espelho(m.p)}; });
var dxCoz = xZona - Math.min.apply(null, [].concat.apply([], cozEsp.map(function (m) { return m.p.map(function (q) { return q[0]; }); })));
cozEsp.forEach(function (m) { m.p = m.p.map(function (q) { return [r(q[0] + dxCoz), q[1]]; }); });
(function () {
  var todos = [].concat.apply([], cozEsp.map(function (m) { return m.p; })), zz = [].concat.apply([], [zonaCoz]);
  ['min', 'max'].forEach(function (f) {
    [0, 1].forEach(function (i) {
      var a = Math[f].apply(null, todos.map(function (q) { return q[i]; })), b = Math[f].apply(null, zz.map(function (q) { return q[i]; }));
      if (Math.abs(a - b) > 0.002) throw new Error('cozinha do piso 0 fora da zona do JSON mestre');
    });
  });
})();
var fdMoveis = cozEsp
  .concat([{n: 'armário de entrada', p: [[1.625, 2.79], [3.255, 2.79], [3.255, 3.015], [1.625, 3.015]]}])
  .concat(t1fMoveis.filter(function (m) { return COZ.indexOf(m.n) < 0 && m.n !== 'armário de entrada'; }).map(function (m) {
    return m.c ? {n: m.n, c: [r(-m.c[0]), m.c[1]], r: m.r} : {n: m.n, p: espelho(m.p)};
  }));
var fdPortas = t1f.portas_interiores.map(function (p) {
  return {c: [r(-p.centro[0]), r(p.centro[1])], l: r(p.largura_livre), eixo: /paralela a x/.test(p.parede) ? 'x' : 'z', para: p.para};
});
var fdEntrada = {c: [r(fd.porta_entrada.centro[0]), r(fd.porta_entrada.centro[1])], l: r(fd.porta_entrada.largura_livre), eixo: 'z',
  dobradica: [r(fd.porta_entrada.dobradica[0]), r(fd.porta_entrada.dobradica[1])]};
var D = {
  versao: G.meta.versao,
  fonte: 'projeto de arquitetura, folhas 2 a 16',
  niveis: {pp: N.pe_direito_piso_a_piso, laje: N.laje.espessura_total_pavimento_a_teto_estrutural, teto: N.teto.teto_falso_altura_livre,
    sobLaje: N.teto.face_inferior_laje, cobBase: N.cobertura.laje_estrutural_face_inferior, cobTopo: N.cobertura.laje_estrutural_topo,
    cumeeira: N.cobertura.acabamento_cumeeira_z0, caleira: N.cobertura.acabamento_junto_caleiras, topo: N.empenas_topo, terreno: N.terreno_exterior_na_base_da_rampa},
  pegada: {x: 9.8, z: BORDO, malhaZ: zMalha},
  interior: {x: 9.6, z: 7.645, faceInt: r(7.645 - c.espessura_parede)},
  empenas: {x: [9.6, 9.8], juntas: G.estrutura.empenas[0].juntas_verticais_z},
  central: {x: [G.estrutura.parede_central.x0, G.estrutura.parede_central.x1], trocos: G.estrutura.parede_central['troços'].map(function (t) { return [t.z0, t.z1]; })},
  juntasLaje: G.estrutura.lajes.juntas_z,
  lados: {T1: [c.paredes_brancas_recuadas[0].x0, c.paredes_brancas_recuadas[0].x1], T2: [c.paredes_brancas_recuadas[1].x0, c.paredes_brancas_recuadas[1].x1]},
  vaos: c.vaos_por_piso.map(function (v) { return [v.x0, v.x1]; }),
  verga: c.vaos_por_piso[0].verga,
  pilaretes: {x: pil.centros_x, z: zPoste, zDesenhado: Math.abs(pil.z_centro[1]), seccao: SP, seccaoDesenhada: pil.seccao_desenhada, base: pil.base, topo: pil.topo},
  malha: {z: zMalha, zDesenhado: mal.plano_z_exterior, e: mal.espessura, banda: mal.bandas_por_piso.relativo_ao_pavimento, cobertura: mal.banda_cobertura,
    extensoes: mal.extensao_x_por_banda, piso0SemMalha: mal.piso0_frente_sem_malha_x},
  nucleo: {
    caixa: pol(nu.envolvente.poligono),
    elevador: {ext: pol(nu.elevador.caixa_exterior), int: pol(nu.elevador.caixa_interior), porta: [nu.elevador.porta.z0, nu.elevador.porta.z1]},
    escada: {ext: pol(nu.escada.caixa_exterior), int: pol(nu.escada.caixa_interior), lancos: nu.escada.lancos.map(function (l) { return pol(l.poligono); }),
      degraus: nu.escada.degraus_por_lanco, guarda: pol(nu.escada.guarda_central), porta: [nu.escada.porta.z0, nu.escada.porta.z1]},
    patamar: pol(nu.patamar.poligono),
    paredesPatamar: nu.patamar.paredes.map(function (w) { return {x: [w.x0, w.x1], z: [w.z0, w.z1]}; }),
    portas: nu.portas_fracoes.map(function (p) { return {fracao: p.fracao, x: [p.x0, p.x1], z: r(p.centro[1])}; })
  },
  fracoes: fr,
  piso0: {
    atrio: pol(p0.atrio.poligono),
    paredeAtrio: {x: [p0.atrio.parede_atrio_fracao.x0, p0.atrio.parede_atrio_fracao.x1], z: [p0.atrio.parede_atrio_fracao.z0, p0.atrio.parede_atrio_fracao.z1]},
    armarios: pol(p0.atrio.armarios.poligono),
    porta: {x: [p0.porta_entrada.x0, p0.porta_entrada.x1], verga: p0.porta_entrada.verga},
    alpendre: pol(p0.alpendre.poligono),
    malhaLateral: {x: malhaLateralX, z: mlat.z},
    postesInterrompidos: p0.alpendre.pilaretes_interrompidos_x,
    patamar: {p: pol(ex.patamar.poligono), y: ex.patamar.cota_superior},
    degrau: {p: pol(ex.degrau.poligono), y: ex.degrau.cota_superior},
    rampa: {p: pol(ex.rampa.poligono), y: [ex.rampa.cota_inicio, ex.rampa.cota_fim]},
    fracaoFrenteDireita: {id: fd.id, tipoDesenhado: 'T1', tipoCliente: 'T2', estado: fd.estado, contorno: pol(fd.contorno),
      divisoes: fd.divisoes.map(function (d) { return {id: d.id, nome: d.nome, tipo: tipoDiv(d.nome), p: pol(d.poligono), area: d.area_calculada}; }),
      paredes: fdParedes, tecnicos: fdTecnicos, paredesEstado: 'espelho do T1 da frente, por validar',
      vaos: fd.vaos_fachada.map(function (v) { return [r(v.x0), r(v.x1)]; }), varanda: pol(fd.varanda.poligono),
      portasDerivadas: fdPortas, portaEntrada: fdEntrada, moveisDerivados: fdMoveis}
  },
  cobertura: {caleiras: G.cobertura.pendentes.caleiras.map(function (q) { return [q.z0, q.z1]; }), elementoNucleo: pol(G.cobertura.nucleo_acima_da_cobertura.elemento_folha6)},
  areas: areas
};

var txt = fs.readFileSync(destino, 'utf8');
/* O comentário de abertura não nomeia caminhos internos, porque docs/ é público; o marcador antigo ainda é reconhecido */
var ini = '/* DADOS: início (gerado a partir da geometria mestre, não editar à mão; ver a documentação do projeto) */', fim = '/* DADOS: fim */';
var antigo = '/* DADOS: início (gerado por tools/geometria/gerar.js, não editar à mão) */';
var a = txt.indexOf(ini) >= 0 ? txt.indexOf(ini) : txt.indexOf(antigo), b = txt.indexOf(fim);
if (a < 0 || b < 0) throw new Error('marcadores DADOS em falta em docs/geometria.js');
var bloco = ini + '\n  var D = ' + JSON.stringify(D) + ';\n  ' + fim;
fs.writeFileSync(destino, txt.slice(0, a) + bloco + txt.slice(b + fim.length));
console.log('docs/geometria.js: ' + JSON.stringify(D).length + ' bytes de dados, ' + fr.length + ' frações');
