#!/usr/bin/env node
/* Exporta a geometria de docs/geometria.js para JSON, para a cena 3D da obra (tools/obra/base.py).
   Uso: node tools/obra/exportar-geometria.js [ficheiro de saída]
   Sem ficheiro, escreve em $POLI_OBRA/geo.json ou, se a variável não existir, em tools/obra/.trabalho/geo.json (fora do git).
   Metros. x ao longo das fachadas com varandas, y para cima, z positivo para a frente da entrada.
   Conteúdo: caixas (o edifício), mob (o mobiliário dos quatro pisos), niveis, areas e dados (medidas do projeto que as
   caixas não trazem: vãos, portas interiores, núcleo, juntas das lajes, caleiras). */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var raiz = path.join(__dirname, '..', '..');
var saida = process.argv[2] || path.join(process.env.POLI_OBRA || path.join(__dirname, '.trabalho'), 'geo.json');
var ctx = {};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(raiz, 'docs', 'geometria.js'), 'utf8'), ctx);
var G = ctx.POLI_GEO;
var mob = [0, 1, 2, 3].reduce(function (l, n) { return l.concat(G.mobiliario(n)); }, []);
var geo = {caixas: G.caixas(), mob: mob, niveis: G.niveis, areas: G.areas, dados: G.dados};
fs.mkdirSync(path.dirname(path.resolve(saida)), {recursive: true});
fs.writeFileSync(saida, JSON.stringify(geo));
console.log(saida + ': ' + geo.caixas.length + ' caixas, ' + mob.length + ' peças de mobiliário');
