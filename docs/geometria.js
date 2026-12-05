/* Geometria do edifício-tipo PoliLiving, lida do projeto de arquitetura (folhas 2 a 16, escala 1:100).
   Metros. Origem no centro da pegada estrutural, ao nível do pavimento acabado do piso 0.
   x ao longo das fachadas com varandas: T1 do lado negativo, T2 do lado positivo.
   z perpendicular, positivo para a fachada da entrada (frente); negativo para o tardoz. y para cima.
   A landing e a plataforma leem só daqui. Os dados vêm de handoff/v2/geometria/geometria-mestre.json
   (pressupostos em pressupostos.md) e são regenerados com node tools/geometria/gerar.js. */
var POLI_GEO = (function () {
  'use strict';
  /* DADOS: início (gerado por tools/geometria/gerar.js, não editar à mão) */
  var D = {"versao":"1.0","fonte":"projeto de arquitetura, folhas 2 a 16","niveis":{"pp":3.24,"laje":0.33,"teto":2.7,"sobLaje":2.91,"cobBase":12.63,"cobTopo":12.88,"cumeeira":13.42,"caleira":13.15,"topo":13.98,"terreno":-0.37},"pegada":{"x":9.8,"z":8.8,"malhaZ":8.895},"interior":{"x":9.6,"z":7.645,"faceInt":7.315},"empenas":{"x":[9.6,9.8],"juntas":[-8.8,-6.2,-3.8,-1.4,1.4,3.8,6.2,8.8]},"central":{"x":[-1.6,-1.4],"trocos":[[-8.8,-1.4],[1.4,8.8]]},"juntasLaje":[-8.8,-7.6,-7.4,-6.2,-5,-3.8,-2.6,-1.4,1.4,2.6,3.8,5,6.2,7.4,7.6,8.8],"lados":{"T1":[-9.6,-1.6],"T2":[-1.4,9.6]},"vaos":[[-7.6,-6.7],[-4.615,-3.715],[-3.2,-2.3],[-0.7,0.2],[0.7,1.6],[3.7,4.6],[6.7,7.6]],"verga":2.6,"pilaretes":{"x":[-9.6,-8.6,-7.6,-6.6,-5.6,-4.6,-3.6,-2.6,-1.6,-1.4,-0.4,0.6,1.6,2.6,3.6,4.6,5.6,6.6,7.6,8.6,9.6],"z":8.8325,"zDesenhado":8.825,"seccao":0.065,"seccaoDesenhada":0.05,"base":-0.205,"topo":13.98},"malha":{"z":8.895,"zDesenhado":8.88,"e":0.03,"banda":[-0.48,1.02],"cobertura":[12.48,13.98],"extensoes":[[-9.6,-1.6],[-1.4,9.6]],"piso0SemMalha":[-1.4,1.6]},"nucleo":{"caixa":[[-5.3,-1.4],[5.3,-1.4],[5.3,1.4],[-5.3,1.4]],"elevador":{"ext":[[-5.3,-1.4],[-2.9,-1.4],[-2.9,1.4],[-5.3,1.4]],"int":[[-5.1,-1.2],[-3.1,-1.2],[-3.1,1.2],[-5.1,1.2]],"porta":[-0.425,0.425]},"escada":{"ext":[[-0.1,-1.4],[5.3,-1.4],[5.3,1.4],[-0.1,1.4]],"int":[[0.1,-1.2],[5.1,-1.2],[5.1,1.2],[0.1,1.2]],"lancos":[[[1.66,-1.2],[3.9,-1.2],[3.9,0],[1.66,0]],[[1.66,0],[3.9,0],[3.9,1.2],[1.66,1.2]]],"degraus":8,"guarda":[[1.68,-0.09],[3.88,-0.09],[3.88,0.09],[1.68,0.09]],"porta":[0.175,1.075]},"patamar":[[-2.9,-1.19],[-0.1,-1.19],[-0.1,1.19],[-2.9,1.19]],"paredesPatamar":[{"x":[-2.9,-0.1],"z":[-1.4,-1.19]},{"x":[-2.9,-0.1],"z":[1.19,1.4]}],"portas":[{"fracao":"T1-tras","x":[-2.775,-1.875],"z":-1.295},{"fracao":"T2-tras","x":[-1.125,-0.225],"z":-1.295},{"fracao":"T1-frente","x":[-2.775,-1.875],"z":1.295},{"fracao":"T2-frente","x":[-1.125,-0.225],"z":1.295}]},"fracoes":[{"id":"T1-tras","tipo":"T1","lado":"tras","contorno":[[-9.6,-7.315],[-1.6,-7.315],[-1.6,-1.4],[-5.3,-1.4],[-5.3,0],[-9.6,0]],"divisoes":[{"id":"T1-tras-quarto","nome":"quarto","tipo":"quarto","p":[[-9.6,-7.315],[-6.6,-7.315],[-6.6,-2.6],[-9.6,-2.6]],"area":14.14},{"id":"T1-tras-is","nome":"instalação sanitária acessível","tipo":"is","p":[[-9.6,-2.5],[-7.815,-2.5],[-7.815,-0.105],[-9.6,-0.105]],"area":4.28},{"id":"T1-tras-arrumo","nome":"arrumo","tipo":"arrumo","p":[[-6.9,-1.3],[-5.3,-1.3],[-5.3,-0.105],[-6.9,-0.105]],"area":1.91},{"id":"T1-tras-sala-cozinha","nome":"sala, cozinha e entrada (espaço contínuo)","tipo":"sala","p":[[-6.5,-7.315],[-1.6,-7.315],[-1.6,-1.4],[-7.7,-1.4],[-7.7,-2.5],[-6.5,-2.5]],"area":29.84}],"tecnicos":[[[-7.785,-1.285],[-7.015,-1.285],[-7.015,-0.285],[-7.785,-0.285]],[[-7.7,-0.185],[-7,-0.185],[-7,0],[-7.7,0]]],"paredes":[{"a":[-9.6,-2.55],"b":[-7.575,-2.55],"e":0.1},{"a":[-6.725,-2.55],"b":[-6.5,-2.55],"e":0.1},{"a":[-6.55,-7.315],"b":[-6.55,-2.5],"e":0.1},{"a":[-7.757,-2.5],"b":[-7.757,-2.375],"e":0.115},{"a":[-7.757,-1.525],"b":[-7.757,-1.3],"e":0.115},{"a":[-7.7,-1.35],"b":[-6.275,-1.35],"e":0.1},{"a":[-5.425,-1.35],"b":[-5.3,-1.35],"e":0.1},{"a":[-6.95,-1.3],"b":[-6.95,-0.105],"e":0.1},{"a":[-7.8,-1.3],"b":[-7.8,-0.105],"e":0.03},{"a":[-3.45,-6.2],"b":[-3.45,-2.5],"e":0.1},{"a":[-2.5,-3.08],"b":[-1.6,-3.08],"e":0.1},{"a":[-9.6,0],"b":[-5.3,0],"e":0.21}],"portas":[{"c":[-7.15,-2.55],"l":0.85,"eixo":"x","para":"quarto"},{"c":[-7.757,-1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[-5.85,-1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"vaos":[[-7.6,-6.7],[-4.615,-3.715],[-3.2,-2.3]],"varanda":[[-9.6,-8.8],[-1.6,-8.8],[-1.6,-7.645],[-9.6,-7.645]],"moveis":[{"n":"máquina de lavar roupa","p":[[-2.2,-7.315],[-1.6,-7.315],[-1.6,-6.715],[-2.2,-6.715]]},{"n":"lava-loiça","p":[[-2.2,-6.715],[-1.6,-6.715],[-1.6,-5.515],[-2.2,-5.515]]},{"n":"bancada","p":[[-2.2,-5.515],[-1.6,-5.515],[-1.6,-4.915],[-2.2,-4.915]]},{"n":"placa","p":[[-2.2,-4.915],[-1.6,-4.915],[-1.6,-4.315],[-2.2,-4.315]]},{"n":"bancada","p":[[-2.2,-4.315],[-1.6,-4.315],[-1.6,-3.715],[-2.2,-3.715]]},{"n":"frigorífico","p":[[-2.2,-3.715],[-1.6,-3.715],[-1.6,-3.115],[-2.2,-3.115]]},{"n":"armário de entrada","p":[[-1.805,-3.03],[-1.6,-3.03],[-1.6,-1.4],[-1.805,-1.4]]},{"n":"bancada de lavatório","p":[[-9.6,-2.5],[-9.15,-2.5],[-9.15,-1.4],[-9.6,-1.4]]},{"n":"lavatório","c":[-9.353,-1.953],"r":0.2},{"n":"sanita","p":[[-9.318,-0.634],[-8.951,-0.634],[-8.951,-0.12],[-9.318,-0.12]]},{"n":"círculo de rotação","c":[-8.574,-1.188],"r":0.75}]},{"id":"T2-tras","tipo":"T2","lado":"tras","contorno":[[-1.4,-7.315],[9.6,-7.315],[9.6,0],[5.3,0],[5.3,-1.4],[-1.4,-1.4]],"divisoes":[{"id":"T2-tras-quarto-a","nome":"quarto (junto à empena)","tipo":"quarto","p":[[6.6,-7.315],[9.6,-7.315],[9.6,-2.6],[6.6,-2.6]],"area":14.15},{"id":"T2-tras-quarto-b","nome":"quarto (central)","tipo":"quarto","p":[[3.6,-7.315],[6.5,-7.315],[6.5,-2.6],[3.6,-2.6]],"area":13.67},{"id":"T2-tras-is","nome":"instalação sanitária acessível","tipo":"is","p":[[7.815,-2.5],[9.6,-2.5],[9.6,-0.105],[7.815,-0.105]],"area":4.28},{"id":"T2-tras-arrumo","nome":"arrumo","tipo":"arrumo","p":[[5.3,-1.3],[6.9,-1.3],[6.9,-0.105],[5.3,-0.105]],"area":1.91},{"id":"T2-tras-sala-cozinha","nome":"sala, cozinha, entrada e corredor (espaço contínuo)","tipo":"sala","p":[[-1.4,-7.315],[3.5,-7.315],[3.5,-2.5],[7.7,-2.5],[7.7,-1.4],[-1.4,-1.4]],"area":33.14}],"tecnicos":[[[7.015,-1.285],[7.785,-1.285],[7.785,-0.285],[7.015,-0.285]],[[7,-0.185],[7.7,-0.185],[7.7,0],[7,0]]],"paredes":[{"a":[3.55,-7.315],"b":[3.55,-2.5],"e":0.1},{"a":[6.55,-7.315],"b":[6.55,-2.6],"e":0.1},{"a":[3.5,-2.55],"b":[3.725,-2.55],"e":0.1},{"a":[4.575,-2.55],"b":[6.725,-2.55],"e":0.1},{"a":[7.575,-2.55],"b":[9.6,-2.55],"e":0.1},{"a":[7.758,-2.5],"b":[7.758,-2.375],"e":0.115},{"a":[7.758,-1.525],"b":[7.758,-1.3],"e":0.115},{"a":[5.3,-1.35],"b":[5.425,-1.35],"e":0.1},{"a":[6.275,-1.35],"b":[7.7,-1.35],"e":0.1},{"a":[6.95,-1.3],"b":[6.95,-0.105],"e":0.1},{"a":[7.8,-1.3],"b":[7.8,-0.105],"e":0.03},{"a":[0.45,-6.2],"b":[0.45,-2.5],"e":0.1},{"a":[-1.4,-3.08],"b":[-0.5,-3.08],"e":0.1},{"a":[5.3,0],"b":[9.6,0],"e":0.21}],"portas":[{"c":[4.15,-2.55],"l":0.85,"eixo":"x","para":"quarto central"},{"c":[7.15,-2.55],"l":0.85,"eixo":"x","para":"quarto junto à empena"},{"c":[7.758,-1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[5.85,-1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"vaos":[[-0.7,0.2],[0.7,1.6],[3.7,4.6],[6.7,7.6]],"varanda":[[-1.4,-8.8],[9.6,-8.8],[9.6,-7.645],[-1.4,-7.645]],"moveis":[{"n":"máquina de lavar roupa","p":[[-1.4,-7.315],[-0.8,-7.315],[-0.8,-6.715],[-1.4,-6.715]]},{"n":"lava-loiça","p":[[-1.4,-6.715],[-0.8,-6.715],[-0.8,-5.515],[-1.4,-5.515]]},{"n":"bancada","p":[[-1.4,-5.515],[-0.8,-5.515],[-0.8,-4.915],[-1.4,-4.915]]},{"n":"placa","p":[[-1.4,-4.915],[-0.8,-4.915],[-0.8,-4.315],[-1.4,-4.315]]},{"n":"bancada","p":[[-1.4,-4.315],[-0.8,-4.315],[-0.8,-3.715],[-1.4,-3.715]]},{"n":"frigorífico","p":[[-1.4,-3.715],[-0.8,-3.715],[-0.8,-3.115],[-1.4,-3.115]]},{"n":"armário de entrada","p":[[-1.4,-3.03],[-1.195,-3.03],[-1.195,-1.4],[-1.4,-1.4]]},{"n":"bancada de lavatório","p":[[9.15,-2.485],[9.6,-2.485],[9.6,-1.385],[9.15,-1.385]]},{"n":"lavatório","c":[9.353,-1.953],"r":0.2},{"n":"sanita","p":[[8.951,-0.634],[9.318,-0.634],[9.318,-0.12],[8.951,-0.12]]},{"n":"círculo de rotação","c":[8.574,-1.188],"r":0.75}]},{"id":"T1-frente","tipo":"T1","lado":"frente","contorno":[[-9.6,0],[-5.3,0],[-5.3,1.4],[-1.6,1.4],[-1.6,7.315],[-9.6,7.315]],"divisoes":[{"id":"T1-frente-quarto","nome":"quarto","tipo":"quarto","p":[[-9.6,2.6],[-6.6,2.6],[-6.6,7.315],[-9.6,7.315]],"area":14.14},{"id":"T1-frente-is","nome":"instalação sanitária acessível","tipo":"is","p":[[-9.6,0.105],[-7.815,0.105],[-7.815,2.5],[-9.6,2.5]],"area":4.28},{"id":"T1-frente-arrumo","nome":"arrumo","tipo":"arrumo","p":[[-6.9,0.105],[-5.3,0.105],[-5.3,1.3],[-6.9,1.3]],"area":1.91},{"id":"T1-frente-sala-cozinha","nome":"sala, cozinha e entrada (espaço contínuo)","tipo":"sala","p":[[-6.5,2.5],[-7.7,2.5],[-7.7,1.4],[-1.6,1.4],[-1.6,7.315],[-6.5,7.315]],"area":29.84}],"tecnicos":[[[-7.785,0.285],[-7.015,0.285],[-7.015,1.285],[-7.785,1.285]],[[-7.7,0],[-7,0],[-7,0.185],[-7.7,0.185]]],"paredes":[{"a":[-9.6,2.55],"b":[-7.575,2.55],"e":0.1},{"a":[-6.725,2.55],"b":[-6.5,2.55],"e":0.1},{"a":[-6.55,2.5],"b":[-6.55,7.315],"e":0.1},{"a":[-7.757,2.375],"b":[-7.757,2.5],"e":0.115},{"a":[-7.757,1.3],"b":[-7.757,1.525],"e":0.115},{"a":[-7.7,1.35],"b":[-6.275,1.35],"e":0.1},{"a":[-5.425,1.35],"b":[-5.3,1.35],"e":0.1},{"a":[-6.95,0.105],"b":[-6.95,1.3],"e":0.1},{"a":[-7.8,0.105],"b":[-7.8,1.3],"e":0.03},{"a":[-3.45,2.5],"b":[-3.45,6.2],"e":0.1},{"a":[-2.5,3.08],"b":[-1.6,3.08],"e":0.1},{"a":[-9.6,0],"b":[-5.3,0],"e":0.21}],"portas":[{"c":[-7.15,2.55],"l":0.85,"eixo":"x","para":"quarto"},{"c":[-7.757,1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[-5.85,1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"vaos":[[-7.6,-6.7],[-4.615,-3.715],[-3.2,-2.3]],"varanda":[[-9.6,7.645],[-1.6,7.645],[-1.6,8.8],[-9.6,8.8]],"moveis":[{"n":"máquina de lavar roupa","p":[[-2.2,6.715],[-1.6,6.715],[-1.6,7.315],[-2.2,7.315]]},{"n":"lava-loiça","p":[[-2.2,5.515],[-1.6,5.515],[-1.6,6.715],[-2.2,6.715]]},{"n":"bancada","p":[[-2.2,4.915],[-1.6,4.915],[-1.6,5.515],[-2.2,5.515]]},{"n":"placa","p":[[-2.2,4.315],[-1.6,4.315],[-1.6,4.915],[-2.2,4.915]]},{"n":"bancada","p":[[-2.2,3.715],[-1.6,3.715],[-1.6,4.315],[-2.2,4.315]]},{"n":"frigorífico","p":[[-2.2,3.115],[-1.6,3.115],[-1.6,3.715],[-2.2,3.715]]},{"n":"armário de entrada","p":[[-1.805,1.4],[-1.6,1.4],[-1.6,3.03],[-1.805,3.03]]},{"n":"bancada de lavatório","p":[[-9.6,1.4],[-9.15,1.4],[-9.15,2.5],[-9.6,2.5]]},{"n":"lavatório","c":[-9.353,1.953],"r":0.2},{"n":"sanita","p":[[-9.318,0.12],[-8.951,0.12],[-8.951,0.634],[-9.318,0.634]]},{"n":"círculo de rotação","c":[-8.574,1.188],"r":0.75}]},{"id":"T2-frente","tipo":"T2","lado":"frente","contorno":[[-1.4,1.4],[5.3,1.4],[5.3,0],[9.6,0],[9.6,7.315],[-1.4,7.315]],"divisoes":[{"id":"T2-frente-quarto-a","nome":"quarto (junto à empena)","tipo":"quarto","p":[[6.6,2.6],[9.6,2.6],[9.6,7.315],[6.6,7.315]],"area":14.15},{"id":"T2-frente-quarto-b","nome":"quarto (central)","tipo":"quarto","p":[[3.6,2.6],[6.5,2.6],[6.5,7.315],[3.6,7.315]],"area":13.67},{"id":"T2-frente-is","nome":"instalação sanitária acessível","tipo":"is","p":[[7.815,0.105],[9.6,0.105],[9.6,2.5],[7.815,2.5]],"area":4.28},{"id":"T2-frente-arrumo","nome":"arrumo","tipo":"arrumo","p":[[5.3,0.105],[6.9,0.105],[6.9,1.3],[5.3,1.3]],"area":1.91},{"id":"T2-frente-sala-cozinha","nome":"sala, cozinha, entrada e corredor (espaço contínuo)","tipo":"sala","p":[[-1.4,1.4],[7.7,1.4],[7.7,2.5],[3.5,2.5],[3.5,7.315],[-1.4,7.315]],"area":33.14}],"tecnicos":[[[7.015,0.285],[7.785,0.285],[7.785,1.285],[7.015,1.285]],[[7,0],[7.7,0],[7.7,0.185],[7,0.185]]],"paredes":[{"a":[3.55,2.5],"b":[3.55,7.315],"e":0.1},{"a":[6.55,2.6],"b":[6.55,7.315],"e":0.1},{"a":[3.5,2.55],"b":[3.725,2.55],"e":0.1},{"a":[4.575,2.55],"b":[6.725,2.55],"e":0.1},{"a":[7.575,2.55],"b":[9.6,2.55],"e":0.1},{"a":[7.758,2.375],"b":[7.758,2.5],"e":0.115},{"a":[7.758,1.3],"b":[7.758,1.525],"e":0.115},{"a":[5.3,1.35],"b":[5.425,1.35],"e":0.1},{"a":[6.275,1.35],"b":[7.7,1.35],"e":0.1},{"a":[6.95,0.105],"b":[6.95,1.3],"e":0.1},{"a":[7.8,0.105],"b":[7.8,1.3],"e":0.03},{"a":[0.45,2.5],"b":[0.45,6.2],"e":0.1},{"a":[-1.4,3.08],"b":[-0.5,3.08],"e":0.1},{"a":[5.3,0],"b":[9.6,0],"e":0.21}],"portas":[{"c":[4.15,2.55],"l":0.85,"eixo":"x","para":"quarto central"},{"c":[7.15,2.55],"l":0.85,"eixo":"x","para":"quarto junto à empena"},{"c":[7.758,1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[5.85,1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"vaos":[[-0.7,0.2],[0.7,1.6],[3.7,4.6],[6.7,7.6]],"varanda":[[-1.4,7.645],[9.6,7.645],[9.6,8.8],[-1.4,8.8]],"moveis":[{"n":"máquina de lavar roupa","p":[[-1.4,6.715],[-0.8,6.715],[-0.8,7.315],[-1.4,7.315]]},{"n":"lava-loiça","p":[[-1.4,5.515],[-0.8,5.515],[-0.8,6.715],[-1.4,6.715]]},{"n":"bancada","p":[[-1.4,4.915],[-0.8,4.915],[-0.8,5.515],[-1.4,5.515]]},{"n":"placa","p":[[-1.4,4.315],[-0.8,4.315],[-0.8,4.915],[-1.4,4.915]]},{"n":"bancada","p":[[-1.4,3.715],[-0.8,3.715],[-0.8,4.315],[-1.4,4.315]]},{"n":"frigorífico","p":[[-1.4,3.115],[-0.8,3.115],[-0.8,3.715],[-1.4,3.715]]},{"n":"armário de entrada","p":[[-1.4,1.4],[-1.195,1.4],[-1.195,3.03],[-1.4,3.03]]},{"n":"bancada de lavatório","p":[[9.15,1.385],[9.6,1.385],[9.6,2.485],[9.15,2.485]]},{"n":"lavatório","c":[9.353,1.953],"r":0.2},{"n":"sanita","p":[[8.951,0.12],[9.318,0.12],[9.318,0.634],[8.951,0.634]]},{"n":"círculo de rotação","c":[8.574,1.188],"r":0.75}]}],"piso0":{"atrio":[[-2.9,-1.19],[-0.1,-1.19],[-0.1,1.4],[1.415,1.4],[1.415,7.315],[-1.4,7.315],[-1.4,1.4],[-1.85,1.4],[-1.85,1.19],[-2.9,1.19]],"paredeAtrio":{"x":[1.415,1.625],"z":[1.4,7.315]},"armarios":[[-1.4,4.055],[-0.8,4.055],[-0.8,7.315],[-1.4,7.315]],"porta":{"x":[-0.65,0.55],"verga":2.6},"alpendre":[[-1.4,7.645],[1.542,7.645],[1.542,8.8],[-1.4,8.8]],"malhaLateral":{"x":[1.5375,1.5675],"z":[7.833,8.833]},"postesInterrompidos":[-1.4,-0.4,0.6],"patamar":{"p":[[-0.8,8.8],[0.7,8.8],[0.7,10.3],[-0.8,10.3]],"y":-0.03},"degrau":{"p":[[-1.1,8.9],[-0.8,8.9],[-0.8,10.3],[-1.1,10.3]],"y":-0.2},"rampa":{"p":[[0.7,8.9],[6.7,8.9],[6.7,10.3],[0.7,10.3]],"y":[-0.03,-0.37]},"fracaoFrenteDireita":{"id":"P0-frente-direita","tipoDesenhado":"T1","tipoCliente":"T2","estado":"por validar","contorno":[[1.625,1.4],[5.3,1.4],[5.3,0.105],[9.6,0.105],[9.6,7.315],[1.625,7.315]],"divisoes":[{"id":"P0-frente-direita-sala-cozinha","nome":"sala, cozinha, entrada e corredor (espaço contínuo)","tipo":"sala","p":[[1.625,1.4],[7.7,1.4],[7.7,2.5],[6.5,2.5],[6.5,7.315],[1.625,7.315]],"area":29.99},{"id":"P0-frente-direita-quarto-a","nome":"quarto (junto à empena)","tipo":"quarto","p":[[6.6,2.6],[9.6,2.6],[9.6,7.315],[6.6,7.315]],"area":14.14},{"id":"P0-frente-direita-is","nome":"instalação sanitária acessível","tipo":"is","p":[[7.815,0.105],[9.6,0.105],[9.6,2.5],[7.815,2.5]],"area":4.28},{"id":"P0-frente-direita-arrumo","nome":"arrumo","tipo":"arrumo","p":[[5.3,0.105],[6.9,0.105],[6.9,1.3],[5.3,1.3]],"area":1.91}],"paredes":[{"a":[9.6,2.55],"b":[7.575,2.55],"e":0.1},{"a":[6.725,2.55],"b":[6.5,2.55],"e":0.1},{"a":[6.55,2.5],"b":[6.55,7.315],"e":0.1},{"a":[7.757,2.375],"b":[7.757,2.5],"e":0.115},{"a":[7.757,1.3],"b":[7.757,1.525],"e":0.115},{"a":[7.7,1.35],"b":[6.275,1.35],"e":0.1},{"a":[5.425,1.35],"b":[5.3,1.35],"e":0.1},{"a":[6.95,0.105],"b":[6.95,1.3],"e":0.1},{"a":[7.8,0.105],"b":[7.8,1.3],"e":0.03}],"tecnicos":[[[7.785,0.285],[7.015,0.285],[7.015,1.285],[7.785,1.285]],[[7.7,0],[7,0],[7,0.185],[7.7,0.185]]],"paredesEstado":"espelho do T1 da frente, por validar","vaos":[[3.7,4.6],[6.7,7.6]],"varanda":[[1.572,7.645],[9.6,7.645],[9.6,8.8],[1.572,8.8]]}},"cobertura":{"caleiras":[[8.37,8.72],[-8.72,-8.37]],"elementoNucleo":[[0.101,-1.099],[0.37,-1.099],[0.37,-0.461],[0.101,-0.461]]},"areas":{"T1":{"util":50.17,"bruta":65.22,"varanda":9.24,"cliente":65.71},"T2":{"util":67.15,"bruta":87.42,"varanda":12.71,"cliente":87.45}}};
  /* DADOS: fim */

  var N = D.niveis, RAD = Math.PI / 180;
  /* Pavimento acabado do piso n (0 a 3) e face inferior da laje que o suporta (n = 4 é a laje de cobertura) */
  function pavimento(n) { return n * N.pp; }
  function baseLaje(n) { return n * N.pp - N.laje; }

  function retangulo(p) {
    var xs = p.map(function (q) { return q[0]; }), zs = p.map(function (q) { return q[1]; });
    return {x: [Math.min.apply(null, xs), Math.max.apply(null, xs)], z: [Math.min.apply(null, zs), Math.max.apply(null, zs)]};
  }
  /* Parede dada por eixo (a, b) e espessura: caixa alinhada com x ou z */
  function paredeSeg(w) {
    var h = w.e / 2;
    if (Math.abs(w.a[0] - w.b[0]) < 1e-6) return {x: [w.a[0] - h, w.a[0] + h], z: [Math.min(w.a[1], w.b[1]), Math.max(w.a[1], w.b[1])]};
    return {x: [Math.min(w.a[0], w.b[0]), Math.max(w.a[0], w.b[0])], z: [w.a[1] - h, w.a[1] + h]};
  }
  /* Quatro paredes entre um retângulo exterior e um interior (caixas do elevador e da escada) */
  function anel(ext, int) {
    var E = retangulo(ext), I = retangulo(int);
    return [
      {x: [E.x[0], I.x[0]], z: E.z}, {x: [I.x[1], E.x[1]], z: E.z},
      {x: I.x, z: [E.z[0], I.z[0]]}, {x: I.x, z: [I.z[1], E.z[1]]}
    ];
  }
  function subtrair(seg, corte) {
    if (corte[1] <= seg[0] || corte[0] >= seg[1]) return [seg];
    var out = [];
    if (corte[0] > seg[0]) out.push([seg[0], corte[0]]);
    if (corte[1] < seg[1]) out.push([corte[1], seg[1]]);
    return out;
  }

  /* Frações de um piso: os pisos 1 a 3 são iguais; no piso 0 a fração da frente do lado T2 perde a faixa do átrio.
     Cada fração traz contorno, divisões, paredes interiores, portas, vãos, varanda e mobiliário (desenhado no projeto). */
  function fracoes(n) {
    return D.fracoes.map(function (f) {
      if (n === 0 && f.id === 'T2-frente') {
        var q = D.piso0.fracaoFrenteDireita;
        return {id: f.id, tipo: f.tipo, lado: f.lado, piso0: true, estado: q.estado, tipoDesenhado: q.tipoDesenhado,
          contorno: q.contorno, divisoes: q.divisoes, tecnicos: q.tecnicos, paredes: q.paredes, paredesEstado: q.paredesEstado, portas: [], vaos: q.vaos, varanda: q.varanda, moveis: []};
      }
      return f;
    });
  }
  /* Zona da fração em planta, da face da parede entre frações até ao bordo da varanda (para escolher no 3D) */
  function zona(f) {
    var zi = D.interior.faceInt, s = f.lado === 'frente' ? 1 : -1;
    return f.contorno.map(function (q) { return [q[0], Math.abs(Math.abs(q[1]) - zi) < 1e-3 ? s * D.pegada.z : q[1]]; });
  }

  /* Caixas do edifício. Cada caixa: id estável, grupo, papel (material), f (piso a que pertence, 4 = cobertura),
     parte (laje, paredes, empena ou poste), x, y, z em metros absolutos; lado nas empenas; alto nas peças de altura total
     (empenas e postes), que atravessam os pisos; rx ou rz em radianos quando a caixa roda em torno do seu centro. */
  function caixas() {
    var out = [], L = D.interior, M = D.malha, P = D.pilaretes, s = P.seccao / 2;
    function add(o) { out.push(o); }
    for (var n = 0; n <= 3; n++) {
      var B = pavimento(n), yW = [B, B + N.sobLaje];
      add({id: 'laje-p' + n, grupo: 'estrutura', papel: 'laje', f: n, parte: 'laje', x: [-L.x, L.x], y: [baseLaje(n), B], z: [-D.pegada.z, D.pegada.z]});
      [1, -1].forEach(function (lz) {
        var nome = lz > 0 ? 'frente' : 'tras', zf = lz > 0 ? [L.faceInt, L.z] : [-L.z, -L.faceInt], zv = lz > 0 ? [L.z, L.z + 0.03] : [-L.z - 0.03, -L.z];
        add({id: 'fachada-' + nome + '-p' + n, grupo: 'fachada', papel: 'parede', f: n, parte: 'paredes', x: [-L.x, L.x], y: yW, z: zf});
        var vaos = D.vaos;
        if (n === 0 && lz > 0) vaos = D.vaos.filter(function (v) { return v[1] < D.central.x[0]; }).concat(D.piso0.fracaoFrenteDireita.vaos);
        vaos.forEach(function (v, i) {
          add({id: 'vao-' + nome + '-p' + n + '-' + (i + 1), grupo: 'fachada', papel: 'janela', f: n, parte: 'paredes', x: [v[0], v[1]], y: [B, B + D.verga], z: zv});
        });
        if (n === 0 && lz > 0) add({id: 'porta-entrada', grupo: 'fachada', papel: 'janela', f: 0, parte: 'paredes', x: D.piso0.porta.x, y: [0, D.piso0.porta.verga], z: zv});
        /* Malha das varandas: bandas de 1,50 m por piso; no piso 0 da frente o alpendre da entrada fica aberto */
        var zm = lz > 0 ? [M.z - M.e, M.z] : [-M.z, -M.z + M.e];
        M.extensoes.forEach(function (ext, k) {
          var partes = n === 0 && lz > 0 ? subtrair(ext, M.piso0SemMalha) : [ext];
          partes.forEach(function (x, j) {
            add({id: 'malha-' + nome + '-p' + n + '-' + (k ? 'T2' : 'T1') + (j ? '-' + j : ''), grupo: 'fachada', papel: 'rede', f: n, parte: 'paredes', x: x, y: [B + M.banda[0], B + M.banda[1]], z: zm});
          });
        });
      });
      /* Malha lateral do alpendre: assenta na laje do piso 0 (a banda das fachadas desce abaixo do pavimento para tapar o bordo da laje) */
      if (n === 0) add({id: 'malha-alpendre', grupo: 'fachada', papel: 'rede', f: 0, parte: 'paredes', x: D.piso0.malhaLateral.x, y: [0, M.banda[1]], z: D.piso0.malhaLateral.z});
      /* Parede central pré-fabricada: aparece nas fachadas entre as varandas T1 e T2. Fica em dois troços por lado,
         interior e varanda, interrompida pela parede de fachada que passa à frente dela */
      D.central.trocos.forEach(function (t, k) {
        var nome = 'central-' + (k ? 'frente' : 'tras') + '-p' + n, zp = k ? [L.faceInt, L.z] : [-L.z, -L.faceInt];
        subtrair(t, zp).forEach(function (z, j) {
          var varanda = Math.min(Math.abs(z[0]), Math.abs(z[1])) >= L.z - 1e-6;
          add({id: nome + (varanda ? '-varanda' : ''), grupo: 'estrutura', papel: 'painel', f: n, parte: 'paredes', x: D.central.x, y: yW, z: z});
        });
      });
      /* Núcleo: caixas do elevador e da escada e paredes do patamar */
      anel(D.nucleo.elevador.ext, D.nucleo.elevador.int).concat(anel(D.nucleo.escada.ext, D.nucleo.escada.int)).concat(D.nucleo.paredesPatamar).forEach(function (w, k) {
        add({id: 'nucleo-p' + n + '-' + (k + 1), grupo: 'nucleo', papel: 'painel', f: n, parte: 'paredes', x: w.x, y: yW, z: w.z});
      });
      /* Divisórias interiores, do pavimento ao teto falso */
      var vistas = {};
      fracoes(n).forEach(function (f) {
        f.paredes.forEach(function (w, k) {
          var g = paredeSeg(w), chave = g.x.concat(g.z).map(function (v) { return v.toFixed(2); }).join(',');
          if (vistas[chave]) return;
          vistas[chave] = 1;
          add({id: f.id + '-p' + n + '-parede-' + (k + 1), grupo: 'interior', papel: 'parede', f: n, parte: 'paredes', fracao: f.id, x: g.x, y: [B, B + N.teto], z: g.z});
        });
      });
      if (n === 0) add({id: 'parede-atrio', grupo: 'interior', papel: 'parede', f: 0, parte: 'paredes', x: D.piso0.paredeAtrio.x, y: [0, N.teto], z: D.piso0.paredeAtrio.z});
    }
    /* Cobertura: laje, acabamento até às caleiras, e a malha da frente e do tardoz que é a própria platibanda */
    add({id: 'laje-cobertura', grupo: 'cobertura', papel: 'laje', f: 4, parte: 'laje', x: [-L.x, L.x], y: [N.cobBase, N.cobTopo], z: [-D.pegada.z, D.pegada.z]});
    add({id: 'acabamento-cobertura', grupo: 'cobertura', papel: 'laje', f: 4, parte: 'laje', x: [-L.x, L.x], y: [N.cobTopo, N.caleira], z: [-D.cobertura.caleiras[0][1], D.cobertura.caleiras[0][1]]});
    [1, -1].forEach(function (lz) {
      add({id: 'malha-cobertura-' + (lz > 0 ? 'frente' : 'tras'), grupo: 'cobertura', papel: 'rede', f: 4, parte: 'paredes', x: [-L.x, L.x], y: M.cobertura,
        z: lz > 0 ? [M.z - M.e, M.z] : [-M.z, -M.z + M.e]});
    });
    /* Saída à cobertura junto ao núcleo: não cotada no projeto, forma e posição por validar */
    add({id: 'nucleo-cobertura', grupo: 'cobertura', papel: 'painel', f: 4, parte: 'paredes', estado: 'por validar', x: [-0.46, 0.94], y: [N.caleira, N.caleira + 0.5], z: [-1.4, 0]});
    /* Fotovoltaico: não está desenhado no projeto. Disposição indicativa, mantida do site para continuidade visual.
       Painéis de 2 m inclinados a 10 graus, com o bordo baixo assente no acabamento (2 cm acima) e o bordo alto em três
       apoios de alumínio; o bordo alto fica abaixo do topo da malha da cobertura, que é a platibanda */
    var PVI = 10 * RAD, PVE = 0.05, PVM = 1, pvc = N.caleira + 0.02 + PVM * Math.sin(PVI) + PVE / 2 * Math.cos(PVI);
    [[-9.2, -1.2], [1.2, 9.2]].forEach(function (x, i) {
      [-6.6, -2.2, 2.2, 6.6].forEach(function (zc, j) {
        var id = 'pv-' + (i * 4 + j + 1), za = zc - 0.96, t = (za + PVE / 2 * Math.sin(PVI) - zc) / Math.cos(PVI);
        var ya = pvc - PVE / 2 * Math.cos(PVI) - t * Math.sin(PVI);
        add({id: id, grupo: 'pv', papel: 'pv', f: 4, parte: 'paredes', indicativo: true, x: x, y: [pvc - PVE / 2, pvc + PVE / 2], z: [zc - PVM, zc + PVM], rx: PVI});
        [x[0] + 0.3, (x[0] + x[1]) / 2, x[1] - 0.3].forEach(function (xa, k) {
          add({id: id + '-apoio-' + (k + 1), grupo: 'pv', papel: 'alu', f: 4, parte: 'paredes', indicativo: true, x: [xa - 0.02, xa + 0.02], y: [N.caleira, ya], z: [za - 0.02, za + 0.02]});
        });
      });
    });
    /* Empenas: sete painéis pré-fabricados de altura total por lado, cegos, com juntas verticais */
    [-1, 1].forEach(function (lado) {
      var J = D.empenas.juntas, x = lado < 0 ? [-D.empenas.x[1], -D.empenas.x[0]] : D.empenas.x;
      for (var k = 0; k < J.length - 1; k++) {
        add({id: 'empena-' + (lado < 0 ? 'esq' : 'dir') + '-p' + (k + 1), grupo: 'estrutura', papel: 'painel', f: 0, parte: 'empena', lado: lado, alto: true,
          x: x, y: [baseLaje(0), N.topo], z: [J[k], J[k + 1]]});
      }
    });
    /* Postes de 65 x 65 mm, contínuos do chão à cobertura; no piso 0 da frente, os três em frente ao átrio começam sob a malha do piso 1 */
    [1, -1].forEach(function (lz) {
      P.x.forEach(function (xc, i) {
        var y0 = lz > 0 && D.piso0.postesInterrompidos.indexOf(xc) >= 0 ? pavimento(1) + M.banda[0] : P.base;
        add({id: 'poste-' + (lz > 0 ? 'frente' : 'tras') + '-' + (i + 1), grupo: 'fachada', papel: 'alu', f: 0, parte: 'poste', alto: true,
          x: [xc - s, xc + s], y: [y0, P.topo], z: [lz * P.z - s, lz * P.z + s]});
      });
    });
    /* Exterior da entrada: patamar, degrau e rampa (desce ao longo de +x) */
    var pe = D.piso0, rp = retangulo(pe.rampa.p), dy = pe.rampa.y[0] - pe.rampa.y[1], cx = (rp.x[0] + rp.x[1]) / 2, comp = Math.sqrt(Math.pow(rp.x[1] - rp.x[0], 2) + dy * dy);
    var rpat = retangulo(pe.patamar.p), rdeg = retangulo(pe.degrau.p), yb = baseLaje(0), ym = (pe.rampa.y[0] + pe.rampa.y[1]) / 2;
    add({id: 'patamar-entrada', grupo: 'exterior', papel: 'laje', f: 0, parte: 'laje', x: rpat.x, y: [yb, pe.patamar.y], z: rpat.z});
    add({id: 'degrau-entrada', grupo: 'exterior', papel: 'laje', f: 0, parte: 'laje', x: rdeg.x, y: [yb, pe.degrau.y], z: rdeg.z});
    add({id: 'rampa-entrada', grupo: 'exterior', papel: 'laje', f: 0, parte: 'laje', x: [cx - comp / 2, cx + comp / 2], y: [ym - 0.2, ym], z: rp.z, rz: -Math.atan2(dy, rp.x[1] - rp.x[0])});
    return out;
  }

  /* Planta de um piso em SVG, em metros (x para a direita, z para baixo: a frente fica em baixo).
     Devolve só os elementos; cada página dá o estilo pelas classes pl-*. data-fracao, data-tipo e data-div servem para realçar. */
  function plantaSVG(n, opc) {
    opc = opc || {};
    var s = '', L = D.interior;
    function f3(v) { return (Math.round(v * 1000) / 1000).toString(); }
    function ret(x, z, cls, extra) { return '<rect class="' + cls + '" x="' + f3(x[0]) + '" y="' + f3(z[0]) + '" width="' + f3(x[1] - x[0]) + '" height="' + f3(z[1] - z[0]) + '"' + (extra || '') + '/>'; }
    function caminho(p, cls, extra) { return '<path class="' + cls + '" d="M' + p.map(function (q) { return f3(q[0]) + ' ' + f3(q[1]); }).join('L') + 'Z"' + (extra || '') + '/>'; }
    s += ret([-L.x, L.x], [-D.pegada.z, D.pegada.z], 'pl-laje');
    fracoes(n).forEach(function (f) {
      s += '<g class="pl-fracao" data-fracao="' + f.id + '" data-tipo="' + f.tipo + '" data-lado="' + f.lado + '">';
      if (f.varanda) s += caminho(f.varanda, 'pl-varanda');
      s += caminho(f.contorno, 'pl-area');
      f.divisoes.forEach(function (d) { s += caminho(d.p, 'pl-div', ' data-div="' + d.tipo + '"'); });
      if (opc.moveis !== false) f.moveis.forEach(function (m) {
        if (m.c) { if (!/rota/.test(m.n)) s += '<circle class="pl-movel" cx="' + f3(m.c[0]) + '" cy="' + f3(m.c[1]) + '" r="' + f3(m.r) + '"/>'; }
        else s += caminho(m.p, 'pl-movel', ' data-movel="' + m.n + '"');
      });
      f.paredes.forEach(function (w) { var g = paredeSeg(w); s += ret(g.x, g.z, 'pl-divisoria'); });
      s += '</g>';
    });
    if (n === 0) {
      s += caminho(D.piso0.atrio, 'pl-atrio');
      s += ret(D.piso0.paredeAtrio.x, D.piso0.paredeAtrio.z, 'pl-divisoria');
      s += caminho(D.piso0.armarios, 'pl-movel');
    }
    var nu = D.nucleo;
    s += '<g class="pl-nucleo">' + caminho(nu.elevador.int, 'pl-elevador') + caminho(nu.patamar, 'pl-patamar');
    nu.escada.lancos.forEach(function (l) {
      var R = retangulo(l), passo = (R.x[1] - R.x[0]) / nu.escada.degraus;
      s += caminho(l, 'pl-lanco');
      for (var k = 1; k < nu.escada.degraus; k++) s += ret([R.x[0] + k * passo - 0.005, R.x[0] + k * passo + 0.005], R.z, 'pl-degrau');
    });
    anel(nu.elevador.ext, nu.elevador.int).concat(anel(nu.escada.ext, nu.escada.int)).forEach(function (w) { s += ret(w.x, w.z, 'pl-estrutura'); });
    /* Paredes do patamar com as portas de entrada das frações */
    nu.paredesPatamar.forEach(function (w) {
      var partes = [w.x];
      nu.portas.forEach(function (p) {
        if (p.z > w.z[0] - 0.01 && p.z < w.z[1] + 0.01) partes = [].concat.apply([], partes.map(function (q) { return subtrair(q, p.x); }));
      });
      partes.forEach(function (x) { s += ret(x, w.z, 'pl-estrutura'); });
    });
    s += '</g>';
    /* Estrutura e fachadas: empenas, parede central, paredes de fachada com os vãos, malha e postes */
    s += ret([-D.empenas.x[1], -D.empenas.x[0]], [-D.pegada.z, D.pegada.z], 'pl-estrutura pl-empena') + ret(D.empenas.x, [-D.pegada.z, D.pegada.z], 'pl-estrutura pl-empena');
    D.central.trocos.forEach(function (t) { s += ret(D.central.x, t, 'pl-estrutura'); });
    [1, -1].forEach(function (lz) {
      var zf = lz > 0 ? [L.faceInt, L.z] : [-L.z, -L.faceInt], vaos = D.vaos;
      if (n === 0 && lz > 0) vaos = D.vaos.filter(function (v) { return v[1] < D.central.x[0]; }).concat(D.piso0.fracaoFrenteDireita.vaos).concat([D.piso0.porta.x]);
      s += ret([-L.x, L.x], zf, 'pl-estrutura pl-fachada');
      vaos.forEach(function (v) { s += ret(v, zf, 'pl-vao'); });
      var zm = lz > 0 ? [D.malha.z - D.malha.e, D.malha.z] : [-D.malha.z, -D.malha.z + D.malha.e];
      D.malha.extensoes.forEach(function (ext) {
        (n === 0 && lz > 0 ? subtrair(ext, D.malha.piso0SemMalha) : [ext]).forEach(function (x) { s += ret(x, zm, 'pl-malha'); });
      });
      D.pilaretes.x.forEach(function (xc) {
        if (n === 0 && lz > 0 && D.piso0.postesInterrompidos.indexOf(xc) >= 0) return;
        s += ret([xc - D.pilaretes.seccao / 2, xc + D.pilaretes.seccao / 2], [lz * D.pilaretes.z - D.pilaretes.seccao / 2, lz * D.pilaretes.z + D.pilaretes.seccao / 2], 'pl-poste');
      });
    });
    if (n === 0) {
      var pe = D.piso0;
      s += caminho(pe.patamar.p, 'pl-exterior') + caminho(pe.degrau.p, 'pl-exterior') + caminho(pe.rampa.p, 'pl-exterior pl-rampa');
    }
    return s;
  }

  return {
    dados: D,
    niveis: N,
    pavimento: pavimento,
    baseLaje: baseLaje,
    caixas: caixas,
    fracoes: fracoes,
    zona: zona,
    plantaSVG: plantaSVG,
    /* Parede dada por eixo e espessura ({a, b, e}, como em fracoes(n).paredes) em caixa de planta {x, z} */
    parede: paredeSeg,
    /* Caixa envolvente em planta, com a malha e o exterior da entrada: útil para enquadrar plantas. terreno: cota exterior na base da rampa */
    limites: {x: [-D.pegada.x, D.pegada.x], z: [-D.malha.z, 10.3], topo: N.topo, base: baseLaje(0), terreno: N.terreno},
    areas: D.areas
  };
})();
