# Geometria mestre: pressupostos e questões em aberto

Este documento acompanha `geometria-mestre.json`. Explica como as medidas foram lidas, em que referencial estão, o que foi assumido e o que ainda falta confirmar. A fonte é sempre o projeto de arquitetura (folhas 2 a 16). As imagens de conceito servem só de direção artística e não foram usadas para medir. As correções anotadas pelo cliente prevalecem sobre os renders.

## 1. Fonte e método

- As medidas foram lidas nos vetores do PDF (linhas, retângulos e preenchimentos), não em imagens. Cada elemento do JSON indica a folha e o método em `fonte`.
- O PDF não tem cotas, nomes de compartimentos, áreas nem cotas de nível escritas. Os únicos textos dentro dos desenhos são "frigorífico" e "maq lavar roupa". Os nomes das divisões no JSON foram atribuídos pela função (quarto, instalação sanitária, arrumo, sala e cozinha) e não são citações.
- Folhas usadas: 2 (planta do piso 0), 3 a 5 (plantas dos pisos 1 a 3, iguais elemento a elemento), 6 (planta de cobertura), 7 (alçado principal), 8 (alçado lateral direito), 9 (alçado posterior), 10 (alçado lateral esquerdo), 11 a 14 (cortes), 15 e 16 (perspetivas em imagem do sistema pré-fabricado, usadas só para confirmar leituras).
- Não há camadas no PDF. Os tipos de elemento foram distinguidos pela cor e pela espessura do traço (paredes estruturais a cinzento cheio, divisórias com duas placas brancas de 15 mm, portas a cor de azeitona, pilaretes em quadrados de 1,42 pt, malha em módulos de 28,35 x 0,85 pt, juntas de laje a tracejado).
- A verificação foi feita sobrepondo a geometria do JSON, reconvertida em coordenadas de página, à imagem das folhas 3, 2, 7 e 10. As imagens de verificação ficam em `privado/verificacao/` (fora do repositório publicado) porque contêm o desenho do projeto.

## 2. Calibração e escala

- Escala escrita no carimbo: 1:100, em folha A3 de 1191 x 842 pt.
- Fator: 1 m = 28,3465 pt (72 pt por polegada, 25,4 mm por polegada, escala 1:100).
- Verificações independentes do fator:
  - círculo de rotação desenhado nas instalações sanitárias: 42,57 pt = 1,502 m (valor normativo 1,50 m);
  - folhas das portas interiores: 24,09 pt = 0,850 m; portas de entrada das frações: 25,51 pt = 0,900 m;
  - cobertor dos degraus: 7,94 pt = 0,280 m;
  - módulos das lajes alveolares: 34,02 pt = 1,200 m;
  - painéis das empenas: 2,60 / 2,40 / 2,40 / 2,80 / 2,40 / 2,40 / 2,60 m, total 17,60 m, igual à profundidade da pegada.
- Precisão: as coordenadas são dadas ao milímetro, mas a leitura vale cerca de 1 cm (espessura do traço e arredondamentos do desenho).

## 3. Unidades e referencial

- Unidades: metros. Áreas em m². Inclinações em fração (0,03 = 3 %).
- Origem: centro da pegada estrutural (faces exteriores das empenas em x, bordos das lajes de varanda em z) ao nível do pavimento acabado do piso 0.
- x: ao longo das fachadas compridas com varandas, cresce para a direita tal como se lê a planta da folha 3. O lado esquerdo (x negativo) é o das frações T1; o lado direito é o das T2.
- z: perpendicular às fachadas compridas, positivo para a fachada da entrada principal. Nas plantas, +z é o fundo da folha. A fachada +z é a do Alçado Principal (folha 7).
- y: para cima.
- Norte: não está indicado em nenhuma folha (nem seta nem planta de localização). A orientação solar fica por validar.
- Conversão a partir da página:
  - plantas (folhas 2 a 6): x = (px - 538,625) / 28,3465 e z = (py - 420,96) / 28,3465;
  - alçados e cortes (folhas 7, 9, 10, 11, 13): y = (608,47 - py) / 28,3465; na folha 8 a linha de pavimento está 1,91 pt mais abaixo; na folha 14 o desenho está deslocado 3,37 pt para a esquerda e 2,55 pt para cima;
  - folha 9 (alçado posterior) é vista de trás: x = (538,625 - px) / 28,3465;
  - folha 8 (lateral direito, vista de +x): a frente está à esquerda, z = (538,63 - px) / 28,3465;
  - folha 10 (lateral esquerdo, vista de -x): a frente está à direita, z = (px - 538,63) / 28,3465.
- Posição dos cortes (lida nas plantas-chave a 1:500 das próprias folhas): folha 11 em z = +6,64 olhando para -z; folha 12 em z = +5,55 olhando para -z; folha 13 em x = +7,35 olhando para -x; folha 14 em x = -0,35 olhando para -x.

## 4. Níveis principais

| Elemento | Cota (m) |
|---|---|
| Pavimento acabado piso 0 / 1 / 2 / 3 | 0,000 / 3,240 / 6,480 / 9,720 |
| Piso a piso | 3,24 |
| Teto falso (altura livre) | 2,70 acima de cada pavimento |
| Face inferior da laje | 2,91 acima de cada pavimento |
| Laje de cobertura, topo / face inferior | 12,880 / 12,630 |
| Acabamento da cobertura na cumeeira (z = 0) / junto às caleiras | 13,420 / 13,150 |
| Fundo das caleiras | 13,020 |
| Topo das empenas e da malha de cobertura | 13,980 |
| Base das empenas desenhada | -0,750 |
| Patamar exterior de entrada | -0,030 |
| Terreno na base da rampa e do degrau | -0,370 |

Composição de cada piso: revestimento 0,01 + betonilha 0,07 + laje alveolar pré-fabricada 0,25 (alvéolos com vão segundo x) = 0,33 m. Pé-direito livre 2,70 m sob teto falso, com plenum de cerca de 0,20 m.

## 5. Pressupostos

1. Pegada estrutural: 19,60 x 17,60 m (faces exteriores das empenas x bordos das lajes de varanda). Com a malha das varandas: 19,60 x 17,76 m. Área da pegada estrutural: 344,96 m², coerente com os cerca de 340 m² brutos por piso do briefing.
2. Volume fechado: entre as faces interiores das empenas (x = ±9,60) e a face exterior das paredes brancas recuadas (z = ±7,645). A parede de fachada tem 0,33 m (reboco, painel com duas lâminas de betão e núcleo isolante, forra interior). O recuo da parede branca até ao bordo da laje da varanda é 1,155 m.
3. Empenas pré-fabricadas: 0,20 m de espessura, cegas, com 7 painéis de altura total e juntas verticais em z = -8,80, -6,20, -3,80, -1,40, +1,40, +3,80, +6,20, +8,80. Não há juntas horizontais desenhadas. Sobem 1,10 m acima da laje de cobertura e funcionam como platibanda lateral.
4. Parede central: 0,20 m (x = -1,60 a -1,40), de z = ±1,40 a ±8,80, interrompida no núcleo. Divide as varandas e é visível nas fachadas entre dois pilaretes.
5. As frações da frente são o espelho em z das frações do tardoz. Esta simetria é exata na folha 3 e foi assumida como regra no JSON.
6. Os pisos 1, 2 e 3 são iguais (folhas 3, 4 e 5 idênticas). O piso 0 é igual exceto no quadrante da frente direita, onde ficam o átrio de entrada e uma fração mais pequena.
7. O núcleo ocupa x = -5,30 a +5,30 e z = -1,40 a +1,40: elevador à esquerda (caixa interior 2,00 x 2,40 m, porta telescópica de 0,85 m virada para o patamar), patamar ao centro (2,80 x 2,38 m) e escada à direita (dois lanços paralelos de 8 degraus com 1,20 m de largura). O espelho dos degraus (cerca de 0,18 m) é estimado porque não está cotado. O sentido de subida não está indicado.
8. As divisórias interiores têm 0,10 m (duas placas de 15 mm e núcleo). A parede entre frações da frente e do tardoz e as paredes do patamar têm 0,21 m, com placas duplas e isolamento. Todas as divisórias vão do pavimento ao teto falso.
9. Portas interiores: 0,85 m livres x 2,075 m (aro 2,125 m), lidas na folha 11. Portas de entrada das frações: 0,90 m, abrem para dentro das frações.
10. Vãos de fachada: 7 portas de sacada por piso e por fachada comprida, todas com 0,90 m de largura, peitoril 0 e verga a 2,60 m. Centros em x = -7,15; -4,165; -2,75; -0,25; +1,15; +4,15; +7,15, iguais na frente e no tardoz. Não há janelas de peitoril.
11. Pilaretes: tal como desenhados, 21 por fachada comprida, com passo de 1,00 m, centros em x = -9,6 a -1,6 (9 pilaretes) e x = -1,4 a +9,6 (12 pilaretes), em z = ±8,825. Desenhados com 50 x 50 mm; o JSON guarda também a secção de 65 x 65 mm fixada pelo cliente. Vão de cerca de -0,21 até 13,98, com emendas aparentes 0,205 m abaixo de cada pavimento. No piso 0 da frente, os três pilaretes em frente ao átrio (x = -1,4; -0,4; +0,6) terminam sob a banda de malha do piso 1.
12. Malha das varandas: plano exterior em z = ±8,85 a ±8,88, módulos de 1,00 m, bandas de 1,50 m de altura, do fundo da laje para cima: -0,33 a +1,17 em relação a cada pavimento (decisão do cliente de 25 dez 2026; as folhas desenham -0,48 a +1,02). Na cobertura, uma banda contínua de 12,48 a 13,98 entre as faces interiores das empenas faz de platibanda à frente e no tardoz, sem guarda adicional por cima, como pede a correção do cliente. A quadrícula de cerca de 28 mm desenhada pode ser só simbólica.
13. Cobertura: duas águas com cumeeira em z = 0 e caleiras junto aos bordos da frente e do tardoz (z = ±8,37 a ±8,72), pendente de cerca de 3 %. Não há painéis fotovoltaicos, claraboias nem alçapões desenhados.
14. Piso 0: o átrio vai do patamar do núcleo até à fachada da frente, entre a parede central e uma parede de 0,21 m em x = +1,415 a +1,625; tem 23,68 m² incluindo o patamar. Junto à parede central há 4 armários de 0,60 x 3,26 m com função não indicada. A porta de entrada tem 1,20 m (x = -0,65 a +0,55), verga a 2,60 m e sentido de abertura não desenhado.
15. Exterior da entrada: patamar de 1,50 x 1,50 m a -0,03, um degrau de 0,17 m do lado esquerdo e uma rampa de 6,00 x 1,40 m que desce de -0,03 para -0,37 ao longo de +x (5,7 %). O alpendre sob as varandas, à frente do átrio, não tem malha nem pilaretes ao nível do piso 0.
16. Mobiliário: só estão desenhados cozinhas lineares de 0,60 m (máquina de lavar, lava-loiça de 1,20 m, bancada, placa, bancada e frigorífico, da fachada para o interior), armários de entrada de 0,20 m, bancada com lavatório, sanita e círculo de rotação. Camas, sofás, mesas e bases de duche não estão desenhados e o JSON não os inventa.
17. Estados no JSON: "confirmado" quando a medida foi lida nos vetores e é coerente entre folhas; "aproximado" quando houve interpretação ou arredondamento (por exemplo os polígonos das divisões e as áreas); "por validar" quando o desenho não mostra o elemento ou está em conflito com o briefing, com a melhor estimativa e o motivo.

### Ajustes feitos no módulo das páginas (docs/geometria.js)

O JSON mestre fica como foi lido. O gerador (tools/geometria/gerar.js) e o módulo aplicam estes ajustes por cima dele:

18. Postes de 65 mm: a face interior continua no bordo da laje (z = ±8,80), o eixo passa a ±8,8325 e a malha passa para a face exterior do poste, com o plano exterior a ±8,895 (no desenho, ±8,88 com postes de 50 mm). A malha lateral do alpendre encosta à face do poste em x = 1,6 (x = 1,5375 a 1,5675) e assenta na laje do piso 0.
19. Parede central: em cada lado fica em dois troços, interior (|z| = 1,40 a 7,315) e varanda (|z| = 7,645 a 8,80), interrompida pela parede de fachada que passa à frente dela.
20. Piso 0, frente direita: as divisões medidas na folha 2 são o espelho exato das do T1 da frente. As divisórias e a corete vêm desse espelho, sem o septo e o remate da cozinha, que no piso 0 não estão medidos. Por validar.
21. Fotovoltaico (indicativo, não desenhado no projeto): 8 painéis de 8,0 x 2,0 m inclinados a 10 graus, com o bordo baixo 2 cm acima do acabamento e o bordo alto em três apoios de alumínio. O bordo alto fica a cerca de 13,57 m, abaixo do topo da malha da cobertura (13,98).

## 6. Áreas calculadas e áreas indicadas

O PDF não tem áreas escritas. As áreas indicadas pelo cliente (65,71 m² para o T1 e 87,45 m² para o T2) vêm do briefing. As áreas úteis foram calculadas pela fórmula do polígono, divisão a divisão, entre faces de paredes e descontando as divisórias.

| Fração | Área útil calculada | Varanda | Zona bruta com varanda | Área do cliente | Diferença zona menos cliente |
|---|---|---|---|---|---|
| T1 (tardoz e frente) | 50,17 | 9,24 | 65,22 | 65,71 | -0,49 |
| T2 (tardoz e frente) | 67,15 | 12,71 | 87,42 | 87,45 | -0,03 |
| Piso 0, frente direita (desenhada com um quarto) | 50,32 | 9,27 | não aplicável | 87,45 se for T2 | por validar |

"Zona bruta com varanda" mede a fração da face interior da empena à face da parede central, e do bordo da laje da varanda ao eixo da parede entre frações, descontando o núcleo. É o critério que mais se aproxima das áreas do cliente. A soma das quatro áreas do cliente (306,32 m²) também coincide com os cerca de 306 m² úteis por piso do briefing. Assume-se assim que as áreas do cliente incluem varanda e paredes e não são áreas úteis.

Divisões do piso tipo (áreas calculadas, sem área rotulada no PDF):

| Divisão | T1 | T2 |
|---|---|---|
| Quarto junto à empena | 14,14 | 14,15 |
| Quarto central | não existe | 13,67 |
| Instalação sanitária acessível (1,785 x 2,395 m) | 4,28 | 4,28 |
| Arrumo | 1,91 | 1,91 |
| Sala, cozinha, entrada e corredor (espaço contínuo) | 29,84 | 33,14 |
| Total | 50,17 | 67,15 |

## 7. Questões em aberto

1. Pilaretes: o desenho mostra 21 pilaretes por fachada comprida com passo de 1,00 m e 50 mm de secção. O cliente fixou 65 x 65 mm contínuos e alguns renders sugerem um passo maior. Confirmar passo, secção e se as emendas a cada piso são reais.
2. Fração da frente direita no piso 0: está desenhada com um só quarto (50,32 m² úteis), porque perde a faixa junto ao núcleo para o átrio. O briefing fala em 2 T1 e 2 T2 por piso (16 frações). Confirmar a tipologia e a área a anunciar.
3. Critério das áreas: as áreas do cliente não estão no PDF e só batem com o critério de zona bruta com varanda (diferença de 0,03 m² no T2 e de 0,49 m² no T1). Confirmar o critério antes de mostrar áreas no site.
4. Entrada: não há sala técnica nem volume de entrada saliente desenhados. Há apenas os 4 armários do átrio, o patamar exterior, o degrau e a rampa. Também faltam o sentido de abertura da porta de entrada e o corrimão da rampa.
5. Cobertura: não há fotovoltaico desenhado (o briefing fala em cerca de 38 kWp), nem casa de máquinas do elevador ou saída para a cobertura nos cortes. A perspetiva da folha 16 mostra uma pequena caixa aberta junto ao núcleo (cerca de 1,2 a 1,5 m de lado e 0,5 m de altura) e a folha 6 tem um elemento pequeno no topo da escada, provavelmente uma escada de acesso. Confirmar a forma e a posição.
6. Norte não indicado: a orientação do edifício e o percurso do sol ficam por validar.
7. Bases de duche não desenhadas nas instalações sanitárias: confirmar se o duche é de pavimento contínuo.
8. Sentido de subida da escada e altura dos espelhos (0,18 m estimados) não indicados.
9. Função dos 4 armários do átrio (contadores, arrumos do condomínio ou outra).
10. Base das empenas desenhada a -0,75, abaixo do terreno (-0,37 na rampa): confirmar a cota do terreno à volta do edifício, que não está desenhada como linha própria.
11. A quadrícula da malha (cerca de 28 mm) pode ser só simbólica: confirmar a malha real com o fornecedor.
12. Na folha 7 há uma faixa de malha visível abaixo do patamar exterior, entre -0,37 e -0,48, à frente do alpendre. Não foi modelada.

## 8. Verificação feita

- Planta do piso tipo (folha 3): contorno, empenas, parede central, núcleo, divisões, divisórias, portas, vãos, pilaretes e mobiliário sobrepostos à folha, sem desvios visíveis à escala 3:1.
- Planta do piso 0 (folha 2): átrio, armários, fração da frente direita, alpendre, patamar, degrau e rampa sobrepostos à folha, sem desvios visíveis.
- Alçado principal (folha 7): pavimentos, bandas de malha (com a interrupção no alpendre), banda da cobertura, vãos, porta de entrada, pilaretes e rampa sobrepostos à folha, sem desvios visíveis.
- Alçado lateral esquerdo (folha 10): as 8 juntas verticais coincidem com as linhas do desenho.

## 9. Mobiliário indicativo

`G.mobiliario(n, opc)` devolve o mobiliário do piso n em caixas no formato de `G.caixas()`, no grupo `mobiliario`, para os cortes mobilados da landing e da plataforma. Não muda as caixas, as frações nem as plantas do módulo. Opções: `fracao` (id ou lista), `indicativos: false` (só o projeto), `varandas: false`. Papéis: tecido, madeira, lacado, colchao, louca, vegetal, eletro.

Peças do projeto (`projeto: true`, `alturaIndicativa: true`): a planta é a da folha 3; só a altura é indicativa.

| Peça | Altura (m) | Papel |
|---|---|---|
| Módulos de cozinha (bancadas, lava-loiça, placa) | 0 a 0,86 | lacado |
| Máquina de lavar roupa | 0 a 0,86 | eletro |
| Tampo contínuo sobre os módulos, sem o frigorífico | 0,86 a 0,90 | madeira |
| Cuba e placa à face do tampo | 0,90 a 0,906 | eletro |
| Frigorífico | 0 a 1,85 | eletro |
| Armário de entrada | 0 a 2,20 | lacado |
| Bancada de lavatório, suspensa | 0,76 a 0,80 | lacado |
| Lavatório (círculo de 0,40 m, em quadrado) | 0,80 a 0,85 | louca |
| Sanita | 0 a 0,40 | louca |

- O círculo de rotação de 1,50 m não é peça. Fica livre de mobiliário indicativo. No desenho já toca na bancada suspensa do lavatório e na sanita.
- No desenho o frigorífico entra 1,5 cm no remate da cozinha. O módulo recorta as peças do projeto pela face da parede quando entram até 3 cm.
- Piso 0, frente direita: a folha 2 desenha cozinha, armário de entrada e louças, mas o JSON mestre não os tem em polígono. O gerador põe-nos em `dados.piso0.fracaoFrenteDireita` (`moveisDerivados`, `portasDerivadas`, `portaEntrada`). Cozinha, louças e portas interiores são o espelho do T1 da frente; a cozinha encosta à parede do átrio e coincide com a zona da nota do JSON mestre. O armário de entrada (x 1,625 a 3,255; z 2,79 a 3,015; portas para -z) foi lido nos vetores da folha 2. O remate de 0,10 m atrás dele (z 3,015 a 3,115) também está na folha 2, mas não entra nas paredes para não mudar as caixas. `fracoes(0)` e as plantas ficam como estavam. Por validar.

Peças indicativas (`indicativo: true`), que o projeto não desenha:

| Divisão | Peça e posição | Planta (m) | Altura (m) |
|---|---|---|---|
| Quarto junto à empena | Cama de casal com a cabeceira estofada contra a empena; estrado, colchão, colcha e duas almofadas | 1,60 x 2,00, cabeceira 0,08 | estrado 0,30; colchão 0,52; cabeceira 1,10 |
| | Duas mesas de cabeceira | 0,40 x 0,45 | 0,50 |
| | Roupeiro contra a parede da instalação sanitária, até à porta; 0,95 m livres à frente | 1,90 x 0,60 | 2,20 |
| Quarto central do T2 | Cama de solteiro encostada à parede do outro quarto, cabeceira na parede do corredor | 0,90 x 2,00, cabeceira 0,06 | colchão 0,50; cabeceira 0,95 |
| | Mesa de cabeceira | 0,40 x 0,40 | 0,50 |
| | Secretária na fachada, ao lado da porta de sacada, e cadeira | 1,20 x 0,60; 0,44 x 0,44 | 0,75; costas 0,88 |
| Sala | Móvel de televisão e televisão na fachada, ao lado da porta de sacada | 1,20 x 0,40; 1,10 x 0,05 | 0,45; 1,10 |
| | Planta em vaso no canto da fachada | vaso 0,30; folhagem 0,42 | 1,35 |
| | Tapete fino; mesa baixa assente nele | 1,45 x 1,30; 1,00 x 0,50 | 0,012; 0,40 |
| | Sofá virado para a televisão: assento, costas e dois braços | 1,80 x 0,85 | assento 0,44; costas 0,84 |
| | Mesa de jantar entre o sofá e o corredor, a caminho da cozinha; quatro cadeiras | 1,20 x 0,80; 0,44 x 0,44 | 0,75; costas 0,88 |
| Varanda | Mesa pequena e duas cadeiras no topo junto à empena, para lá da última porta | 0,60 x 0,60; 0,44 x 0,44 | 0,73 |

- A sala arruma-se a partir da divisória do quarto, que é cega desse lado. A faixa do lado da cozinha fica livre do corredor às portas de sacada: 0,95 m junto ao sofá e 1,25 m junto à mesa. No T2 e na frente direita do piso 0 a disposição é a mesma, em espelho.
- Aos pés da cama de casal ficam 0,92 m livres até à divisória da sala.
- A fração da frente direita do piso 0 está desenhada com um só quarto e é mobilada assim (ver questão 2).

Verificado por código, em todos os pisos e frações: nenhuma peça entra nas paredes interiores, nas paredes de fachada (face interior a ±7,315), nas empenas (|x| > 9,60), na parede central, no núcleo, no átrio, nas coretes ou noutra peça (em 3D: a mesa baixa assenta no tapete e as cadeiras entram 0,15 m sob o tampo, abaixo dele); o quadrado de abertura de cada porta interior e de entrada fica livre dos dois lados da parede; ficam 0,90 m livres à frente de cada vão de fachada, dentro e na varanda; os círculos de rotação ficam livres; há passagem de 0,90 m da porta de entrada a todas as portas e vãos de cada fração.
