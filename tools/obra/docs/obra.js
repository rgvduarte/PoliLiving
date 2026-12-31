/* A obra para a qual se geram os documentos técnicos. Escolhe-se com a variável de ambiente POLI_OBRA:
     (sem variável)   um edifício genérico, como até 30 de dezembro de 2026 (trabalho/documentos/)
     pereiras         Rua Quinta dos Pereiras, Pombal: dois blocos iguais, fachada em painel Baupanel, frente a poente
     misericordia     Travessa da Misericórdia, Pombal: três blocos iguais, fachada em betão pré-fabricado de 0,20 m, frente a nascente
   Cada bloco é o edifício da geometria mestre (16 frações). Orientação e cota lidas das plantas de implantação publicadas em
   dezembro de 2026 (a entrada de cada bloco virada ao pátio ou à rua); confirmam-se no projeto de execução. */
'use strict';
const path = require('path');
const RAIZ = path.resolve(__dirname, '../../..');
const OBRAS = {
  edificio: { id: 'edificio', blocos: 1, fachada: 'A', frente: 'S', tras: 'N', altitude: 80, pasta: 'trabalho/documentos', prefixo: 'PoliLiving-', capas: 'docs/obra-pombal-7f3k/media', terreno: null, local: 'Pombal' },
  pereiras: { id: 'pereiras', blocos: 2, fachada: 'A', frente: 'W', tras: 'E', altitude: 80, pasta: 'trabalho/documentos/rua-quinta-dos-pereiras', prefixo: 'PoliLiving-Rua-Quinta-dos-Pereiras-', capas: 'docs/obra-pombal-7f3k/media', terreno: 'Rua Quinta dos Pereiras', local: 'Rua Quinta dos Pereiras, Pombal', imgTerreno: 'terreno-2-g.webp' },
  misericordia: { id: 'misericordia', blocos: 3, fachada: 'B', frente: 'E', tras: 'W', altitude: 104, pasta: 'trabalho/documentos/travessa-da-misericordia', prefixo: 'PoliLiving-Travessa-da-Misericordia-', capas: 'docs/obra-pombal-b-7f3k/ficheiros/media', terreno: 'Travessa da Misericórdia', local: 'Travessa da Misericórdia, Pombal', imgTerreno: 'terreno-1-g.webp' },
};
const id = process.env.POLI_OBRA || 'edificio';
if (!OBRAS[id]) throw new Error(`POLI_OBRA desconhecida: ${id} (pereiras, misericordia ou vazio)`);
const O = { ...OBRAS[id] };
const PONTOS = { N: 'norte', S: 'sul', E: 'nascente', W: 'poente' };
const EXTENSO = { 1: 'um', 2: 'dois', 3: 'três', 4: 'quatro' };
O.casas = 16 * O.blocos; O.T1 = 9 * O.blocos; O.T2 = 7 * O.blocos;
O.reh = { varianteB: O.fachada === 'B', frente: O.frente, tras: O.tras, altitude: O.altitude };
O.fachadaNome = O.fachada === 'B' ? 'painel de betão pré-fabricado de 0,20 m com isolamento pelo interior' : 'painel Baupanel';
O.fachadaCurta = O.fachada === 'B' ? 'betão pré-fabricado' : 'Baupanel';
O.blocosTexto = O.blocos === 1 ? 'um edifício' : `${EXTENSO[O.blocos]} blocos iguais`;
O.blocosMai = O.blocosTexto[0].toUpperCase() + O.blocosTexto.slice(1);
O.nBlocos = `${O.blocos} blocos`;
O.onde = O.terreno ? `no terreno da ${O.terreno}, em Pombal` : 'em Pombal';
O.empenas = 'NS'.includes(O.frente) ? 'a nascente e a poente' : 'a norte e a sul';
O.orientacao = `Fachada da frente, com a entrada, a ${PONTOS[O.frente]}; fachada de tardoz a ${PONTOS[O.tras]}; empenas ${O.empenas}`;
O.titulo = s => O.terreno ? `${s}: ${O.terreno}` : `${s} de um edifício`;
O.ficheiro = nome => path.join(RAIZ, O.pasta, O.prefixo + nome);
O.capa = nome => path.join(RAIZ, O.capas, nome);
O.porBloco = O.blocos > 1 ? ' por bloco' : '';
module.exports = O;
