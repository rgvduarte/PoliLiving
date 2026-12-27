/* Geometria do edifício-tipo PoliLiving, lida do projeto de arquitetura (folhas 2 a 16, escala 1:100).
   Metros. Origem no centro da pegada estrutural, ao nível do pavimento acabado do piso 0.
   x ao longo das fachadas com varandas: T1 do lado negativo, T2 do lado positivo.
   z perpendicular, positivo para a fachada da entrada (frente); negativo para o tardoz. y para cima.
   A landing e a plataforma leem só daqui. Os dados vêm da geometria mestre do projeto, com os pressupostos ao lado, e são
   regenerados a partir dela (ver a documentação do projeto).
   Decisão do cliente de 27 dez 2026: a divisória entre a cozinha e a sala (T1 em x -3,45, T2 em x 0,45, do lado da fachada) sai,
   tanto no T1 como no T2; a sala e a cozinha ficam num só espaço. A geometria mestre do projeto mantém-na como registo do desenho
   de arquitetura. */
var POLI_GEO = (function () {
  'use strict';
  /* DADOS: início (gerado a partir da geometria mestre, não editar à mão; ver a documentação do projeto) */
  var D = {"versao":"1.0","fonte":"projeto de arquitetura, folhas 2 a 16","niveis":{"pp":3.24,"laje":0.33,"teto":2.7,"sobLaje":2.91,"cobBase":12.63,"cobTopo":12.88,"cumeeira":13.42,"caleira":13.15,"topo":13.98,"terreno":-0.37},"pegada":{"x":9.8,"z":8.8,"malhaZ":8.895},"interior":{"x":9.6,"z":7.645,"faceInt":7.315},"empenas":{"x":[9.6,9.8],"juntas":[-8.8,-6.2,-3.8,-1.4,1.4,3.8,6.2,8.8]},"central":{"x":[-1.6,-1.4],"trocos":[[-8.8,-1.4],[1.4,8.8]]},"juntasLaje":[-8.8,-7.6,-7.4,-6.2,-5,-3.8,-2.6,-1.4,1.4,2.6,3.8,5,6.2,7.4,7.6,8.8],"lados":{"T1":[-9.6,-1.6],"T2":[-1.4,9.6]},"vaos":[[-7.6,-6.7],[-4.615,-3.715],[-3.2,-2.3],[-0.7,0.2],[0.7,1.6],[3.7,4.6],[6.7,7.6]],"verga":2.6,"pilaretes":{"x":[-9.6,-8.6,-7.6,-6.6,-5.6,-4.6,-3.6,-2.6,-1.6,-1.4,-0.4,0.6,1.6,2.6,3.6,4.6,5.6,6.6,7.6,8.6,9.6],"z":8.8325,"zDesenhado":8.825,"seccao":0.065,"seccaoDesenhada":0.05,"base":-0.205,"topo":13.98},"malha":{"z":8.895,"zDesenhado":8.88,"e":0.03,"banda":[-0.33,1.17],"cobertura":[12.48,13.98],"extensoes":[[-9.6,-1.6],[-1.4,9.6]],"piso0SemMalha":[-1.4,1.6]},"nucleo":{"caixa":[[-5.3,-1.4],[5.3,-1.4],[5.3,1.4],[-5.3,1.4]],"elevador":{"ext":[[-5.3,-1.4],[-2.9,-1.4],[-2.9,1.4],[-5.3,1.4]],"int":[[-5.1,-1.2],[-3.1,-1.2],[-3.1,1.2],[-5.1,1.2]],"porta":[-0.425,0.425]},"escada":{"ext":[[-0.1,-1.4],[5.3,-1.4],[5.3,1.4],[-0.1,1.4]],"int":[[0.1,-1.2],[5.1,-1.2],[5.1,1.2],[0.1,1.2]],"lancos":[[[1.66,-1.2],[3.9,-1.2],[3.9,0],[1.66,0]],[[1.66,0],[3.9,0],[3.9,1.2],[1.66,1.2]]],"degraus":8,"guarda":[[1.68,-0.09],[3.88,-0.09],[3.88,0.09],[1.68,0.09]],"porta":[0.175,1.075]},"patamar":[[-2.9,-1.19],[-0.1,-1.19],[-0.1,1.19],[-2.9,1.19]],"paredesPatamar":[{"x":[-2.9,-0.1],"z":[-1.4,-1.19]},{"x":[-2.9,-0.1],"z":[1.19,1.4]}],"portas":[{"fracao":"T1-tras","x":[-2.775,-1.875],"z":-1.295},{"fracao":"T2-tras","x":[-1.125,-0.225],"z":-1.295},{"fracao":"T1-frente","x":[-2.775,-1.875],"z":1.295},{"fracao":"T2-frente","x":[-1.125,-0.225],"z":1.295}]},"fracoes":[{"id":"T1-tras","tipo":"T1","lado":"tras","contorno":[[-9.6,-7.315],[-1.6,-7.315],[-1.6,-1.4],[-5.3,-1.4],[-5.3,0],[-9.6,0]],"divisoes":[{"id":"T1-tras-quarto","nome":"quarto","tipo":"quarto","p":[[-9.6,-7.315],[-6.6,-7.315],[-6.6,-2.6],[-9.6,-2.6]],"area":14.14},{"id":"T1-tras-is","nome":"instalação sanitária acessível","tipo":"is","p":[[-9.6,-2.5],[-7.815,-2.5],[-7.815,-0.105],[-9.6,-0.105]],"area":4.28},{"id":"T1-tras-arrumo","nome":"arrumo","tipo":"arrumo","p":[[-6.9,-1.3],[-5.3,-1.3],[-5.3,-0.105],[-6.9,-0.105]],"area":1.91},{"id":"T1-tras-sala-cozinha","nome":"sala, cozinha e entrada (espaço contínuo)","tipo":"sala","p":[[-6.5,-7.315],[-1.6,-7.315],[-1.6,-1.4],[-7.7,-1.4],[-7.7,-2.5],[-6.5,-2.5]],"area":29.84}],"tecnicos":[[[-7.785,-1.285],[-7.015,-1.285],[-7.015,-0.285],[-7.785,-0.285]],[[-7.7,-0.185],[-7,-0.185],[-7,0],[-7.7,0]]],"paredes":[{"a":[-9.6,-2.55],"b":[-7.575,-2.55],"e":0.1},{"a":[-6.725,-2.55],"b":[-6.5,-2.55],"e":0.1},{"a":[-6.55,-7.315],"b":[-6.55,-2.5],"e":0.1},{"a":[-7.757,-2.5],"b":[-7.757,-2.375],"e":0.115},{"a":[-7.757,-1.525],"b":[-7.757,-1.3],"e":0.115},{"a":[-7.7,-1.35],"b":[-6.275,-1.35],"e":0.1},{"a":[-5.425,-1.35],"b":[-5.3,-1.35],"e":0.1},{"a":[-6.95,-1.3],"b":[-6.95,-0.105],"e":0.1},{"a":[-7.8,-1.3],"b":[-7.8,-0.105],"e":0.03},{"a":[-2.5,-3.08],"b":[-1.6,-3.08],"e":0.1},{"a":[-9.6,0],"b":[-5.3,0],"e":0.21}],"portas":[{"c":[-7.15,-2.55],"l":0.85,"eixo":"x","para":"quarto"},{"c":[-7.757,-1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[-5.85,-1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"vaos":[[-7.6,-6.7],[-4.615,-3.715],[-3.2,-2.3]],"varanda":[[-9.6,-8.8],[-1.6,-8.8],[-1.6,-7.645],[-9.6,-7.645]],"moveis":[{"n":"máquina de lavar roupa","p":[[-2.2,-7.315],[-1.6,-7.315],[-1.6,-6.715],[-2.2,-6.715]]},{"n":"lava-loiça","p":[[-2.2,-6.715],[-1.6,-6.715],[-1.6,-5.515],[-2.2,-5.515]]},{"n":"bancada","p":[[-2.2,-5.515],[-1.6,-5.515],[-1.6,-4.915],[-2.2,-4.915]]},{"n":"placa","p":[[-2.2,-4.915],[-1.6,-4.915],[-1.6,-4.315],[-2.2,-4.315]]},{"n":"bancada","p":[[-2.2,-4.315],[-1.6,-4.315],[-1.6,-3.715],[-2.2,-3.715]]},{"n":"frigorífico","p":[[-2.2,-3.715],[-1.6,-3.715],[-1.6,-3.115],[-2.2,-3.115]]},{"n":"armário de entrada","p":[[-1.805,-3.03],[-1.6,-3.03],[-1.6,-1.4],[-1.805,-1.4]]},{"n":"bancada de lavatório","p":[[-9.6,-2.5],[-9.15,-2.5],[-9.15,-1.4],[-9.6,-1.4]]},{"n":"lavatório","c":[-9.353,-1.953],"r":0.2},{"n":"sanita","p":[[-9.318,-0.634],[-8.951,-0.634],[-8.951,-0.12],[-9.318,-0.12]]},{"n":"círculo de rotação","c":[-8.574,-1.188],"r":0.75}]},{"id":"T2-tras","tipo":"T2","lado":"tras","contorno":[[-1.4,-7.315],[9.6,-7.315],[9.6,0],[5.3,0],[5.3,-1.4],[-1.4,-1.4]],"divisoes":[{"id":"T2-tras-quarto-a","nome":"quarto (junto à empena)","tipo":"quarto","p":[[6.6,-7.315],[9.6,-7.315],[9.6,-2.6],[6.6,-2.6]],"area":14.15},{"id":"T2-tras-quarto-b","nome":"quarto (central)","tipo":"quarto","p":[[3.6,-7.315],[6.5,-7.315],[6.5,-2.6],[3.6,-2.6]],"area":13.67},{"id":"T2-tras-is","nome":"instalação sanitária acessível","tipo":"is","p":[[7.815,-2.5],[9.6,-2.5],[9.6,-0.105],[7.815,-0.105]],"area":4.28},{"id":"T2-tras-arrumo","nome":"arrumo","tipo":"arrumo","p":[[5.3,-1.3],[6.9,-1.3],[6.9,-0.105],[5.3,-0.105]],"area":1.91},{"id":"T2-tras-sala-cozinha","nome":"sala, cozinha, entrada e corredor (espaço contínuo)","tipo":"sala","p":[[-1.4,-7.315],[3.5,-7.315],[3.5,-2.5],[7.7,-2.5],[7.7,-1.4],[-1.4,-1.4]],"area":33.14}],"tecnicos":[[[7.015,-1.285],[7.785,-1.285],[7.785,-0.285],[7.015,-0.285]],[[7,-0.185],[7.7,-0.185],[7.7,0],[7,0]]],"paredes":[{"a":[3.55,-7.315],"b":[3.55,-2.5],"e":0.1},{"a":[6.55,-7.315],"b":[6.55,-2.6],"e":0.1},{"a":[3.5,-2.55],"b":[3.725,-2.55],"e":0.1},{"a":[4.575,-2.55],"b":[6.725,-2.55],"e":0.1},{"a":[7.575,-2.55],"b":[9.6,-2.55],"e":0.1},{"a":[7.758,-2.5],"b":[7.758,-2.375],"e":0.115},{"a":[7.758,-1.525],"b":[7.758,-1.3],"e":0.115},{"a":[5.3,-1.35],"b":[5.425,-1.35],"e":0.1},{"a":[6.275,-1.35],"b":[7.7,-1.35],"e":0.1},{"a":[6.95,-1.3],"b":[6.95,-0.105],"e":0.1},{"a":[7.8,-1.3],"b":[7.8,-0.105],"e":0.03},{"a":[-1.4,-3.08],"b":[-0.5,-3.08],"e":0.1},{"a":[5.3,0],"b":[9.6,0],"e":0.21}],"portas":[{"c":[4.15,-2.55],"l":0.85,"eixo":"x","para":"quarto central"},{"c":[7.15,-2.55],"l":0.85,"eixo":"x","para":"quarto junto à empena"},{"c":[7.758,-1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[5.85,-1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"vaos":[[-0.7,0.2],[0.7,1.6],[3.7,4.6],[6.7,7.6]],"varanda":[[-1.4,-8.8],[9.6,-8.8],[9.6,-7.645],[-1.4,-7.645]],"moveis":[{"n":"máquina de lavar roupa","p":[[-1.4,-7.315],[-0.8,-7.315],[-0.8,-6.715],[-1.4,-6.715]]},{"n":"lava-loiça","p":[[-1.4,-6.715],[-0.8,-6.715],[-0.8,-5.515],[-1.4,-5.515]]},{"n":"bancada","p":[[-1.4,-5.515],[-0.8,-5.515],[-0.8,-4.915],[-1.4,-4.915]]},{"n":"placa","p":[[-1.4,-4.915],[-0.8,-4.915],[-0.8,-4.315],[-1.4,-4.315]]},{"n":"bancada","p":[[-1.4,-4.315],[-0.8,-4.315],[-0.8,-3.715],[-1.4,-3.715]]},{"n":"frigorífico","p":[[-1.4,-3.715],[-0.8,-3.715],[-0.8,-3.115],[-1.4,-3.115]]},{"n":"armário de entrada","p":[[-1.4,-3.03],[-1.195,-3.03],[-1.195,-1.4],[-1.4,-1.4]]},{"n":"bancada de lavatório","p":[[9.15,-2.485],[9.6,-2.485],[9.6,-1.385],[9.15,-1.385]]},{"n":"lavatório","c":[9.353,-1.953],"r":0.2},{"n":"sanita","p":[[8.951,-0.634],[9.318,-0.634],[9.318,-0.12],[8.951,-0.12]]},{"n":"círculo de rotação","c":[8.574,-1.188],"r":0.75}]},{"id":"T1-frente","tipo":"T1","lado":"frente","contorno":[[-9.6,0],[-5.3,0],[-5.3,1.4],[-1.6,1.4],[-1.6,7.315],[-9.6,7.315]],"divisoes":[{"id":"T1-frente-quarto","nome":"quarto","tipo":"quarto","p":[[-9.6,2.6],[-6.6,2.6],[-6.6,7.315],[-9.6,7.315]],"area":14.14},{"id":"T1-frente-is","nome":"instalação sanitária acessível","tipo":"is","p":[[-9.6,0.105],[-7.815,0.105],[-7.815,2.5],[-9.6,2.5]],"area":4.28},{"id":"T1-frente-arrumo","nome":"arrumo","tipo":"arrumo","p":[[-6.9,0.105],[-5.3,0.105],[-5.3,1.3],[-6.9,1.3]],"area":1.91},{"id":"T1-frente-sala-cozinha","nome":"sala, cozinha e entrada (espaço contínuo)","tipo":"sala","p":[[-6.5,2.5],[-7.7,2.5],[-7.7,1.4],[-1.6,1.4],[-1.6,7.315],[-6.5,7.315]],"area":29.84}],"tecnicos":[[[-7.785,0.285],[-7.015,0.285],[-7.015,1.285],[-7.785,1.285]],[[-7.7,0],[-7,0],[-7,0.185],[-7.7,0.185]]],"paredes":[{"a":[-9.6,2.55],"b":[-7.575,2.55],"e":0.1},{"a":[-6.725,2.55],"b":[-6.5,2.55],"e":0.1},{"a":[-6.55,2.5],"b":[-6.55,7.315],"e":0.1},{"a":[-7.757,2.375],"b":[-7.757,2.5],"e":0.115},{"a":[-7.757,1.3],"b":[-7.757,1.525],"e":0.115},{"a":[-7.7,1.35],"b":[-6.275,1.35],"e":0.1},{"a":[-5.425,1.35],"b":[-5.3,1.35],"e":0.1},{"a":[-6.95,0.105],"b":[-6.95,1.3],"e":0.1},{"a":[-7.8,0.105],"b":[-7.8,1.3],"e":0.03},{"a":[-2.5,3.08],"b":[-1.6,3.08],"e":0.1},{"a":[-9.6,0],"b":[-5.3,0],"e":0.21}],"portas":[{"c":[-7.15,2.55],"l":0.85,"eixo":"x","para":"quarto"},{"c":[-7.757,1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[-5.85,1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"vaos":[[-7.6,-6.7],[-4.615,-3.715],[-3.2,-2.3]],"varanda":[[-9.6,7.645],[-1.6,7.645],[-1.6,8.8],[-9.6,8.8]],"moveis":[{"n":"máquina de lavar roupa","p":[[-2.2,6.715],[-1.6,6.715],[-1.6,7.315],[-2.2,7.315]]},{"n":"lava-loiça","p":[[-2.2,5.515],[-1.6,5.515],[-1.6,6.715],[-2.2,6.715]]},{"n":"bancada","p":[[-2.2,4.915],[-1.6,4.915],[-1.6,5.515],[-2.2,5.515]]},{"n":"placa","p":[[-2.2,4.315],[-1.6,4.315],[-1.6,4.915],[-2.2,4.915]]},{"n":"bancada","p":[[-2.2,3.715],[-1.6,3.715],[-1.6,4.315],[-2.2,4.315]]},{"n":"frigorífico","p":[[-2.2,3.115],[-1.6,3.115],[-1.6,3.715],[-2.2,3.715]]},{"n":"armário de entrada","p":[[-1.805,1.4],[-1.6,1.4],[-1.6,3.03],[-1.805,3.03]]},{"n":"bancada de lavatório","p":[[-9.6,1.4],[-9.15,1.4],[-9.15,2.5],[-9.6,2.5]]},{"n":"lavatório","c":[-9.353,1.953],"r":0.2},{"n":"sanita","p":[[-9.318,0.12],[-8.951,0.12],[-8.951,0.634],[-9.318,0.634]]},{"n":"círculo de rotação","c":[-8.574,1.188],"r":0.75}]},{"id":"T2-frente","tipo":"T2","lado":"frente","contorno":[[-1.4,1.4],[5.3,1.4],[5.3,0],[9.6,0],[9.6,7.315],[-1.4,7.315]],"divisoes":[{"id":"T2-frente-quarto-a","nome":"quarto (junto à empena)","tipo":"quarto","p":[[6.6,2.6],[9.6,2.6],[9.6,7.315],[6.6,7.315]],"area":14.15},{"id":"T2-frente-quarto-b","nome":"quarto (central)","tipo":"quarto","p":[[3.6,2.6],[6.5,2.6],[6.5,7.315],[3.6,7.315]],"area":13.67},{"id":"T2-frente-is","nome":"instalação sanitária acessível","tipo":"is","p":[[7.815,0.105],[9.6,0.105],[9.6,2.5],[7.815,2.5]],"area":4.28},{"id":"T2-frente-arrumo","nome":"arrumo","tipo":"arrumo","p":[[5.3,0.105],[6.9,0.105],[6.9,1.3],[5.3,1.3]],"area":1.91},{"id":"T2-frente-sala-cozinha","nome":"sala, cozinha, entrada e corredor (espaço contínuo)","tipo":"sala","p":[[-1.4,1.4],[7.7,1.4],[7.7,2.5],[3.5,2.5],[3.5,7.315],[-1.4,7.315]],"area":33.14}],"tecnicos":[[[7.015,0.285],[7.785,0.285],[7.785,1.285],[7.015,1.285]],[[7,0],[7.7,0],[7.7,0.185],[7,0.185]]],"paredes":[{"a":[3.55,2.5],"b":[3.55,7.315],"e":0.1},{"a":[6.55,2.6],"b":[6.55,7.315],"e":0.1},{"a":[3.5,2.55],"b":[3.725,2.55],"e":0.1},{"a":[4.575,2.55],"b":[6.725,2.55],"e":0.1},{"a":[7.575,2.55],"b":[9.6,2.55],"e":0.1},{"a":[7.758,2.375],"b":[7.758,2.5],"e":0.115},{"a":[7.758,1.3],"b":[7.758,1.525],"e":0.115},{"a":[5.3,1.35],"b":[5.425,1.35],"e":0.1},{"a":[6.275,1.35],"b":[7.7,1.35],"e":0.1},{"a":[6.95,0.105],"b":[6.95,1.3],"e":0.1},{"a":[7.8,0.105],"b":[7.8,1.3],"e":0.03},{"a":[-1.4,3.08],"b":[-0.5,3.08],"e":0.1},{"a":[5.3,0],"b":[9.6,0],"e":0.21}],"portas":[{"c":[4.15,2.55],"l":0.85,"eixo":"x","para":"quarto central"},{"c":[7.15,2.55],"l":0.85,"eixo":"x","para":"quarto junto à empena"},{"c":[7.758,1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[5.85,1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"vaos":[[-0.7,0.2],[0.7,1.6],[3.7,4.6],[6.7,7.6]],"varanda":[[-1.4,7.645],[9.6,7.645],[9.6,8.8],[-1.4,8.8]],"moveis":[{"n":"máquina de lavar roupa","p":[[-1.4,6.715],[-0.8,6.715],[-0.8,7.315],[-1.4,7.315]]},{"n":"lava-loiça","p":[[-1.4,5.515],[-0.8,5.515],[-0.8,6.715],[-1.4,6.715]]},{"n":"bancada","p":[[-1.4,4.915],[-0.8,4.915],[-0.8,5.515],[-1.4,5.515]]},{"n":"placa","p":[[-1.4,4.315],[-0.8,4.315],[-0.8,4.915],[-1.4,4.915]]},{"n":"bancada","p":[[-1.4,3.715],[-0.8,3.715],[-0.8,4.315],[-1.4,4.315]]},{"n":"frigorífico","p":[[-1.4,3.115],[-0.8,3.115],[-0.8,3.715],[-1.4,3.715]]},{"n":"armário de entrada","p":[[-1.4,1.4],[-1.195,1.4],[-1.195,3.03],[-1.4,3.03]]},{"n":"bancada de lavatório","p":[[9.15,1.385],[9.6,1.385],[9.6,2.485],[9.15,2.485]]},{"n":"lavatório","c":[9.353,1.953],"r":0.2},{"n":"sanita","p":[[8.951,0.12],[9.318,0.12],[9.318,0.634],[8.951,0.634]]},{"n":"círculo de rotação","c":[8.574,1.188],"r":0.75}]}],"piso0":{"atrio":[[-2.9,-1.19],[-0.1,-1.19],[-0.1,1.4],[1.415,1.4],[1.415,7.315],[-1.4,7.315],[-1.4,1.4],[-1.85,1.4],[-1.85,1.19],[-2.9,1.19]],"paredeAtrio":{"x":[1.415,1.625],"z":[1.4,7.315]},"armarios":[[-1.4,4.055],[-0.8,4.055],[-0.8,7.315],[-1.4,7.315]],"porta":{"x":[-0.65,0.55],"verga":2.6},"alpendre":[[-1.4,7.645],[1.542,7.645],[1.542,8.8],[-1.4,8.8]],"malhaLateral":{"x":[1.5375,1.5675],"z":[7.833,8.833]},"postesInterrompidos":[-1.4,-0.4,0.6],"patamar":{"p":[[-0.8,8.8],[0.7,8.8],[0.7,10.3],[-0.8,10.3]],"y":-0.03},"degrau":{"p":[[-1.1,8.9],[-0.8,8.9],[-0.8,10.3],[-1.1,10.3]],"y":-0.2},"rampa":{"p":[[0.7,8.9],[6.7,8.9],[6.7,10.3],[0.7,10.3]],"y":[-0.03,-0.37]},"fracaoFrenteDireita":{"id":"P0-frente-direita","tipoDesenhado":"T1","tipoCliente":"T2","estado":"por validar","contorno":[[1.625,1.4],[5.3,1.4],[5.3,0.105],[9.6,0.105],[9.6,7.315],[1.625,7.315]],"divisoes":[{"id":"P0-frente-direita-sala-cozinha","nome":"sala, cozinha, entrada e corredor (espaço contínuo)","tipo":"sala","p":[[1.625,1.4],[7.7,1.4],[7.7,2.5],[6.5,2.5],[6.5,7.315],[1.625,7.315]],"area":29.99},{"id":"P0-frente-direita-quarto-a","nome":"quarto (junto à empena)","tipo":"quarto","p":[[6.6,2.6],[9.6,2.6],[9.6,7.315],[6.6,7.315]],"area":14.14},{"id":"P0-frente-direita-is","nome":"instalação sanitária acessível","tipo":"is","p":[[7.815,0.105],[9.6,0.105],[9.6,2.5],[7.815,2.5]],"area":4.28},{"id":"P0-frente-direita-arrumo","nome":"arrumo","tipo":"arrumo","p":[[5.3,0.105],[6.9,0.105],[6.9,1.3],[5.3,1.3]],"area":1.91}],"paredes":[{"a":[9.6,2.55],"b":[7.575,2.55],"e":0.1},{"a":[6.725,2.55],"b":[6.5,2.55],"e":0.1},{"a":[6.55,2.5],"b":[6.55,7.315],"e":0.1},{"a":[7.757,2.375],"b":[7.757,2.5],"e":0.115},{"a":[7.757,1.3],"b":[7.757,1.525],"e":0.115},{"a":[7.7,1.35],"b":[6.275,1.35],"e":0.1},{"a":[5.425,1.35],"b":[5.3,1.35],"e":0.1},{"a":[6.95,0.105],"b":[6.95,1.3],"e":0.1},{"a":[7.8,0.105],"b":[7.8,1.3],"e":0.03}],"tecnicos":[[[7.785,0.285],[7.015,0.285],[7.015,1.285],[7.785,1.285]],[[7.7,0],[7,0],[7,0.185],[7.7,0.185]]],"paredesEstado":"espelho do T1 da frente, por validar","vaos":[[3.7,4.6],[6.7,7.6]],"varanda":[[1.572,7.645],[9.6,7.645],[9.6,8.8],[1.572,8.8]],"portasDerivadas":[{"c":[7.15,2.55],"l":0.85,"eixo":"x","para":"quarto"},{"c":[7.757,1.95],"l":0.85,"eixo":"z","para":"instalação sanitária"},{"c":[5.85,1.35],"l":0.85,"eixo":"x","para":"arrumo"}],"portaEntrada":{"c":[1.52,1.975],"l":0.9,"eixo":"z","dobradica":[1.625,1.525]},"moveisDerivados":[{"n":"máquina de lavar roupa","p":[[2.225,6.715],[1.625,6.715],[1.625,7.315],[2.225,7.315]]},{"n":"lava-loiça","p":[[2.225,5.515],[1.625,5.515],[1.625,6.715],[2.225,6.715]]},{"n":"bancada","p":[[2.225,4.915],[1.625,4.915],[1.625,5.515],[2.225,5.515]]},{"n":"placa","p":[[2.225,4.315],[1.625,4.315],[1.625,4.915],[2.225,4.915]]},{"n":"bancada","p":[[2.225,3.715],[1.625,3.715],[1.625,4.315],[2.225,4.315]]},{"n":"frigorífico","p":[[2.225,3.115],[1.625,3.115],[1.625,3.715],[2.225,3.715]]},{"n":"armário de entrada","p":[[1.625,2.79],[3.255,2.79],[3.255,3.015],[1.625,3.015]]},{"n":"bancada de lavatório","p":[[9.6,1.4],[9.15,1.4],[9.15,2.5],[9.6,2.5]]},{"n":"lavatório","c":[9.353,1.953],"r":0.2},{"n":"sanita","p":[[9.318,0.12],[8.951,0.12],[8.951,0.634],[9.318,0.634]]},{"n":"círculo de rotação","c":[8.574,1.188],"r":0.75}]}},"cobertura":{"caleiras":[[8.37,8.72],[-8.72,-8.37]],"elementoNucleo":[[0.101,-1.099],[0.37,-1.099],[0.37,-0.461],[0.101,-0.461]]},"areas":{"T1":{"util":50.17,"bruta":65.22,"varanda":9.24,"cliente":65.71},"T2":{"util":67.15,"bruta":87.42,"varanda":12.71,"cliente":87.45}}};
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
        /* Malha das varandas: bandas de 1,50 m por piso, desde o fundo da laje; no piso 0 da frente o alpendre da entrada fica aberto */
        var zm = lz > 0 ? [M.z - M.e, M.z] : [-M.z, -M.z + M.e];
        M.extensoes.forEach(function (ext, k) {
          var partes = n === 0 && lz > 0 ? subtrair(ext, M.piso0SemMalha) : [ext];
          partes.forEach(function (x, j) {
            add({id: 'malha-' + nome + '-p' + n + '-' + (k ? 'T2' : 'T1') + (j ? '-' + j : ''), grupo: 'fachada', papel: 'rede', f: n, parte: 'paredes', x: x, y: [B + M.banda[0], B + M.banda[1]], z: zm});
          });
        });
      });
      /* Malha lateral do alpendre: assenta na laje do piso 0 (a banda das fachadas começa no fundo da laje e tapa o bordo dela) */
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

  /* Mobiliário de um piso n (0 a 3), em caixas no formato das de caixas(): id estável, grupo 'mobiliario', parte 'movel'
     (assenta no pavimento), papel, f = n, fracao, divisao (id de fracoes(n)[k].divisoes, ou 'varanda'), nome, x, y, z em
     metros absolutos (y a partir de pavimento(n)). Nenhuma caixa roda.
     Dois tipos:
     - do projeto (projeto: true, alturaIndicativa: true): os polígonos de fracoes(n)[k].moveis (folha 3), com altura
       indicativa; no piso 0, frente direita, o espelho do T1 da frente lido na folha 2 (dados.piso0.fracaoFrenteDireita).
       O círculo de rotação de 1,50 m não é peça: fica livre. Onde o desenho mete uma peça até 3 cm numa parede, a peça
       é recortada pela face da parede.
     - indicativas (indicativo: true), que o projeto não desenha: no quarto junto à empena, cama de casal (estrado,
       colchão, cabeceira, almofadas e colcha), duas mesas de cabeceira e roupeiro; no quarto central do T2, cama de
       solteiro, mesa de cabeceira, secretária e cadeira; na sala, móvel e televisão, planta em vaso, tapete, mesa baixa, sofá
       (assento, costas e braços), mesa de jantar com quatro cadeiras; na varanda, junto à empena e para lá da última
       porta, uma mesa pequena e duas cadeiras.
     Papéis (o módulo de materiais tem um material para cada): 'tecido' (sofá, cabeceiras, colchas, tapete), 'madeira'
     (estrados, mesas, tampos, cadeiras, móvel de televisão, mesas de cabeceira), 'lacado' (módulos de cozinha, armário
     de entrada, roupeiro, bancada de lavatório, pés e ilhargas), 'colchao' (colchões e almofadas), 'louca' (sanita,
     lavatório, vaso), 'vegetal' (folhagem), 'eletro' (frigorífico, máquina de lavar, placa, cuba, televisão).
     Medidas e regras de folga nos pressupostos da geometria mestre (Mobiliário indicativo; ver a documentação do projeto).
     opc.fracao: id ou lista de ids; opc.indicativos: false para só as peças do projeto; opc.varandas: false sem as varandas. */
  function mobiliario(n, opc) {
    opc = opc || {};
    if (!(n >= 0 && n <= 3)) return [];
    var out = [], B = pavimento(n), I = D.interior, zi = I.faceInt, xe = I.x, xc = (D.central.x[0] + D.central.x[1]) / 2;
    var so = opc.fracao == null ? null : [].concat(opc.fracao);
    /* Peças do projeto: papel, altura (base e topo acima do pavimento) e chave do id */
    var PROJ = {
      'máquina de lavar roupa': ['eletro', 0, 0.86, 'cozinha'], 'lava-loiça': ['lacado', 0, 0.86, 'cozinha'],
      'bancada': ['lacado', 0, 0.86, 'cozinha'], 'placa': ['lacado', 0, 0.86, 'cozinha'], 'frigorífico': ['eletro', 0, 1.85, 'cozinha'],
      'armário de entrada': ['lacado', 0, 2.2, 'armario-entrada'], 'bancada de lavatório': ['lacado', 0.76, 0.8, 'bancada-lavatorio'],
      'lavatório': ['louca', 0.8, 0.85, 'lavatorio'], 'sanita': ['louca', 0, 0.4, 'sanita']
    };
    function r3(v) { return Math.round(v * 1000) / 1000; }
    function iv(a, b) { return a < b ? [r3(a), r3(b)] : [r3(b), r3(a)]; }
    function dentro(p, x, z) {
      for (var i = 0, j = p.length - 1, c = false; i < p.length; j = i++) {
        if ((p[i][1] > z) !== (p[j][1] > z) && x < (p[j][0] - p[i][0]) * (z - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c;
      }
      return c;
    }
    /* Tira a uma peça do desenho a parte (até 3 cm) que entra numa parede */
    function recortar(R, paredes) {
      paredes.forEach(function (W) {
        if (W.x[1] <= R.x[0] || W.x[0] >= R.x[1] || W.z[1] <= R.z[0] || W.z[0] >= R.z[1]) return;
        var op = [['x', 1, R.x[1] - W.x[0], W.x[0]], ['x', 0, W.x[1] - R.x[0], W.x[1]], ['z', 1, R.z[1] - W.z[0], W.z[0]], ['z', 0, W.z[1] - R.z[0], W.z[1]]]
          .sort(function (a, b) { return a[2] - b[2]; })[0];
        if (op[2] <= 0.03) R[op[0]][op[1]] = op[3];
      });
      return R;
    }
    fracoes(n).forEach(function (f) {
      if (so && so.indexOf(f.id) < 0) return;
      var sz = f.lado === 'frente' ? 1 : -1, pre = f.id + '-p' + n + '-', P0 = f.piso0 ? D.piso0.fracaoFrenteDireita : null;
      var paredes = f.paredes.map(paredeSeg);
      function divisao(x, z) {
        for (var k = 0; k < f.divisoes.length; k++) if (dentro(f.divisoes[k].p, x, z)) return f.divisoes[k].id;
        return f.varanda && dentro(f.varanda, x, z) ? 'varanda' : null;
      }
      function add(chave, nome, papel, x, y, z, proj) {
        var c = {id: pre + chave, grupo: 'mobiliario', papel: papel, f: n, parte: 'movel', fracao: f.id,
          divisao: divisao((x[0] + x[1]) / 2, (z[0] + z[1]) / 2), nome: nome,
          x: iv(x[0], x[1]), y: [r3(B + y[0]), r3(B + y[1])], z: iv(z[0], z[1])};
        if (proj) { c.projeto = true; c.alturaIndicativa = true; } else c.indicativo = true;
        out.push(c);
      }
      /* d: distância à face interior da fachada, para dentro da fração */
      function zd(d) { return iv(sz * (zi - d[0]), sz * (zi - d[1])); }

      /* Peças do projeto */
      var coz = [], nk = 0;
      (P0 ? P0.moveisDerivados : f.moveis).forEach(function (m) {
        var a = PROJ[m.n];
        if (!a) return;
        var R = recortar(m.c ? {x: [m.c[0] - m.r, m.c[0] + m.r], z: [m.c[1] - m.r, m.c[1] + m.r]} : retangulo(m.p), paredes);
        var chave = a[3] === 'cozinha' ? 'cozinha-' + (++nk) : a[3];
        add(chave, m.n, a[0], R.x, [a[1], a[2]], R.z, true);
        if (a[3] === 'cozinha') coz.push({n: m.n, R: R});
      });
      if (coz.length) {
        var T = coz.filter(function (c) { return c.n !== 'frigorífico'; }).map(function (c) { return c.R; });
        if (T.length) add('cozinha-tampo', 'tampo da cozinha', 'madeira', [Math.min.apply(null, T.map(function (R) { return R.x[0]; })), Math.max.apply(null, T.map(function (R) { return R.x[1]; }))],
          [0.86, 0.9], [Math.min.apply(null, T.map(function (R) { return R.z[0]; })), Math.max.apply(null, T.map(function (R) { return R.z[1]; }))], true);
        /* Cuba e placa à face do tampo, recolhidas 4 a 10 cm dos bordos do módulo */
        coz.forEach(function (c) {
          if (c.n !== 'lava-loiça' && c.n !== 'placa') return;
          var R = c.R, ex = R.x[1] - R.x[0] < R.z[1] - R.z[0], m1 = c.n === 'placa' ? 0.04 : 0.07, m2 = c.n === 'placa' ? 0.04 : 0.1;
          add(c.n === 'placa' ? 'cozinha-placa' : 'cozinha-cuba', c.n === 'placa' ? 'placa de cozinhar' : 'cuba do lava-loiça', 'eletro',
            [R.x[0] + (ex ? m1 : m2), R.x[1] - (ex ? m1 : m2)], [0.9, 0.906], [R.z[0] + (ex ? m2 : m1), R.z[1] - (ex ? m2 : m1)], true);
        });
      }
      if (opc.indicativos === false) return;

      /* Cadeira: assento, costas do lado 'costas' ('-u', '+u', '-v' ou '+v') e duas ilhargas; u e v são intervalos em x e z */
      function cadeira(chave, nome, x, z, costas) {
        var ux = costas.charAt(1) === 'u', neg = costas.charAt(0) === '-', e = 0.04, s = 0.03, cx, cz, lx, lz;
        add(chave + '-assento', nome + ': assento', 'madeira', x, [0.42, 0.46], z);
        cx = ux ? (neg ? [x[0], x[0] + e] : [x[1] - e, x[1]]) : x;
        cz = ux ? z : (neg ? [z[0], z[0] + e] : [z[1] - e, z[1]]);
        add(chave + '-costas', nome + ': costas', 'madeira', cx, [0.46, 0.88], cz);
        lx = ux ? (neg ? [x[0] + e, x[1]] : [x[0], x[1] - e]) : null;
        lz = ux ? null : (neg ? [z[0] + e, z[1]] : [z[0], z[1] - e]);
        [0, 1].forEach(function (k) {
          var xs = ux ? lx : (k ? [x[1] - s, x[1]] : [x[0], x[0] + s]), zs = ux ? (k ? [z[1] - s, z[1]] : [z[0], z[0] + s]) : lz;
          add(chave + '-ilharga-' + (k + 1), nome + ': ilharga', 'lacado', xs, [0, 0.42], zs);
        });
      }

      f.divisoes.forEach(function (q) {
        var R = retangulo(q.p), prof = zi - Math.min(Math.abs(R.z[0]), Math.abs(R.z[1]));
        if (q.tipo === 'quarto' && (Math.abs(R.x[0] + xe) < 1e-3 || Math.abs(R.x[1] - xe) < 1e-3)) {
          /* Quarto junto à empena: a = distância à face interior da empena. Cabeceira contra a empena, roupeiro contra a
             parede da instalação sanitária até à porta, cama ao centro do que sobra com 0,95 m livres à frente do roupeiro */
          var sx = R.x[0] < 0 ? -1 : 1, xa = function (a) { return iv(sx * (xe - a[0]), sx * (xe - a[1])); };
          var d1 = prof - 0.6 - 0.95 - 0.45, cama = [d1 - 1.6, d1], pre2 = 'quarto-';
          add(pre2 + 'roupeiro', 'roupeiro', 'lacado', xa([0, 1.9]), [0, 2.2], zd([prof - 0.6, prof]));
          add(pre2 + 'cama-cabeceira', 'cama de casal: cabeceira', 'tecido', xa([0, 0.08]), [0, 1.1], zd(cama));
          add(pre2 + 'cama-estrado', 'cama de casal: estrado', 'madeira', xa([0.08, 2.08]), [0, 0.3], zd(cama));
          add(pre2 + 'cama-colchao', 'cama de casal: colchão', 'colchao', xa([0.1, 2.06]), [0.3, 0.52], zd([cama[0] + 0.02, cama[1] - 0.02]));
          add(pre2 + 'cama-colcha', 'cama de casal: colcha', 'tecido', xa([0.75, 2.06]), [0.52, 0.55], zd([cama[0] + 0.02, cama[1] - 0.02]));
          add(pre2 + 'cama-almofada-1', 'cama de casal: almofada', 'colchao', xa([0.14, 0.5]), [0.52, 0.64], zd([cama[0] + 0.08, cama[0] + 0.76]));
          add(pre2 + 'cama-almofada-2', 'cama de casal: almofada', 'colchao', xa([0.14, 0.5]), [0.52, 0.64], zd([cama[1] - 0.76, cama[1] - 0.08]));
          add(pre2 + 'mesa-cabeceira-1', 'mesa de cabeceira', 'madeira', xa([0, 0.4]), [0, 0.5], zd([cama[0] - 0.45, cama[0]]));
          add(pre2 + 'mesa-cabeceira-2', 'mesa de cabeceira', 'madeira', xa([0, 0.4]), [0, 0.5], zd([cama[1], cama[1] + 0.45]));
        } else if (q.tipo === 'quarto') {
          /* Quarto central do T2: b = distância à parede comum com o quarto junto à empena. Cama encostada a essa parede, com
             a cabeceira na parede do corredor; secretária na fachada, ao lado da porta de sacada */
          var sb = R.x[0] > 0 ? 1 : -1, xb = sb > 0 ? R.x[1] : R.x[0], xq = function (b) { return iv(xb - sb * b[0], xb - sb * b[1]); };
          var cs = [prof - 2.06, prof - 0.06];
          add('quarto2-cama-cabeceira', 'cama de solteiro: cabeceira', 'tecido', xq([0, 0.9]), [0, 0.95], zd([prof - 0.06, prof]));
          add('quarto2-cama-estrado', 'cama de solteiro: estrado', 'madeira', xq([0, 0.9]), [0, 0.3], zd(cs));
          add('quarto2-cama-colchao', 'cama de solteiro: colchão', 'colchao', xq([0.02, 0.88]), [0.3, 0.5], zd([cs[0] + 0.02, cs[1] - 0.02]));
          add('quarto2-cama-colcha', 'cama de solteiro: colcha', 'tecido', xq([0.02, 0.88]), [0.5, 0.53], zd([cs[0] + 0.02, cs[1] - 0.62]));
          add('quarto2-cama-almofada', 'cama de solteiro: almofada', 'colchao', xq([0.15, 0.75]), [0.5, 0.62], zd([cs[1] - 0.45, cs[1] - 0.1]));
          add('quarto2-mesa-cabeceira', 'mesa de cabeceira', 'madeira', xq([0.95, 1.35]), [0, 0.5], zd([prof - 0.4, prof]));
          add('quarto2-secretaria-tampo', 'secretária: tampo', 'madeira', xq([0.2, 1.4]), [0.72, 0.75], zd([0, 0.6]));
          add('quarto2-secretaria-ilharga-1', 'secretária: ilharga', 'lacado', xq([0.2, 0.23]), [0, 0.72], zd([0, 0.6]));
          add('quarto2-secretaria-ilharga-2', 'secretária: ilharga', 'lacado', xq([1.37, 1.4]), [0, 0.72], zd([0, 0.6]));
          cadeira('quarto2-cadeira', 'cadeira da secretária', xq([0.58, 1.02]), zd([0.45, 0.89]), sz > 0 ? '-v' : '+v');
        } else if (q.tipo === 'sala') {
          /* Sala: w = distância à divisória do quarto, que é cega do lado da sala. Televisão e planta na fachada, sofá
             virado para elas, mesa de jantar entre o sofá e o corredor, a caminho da cozinha; a faixa do lado da cozinha
             fica livre para ir do corredor às portas de sacada */
          var ff = q.p.filter(function (p) { return Math.abs(Math.abs(p[1]) - zi) < 1e-3; }).sort(function (a, b) { return Math.abs(b[0] - xc) - Math.abs(a[0] - xc); });
          var xa0 = ff[0][0], dw = xa0 < xc ? 1 : -1, xw = function (w) { return iv(xa0 + dw * w[0], xa0 + dw * w[1]); };
          add('sala-movel-tv', 'móvel de televisão', 'madeira', xw([0.55, 1.75]), [0, 0.45], zd([0, 0.4]));
          add('sala-televisao', 'televisão', 'eletro', xw([0.6, 1.7]), [0.45, 1.1], zd([0.06, 0.11]));
          add('sala-planta-vaso', 'planta: vaso', 'louca', xw([0.1, 0.4]), [0, 0.38], zd([0.1, 0.4]));
          add('sala-planta-1', 'planta', 'vegetal', xw([0.04, 0.46]), [0.38, 0.95], zd([0.04, 0.46]));
          add('sala-planta-2', 'planta', 'vegetal', xw([0.1, 0.4]), [0.95, 1.35], zd([0.1, 0.4]));
          add('sala-tapete', 'tapete', 'tecido', xw([0.4, 1.85]), [0, 0.012], zd([0.55, 1.85]));
          add('sala-mesa-baixa-tampo', 'mesa baixa: tampo', 'madeira', xw([0.65, 1.65]), [0.36, 0.4], zd([1.05, 1.55]));
          add('sala-mesa-baixa-base', 'mesa baixa: base', 'lacado', xw([0.75, 1.55]), [0.012, 0.36], zd([1.12, 1.48]));
          add('sala-sofa-assento', 'sofá: assento', 'tecido', xw([0.4, 1.9]), [0, 0.44], zd([1.9, 2.55]));
          add('sala-sofa-costas', 'sofá: costas', 'tecido', xw([0.4, 1.9]), [0, 0.84], zd([2.55, 2.75]));
          add('sala-sofa-braco-1', 'sofá: braço', 'tecido', xw([0.25, 0.4]), [0, 0.62], zd([1.9, 2.75]));
          add('sala-sofa-braco-2', 'sofá: braço', 'tecido', xw([1.9, 2.05]), [0, 0.62], zd([1.9, 2.75]));
          add('sala-jantar-tampo', 'mesa de jantar: tampo', 'madeira', xw([0.55, 1.75]), [0.72, 0.75], zd([3.65, 4.45]));
          [[0.58, 0.63], [1.67, 1.72]].forEach(function (w, i) {
            [[3.68, 3.73], [4.37, 4.42]].forEach(function (d, j) {
              add('sala-jantar-perna-' + (i * 2 + j + 1), 'mesa de jantar: perna', 'madeira', xw(w), [0, 0.72], zd(d));
            });
          });
          [0.87, 1.43].forEach(function (wc, i) {
            cadeira('sala-cadeira-' + (i + 1), 'cadeira', xw([wc - 0.22, wc + 0.22]), zd([3.36, 3.8]), sz > 0 ? '+v' : '-v');
            cadeira('sala-cadeira-' + (i + 3), 'cadeira', xw([wc - 0.22, wc + 0.22]), zd([4.3, 4.74]), sz > 0 ? '-v' : '+v');
          });
        }
      });

      /* Varanda: no topo junto à empena, para lá da última porta de sacada; e = distância à face exterior da parede branca */
      if (opc.varandas === false || !f.varanda) return;
      var V = retangulo(f.varanda), sv = V.x[0] <= -xe + 1e-3 ? -1 : 1;
      var xv = function (a) { return iv(sv * (xe - a[0]), sv * (xe - a[1])); }, ze = function (e) { return iv(sz * (I.z + e[0]), sz * (I.z + e[1])); };
      add('varanda-mesa-tampo', 'mesa de varanda: tampo', 'madeira', xv([0.65, 1.25]), [0.7, 0.73], ze([0.25, 0.85]));
      add('varanda-mesa-base', 'mesa de varanda: base', 'lacado', xv([0.8, 1.1]), [0, 0.02], ze([0.4, 0.7]));
      add('varanda-mesa-pe', 'mesa de varanda: pé', 'lacado', xv([0.92, 0.98]), [0.02, 0.7], ze([0.52, 0.58]));
      cadeira('varanda-cadeira-1', 'cadeira de varanda', xv([0.15, 0.59]), ze([0.33, 0.77]), sv < 0 ? '-u' : '+u');
      cadeira('varanda-cadeira-2', 'cadeira de varanda', xv([1.31, 1.75]), ze([0.33, 0.77]), sv < 0 ? '+u' : '-u');
    });
    return out;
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
    mobiliario: mobiliario,
    /* Parede dada por eixo e espessura ({a, b, e}, como em fracoes(n).paredes) em caixa de planta {x, z} */
    parede: paredeSeg,
    /* Caixa envolvente em planta, com a malha e o exterior da entrada: útil para enquadrar plantas. terreno: cota exterior na base da rampa */
    limites: {x: [-D.pegada.x, D.pegada.x], z: [-D.malha.z, 10.3], topo: N.topo, base: baseLaje(0), terreno: N.terreno},
    areas: D.areas
  };
})();
