# PoliLiving: guia de passagem

Estado do projeto a 6 de dezembro de 2026, para quem pegar nele a seguir.

## O que é

PoliLiving é a linha de habitação acessível da Poliune para municípios, para arrendamento ou venda, entregue chave na mão: edifícios-tipo replicáveis em painéis pré-fabricados (lajes e painéis estruturais pré-fabricados, paredes de limite Baupanel), com monitorização passiva, partilha da energia solar por permilagem e um servidor local de gestão. O primeiro edifício é o projeto "Renda Acessível", em Pombal: 16 fogos, quatro por piso em quatro pisos (piso 0 a 3), dois T1 e dois T2 por piso, cobertura fotovoltaica de cerca de 38 kWp, solar térmico, bomba de calor para AQS, VMC e ar condicionado.

## Onde está cada coisa

| Pasta | Conteúdo |
| --- | --- |
| `docs/` | O site publicado no GitHub Pages: `index.html` (página de apresentação) e `plataforma.html` (plataforma de gestão simulada). Fontes em `docs/fonts/`, imagem de partilha em `docs/img/`. O 3D das duas páginas lê dois módulos partilhados: `geometria.js` (`POLI_GEO`, a forma do edifício, gerada a partir da geometria mestre) e `materiais.js` (`POLI_MAT`, o aspeto: materiais, luz, céu, chão e relva, plano de corte, rede lisa ao longe, resolução e anti-serrilhado). `docs/img/v2/` tem os cartazes da landing: os quadros fixos de cada passo em WebP, claro e escuro, em 720, 1280 e 1600 de largura, e o esboço da capa (`esboco-0-*`), que aparece só com CSS enquanto o 3D carrega. |
| `handoff/design-system/` | O sistema de design PoliLiving: `README.md` (livro de marca), `tokens.json` (cores, tipografia, espaçamentos), `components/` (pré-visualizações e guias), `assets/Logos/` e `assets/Parceiros/` (logótipos das entidades de "Parceiros.", iguais às cópias inline da landing). |
| `handoff/apresentacao/` | A apresentação inicial, 16 folhas 16:9: `deck.json` (ordem), `deck.css`, `slides/*.html`. As imagens do logótipo Poliune nas folhas apontam para ficheiros da plataforma onde a apresentação foi publicada; substituir por `handoff/design-system/assets/Logos/` se for preciso reconstruir. As fontes referidas em `deck.json` estão em `docs/fonts/`. |
| `handoff/docs/` | Exportações em Markdown dos documentos: a estratégia de gestão e partilha solar, e o business plan anterior (desatualizado: foi feito para 20 fogos e para um modelo de gestão que ficou por definir). Também o guia de instalação Home Assistant (`deployment-home-assistant.md`), o relatório dos skills e os registos DNS do domínio. |
| `handoff/briefs/` | `brief-v2.txt`, o briefing acumulado com todas as decisões do cliente por ordem (a última secção manda), e `spec.txt`, a especificação de design que serviu de base. Nomes de ferramentas externas foram retirados. |
| `handoff/imagens/` | Imagem do logótipo para grupos de mensagens, clara e escura. |
| `handoff/v2/geometria/` | A geometria mestre (`geometria-mestre.json`) lida do projeto de arquitetura, os pressupostos e questões em aberto (`pressupostos.md`) e o manifesto das cenas (`manifesto-cenas.json`: para cada cena da landing e da plataforma, os nós da geometria mestre, a câmara, a luz, o cartaz WebP e o que é indicativo). Os documentos de referência do projeto ficam fora do git, em `privado/`. |
| `handoff/v2/` | `site-coverage.json`, o inventário de cada vista e estado do site (145 entradas) com a aceitação da v3, a evidência e o comando que a reproduz; `capturas/`, seis folhas WebP antes e depois (v2 publicada contra v3). |
| `tools/geometria/` | `gerar.js` reescreve o bloco de dados de `docs/geometria.js` a partir da geometria mestre: `node tools/geometria/gerar.js`. |
| `tools/preview/` | `render.js`, captura de ecrã das páginas a 1x com Playwright, usada para provar que cada alteração não dá erros; `captura.js`, captura à densidade real do aparelho com medidas das telas e tempos de fotograma; `cartazes.js`, que refaz os cartazes de `docs/img/v2/` (ver abaixo). |

## Regras que o cliente fixou

- Design system e logótipo PoliLiving intocáveis: quadrado laranja, "Poli" a negrito e "Living" normal, fonte Aileron (pesos 400, 600 e 700; nunca 300, nunca monoespaçada), cores papel, betão e laranja Poliune.
- Simples e fácil de apanhar: uma ideia por ecrã, uma frase por vista, o resto escondido em "Mais". A página de apresentação tem um orçamento de palavras (ver briefing).
- Tom profissional e operacional, sem frases de efeito.
- Nos textos do produto, nunca escrever "Vigobloco": dizer "pré-fabricado". O nome da empresa só aparece na secção das entidades da landing ("Parceiros."; decisão do cliente a 6 de dezembro de 2026). Escrever sempre "Baupanel".
- Nunca nomear no produto ferramentas, skills, assistentes de IA ou repositórios usados para o construir. Créditos permitidos: "Dados meteorológicos: Open-Meteo" e a secção das entidades da landing (ver Entidades do projeto).
- Português europeu, sem travessões nem duplo hífen. Valores sem IVA com a nota "Acresce IVA à taxa em vigor." onde aparecem valores.
- Proteção de dados (decisão do cliente a 6 de dezembro de 2026; substitui a regra anterior, em que o administrador só via as leituras do interior com o consentimento do inquilino):
  - As leituras do interior de cada casa (temperatura, humidade, CO2 do quarto, fuga de água, filtro da VMC, energia da fração) vão para o servidor do edifício. Base: cláusula no contrato de arrendamento, com um anexo de informação sobre dados pessoais e finalidade fechada: manutenção e segurança do edifício (humidade e condensação, ventilação, fugas de água, filtro da VMC, avarias de sensores, energia e repartição solar). Nunca para controlar ocupação, presença ou hábitos do inquilino; não há sensores de movimento.
  - O administrador vê sempre estados, alertas e médias de cada fração. O detalhe das leituras do interior de uma fração só abre quando há um alerta ativo ou um pedido de manutenção nessa fração, com um motivo escrito; o acesso dura um prazo limitado ligado ao alerta ou ao pedido (a plataforma simulada usa 30 dias, marcado como valor de simulação). O prazo de conservação dos dados fica definido no contrato.
  - Cada consulta fica registada (quem, quando, motivo). O inquilino vê tudo da sua casa e o registo de acessos no ecrã da casa, e pode pedir uma cópia dos seus dados. Não há botão de dar ou retirar consentimento.
  - O assistente local só usa as leituras do interior de uma fração com alerta ativo ou pedido de manutenção nessa fração, e diz o motivo. Exceção, a confirmar com o cliente: os textos e relatórios para o próprio inquilino, entregues só a essa fração, usam contadores, médias e alertas, sem essa base; a regra do alerta ou pedido fica para o que serve a administração.
  - O filtro da VMC (vida restante) conta como estado de equipamento e o consumo de cada fração a cada 15 minutos serve a partilha solar: o administrador vê os dois sempre. O detalhe que depende de base é o das divisões.
  - Entre inquilinos a separação é total: os dados de uma fração nunca chegam a outra. Solução técnica em `handoff/docs/deployment-home-assistant.md`, secção 7.
- Na plataforma, escolher uma fração ou mudar a hora atualiza no lugar, sem a página saltar para o topo. Em ecrãs tácteis o 3D não se arrasta: roda sozinho e a lista é o comando.
- Entidades do projeto (decisão do cliente a 6 de dezembro de 2026): a landing tem a secção "Parceiros.", entre "Custos por casa." e o fecho, com as entidades por esta ordem e só os papéis que o cliente confirmou:
  - Poliune: "Promoção, construção e gestão". PoliLiving é "Uma marca Poliune"; no plano de negócio a Poliune entra com capital, construção e gestão.
  - Buildity: "Inteligência artificial e monitorização". É a empresa por trás da tecnologia de inteligência artificial e de monitorização do edifício (sensores, plataforma e assistente local). Entrada própria e igual às outras: nunca "grupo", "marca Poliune" nem frase de propriedade ou hierarquia entre a Poliune e a Buildity.
  - Universidade de Leiria e Oeste e Vigobloco, numa só entrada: "Desenvolvimento da estrutura pré-fabricada". Desenvolveram em conjunto a estrutura pré-fabricada (lajes e painéis). Não dizer que a Universidade fabrica, ensaia ou monitoriza, nem que a Vigobloco faz mais do que isto. A Universidade de Leiria e Oeste sucede ao Instituto Politécnico de Leiria, extinto pelo Decreto-Lei n.º 135/2026, de 9 de julho; o nome novo é o que a própria instituição usa em ipleiria.pt.
  - Câmara Municipal de Pombal (decisão do cliente a 16 de dezembro de 2026), quarta e última entrada: "Câmara Municipal" (o cliente tirou "apoio institucional" a 17 de dezembro de 2026). Não lhe dar outro papel. Entra pelo logótipo do Município, o do cabeçalho de cm-pombal.pt, só com a palavra POMBAL; não se usa a versão com a assinatura do território, "Centro Natural de Portugal".
  - Logótipos (decisão do cliente a 15 de dezembro de 2026, publicada, que substitui a regra dos nomes só em texto; a Câmara Municipal de Pombal entrou da mesma forma a 16 de dezembro de 2026; autorizações das entidades: ver Questões em aberto, Entidades da landing, ponto 1): cada entidade aparece pelo seu logótipo, numa só cor, a do texto (`ink`), para seguir o tema claro e escuro, sem gradientes, sombras nem filtros. O nome fica no `dt` em `.sr`, para leitores de ecrã, e não conta nas palavras visíveis. Os logótipos não são ligações.
  - SVG inline na página, com `fill="currentColor"` e `aria-hidden="true"`. Cópias iguais, fora do site, em `handoff/design-system/assets/Parceiros/` (`poliune.svg`, `buildity.svg`, `ulo.svg`, `vigobloco.svg`, `pombal.svg`), com o mesmo `viewBox` e o mesmo traçado: a página não as lê, e quem mudar um logótipo muda os dois sítios. Fontes, todas dos sites oficiais: Buildity em SVG (buildity.ai, `brand/logo_dark.svg`), só arredondado e sem recorte; Universidade de Leiria e Oeste em SVG (cabeçalho de ipleiria.pt), só sem atributos; Câmara Municipal de Pombal em SVG (logótipo do cabeçalho de cm-pombal.pt), só com as seis letras de POMBAL: sai o desenho de "Centro Natural de Portugal", que o ficheiro traz a branco, as letras perdem as seis cores e ficam todas numa cor, com o mesmo traçado, e o `viewBox` passa a ser o das letras (`0 0 656 97.7`); Poliune (poliune.pt, `assets/logos/poliune-white.png`, 632 x 241) e Vigobloco (vigobloco.pt, `themes/front/images/logo.png`, 305 x 65, o maior que o site tem) só em PNG, vetorizados com potrace a partir da cobertura (alfa), sem redesenhar nem mudar proporções; a Vigobloco perde o azul e o cinzento e fica toda numa cor. Não redesenhar as marcas nem lhes dar outra cor que não a do texto.
  - Equilíbrio ótico, não a mesma altura: área aparente igual, corrigida pela densidade da tinta, por isso o largo fica mais baixo e o compacto mais alto. Larguras: Poliune 120 px, Buildity 114 e Vigobloco 154, fixas, e Universidade de Leiria e Oeste de 140 a 160, com o par do terceiro cartão lado a lado a `space-6`, centrado na vertical. A Universidade cresce até 160 px só no espaço que sobra ao lado da Vigobloco (160 px a partir de uma janela de 370 px de largura; 150 px numa de 360), porque o nome da Universidade está nas duas linhas pequenas da marca. Quando falta largura (abaixo de 350 px), o par encolhe junto pelo `flex-shrink`. Buildity e Vigobloco descem 4% e 8% da própria altura para a massa das letras ficar ao centro da faixa. Câmara Municipal de Pombal 136 px, fixa, com 20 px de altura: POMBAL, de letras cheias, é a marca mais densa (a tinta cobre 68% da caixa, contra 23 a 45% nas outras) e por isso a mais baixa. Com 136 px, a raiz quarta de (área da caixa x área de tinta) dá 47,7 px, na média das três marcas de uma só peça (Poliune 48,3, Buildity 46,1 e Vigobloco 49,6); sem deslocamento, porque as letras enchem a caixa por igual.
  - Limite das próprias marcas: com densidade 1 (ecrãs de portátil e de secretária sem alta densidade), o texto pequeno dentro dos logótipos não se lê. Cada uma das duas linhas "Universidade" e "Leiria • Oeste" mede 5,9 px de altura com o logótipo a 160 px (5,1 px a 140), "PRÉ-FABRICADOS" da Vigobloco 4,4 px e "SOLID WORKS" da Poliune 5,8 px; com densidade 2 lê-se. O nome de cada entidade está no `.sr`. O tamanho mínimo da marca da Universidade nas suas normas gráficas fica por confirmar (a página das normas não abriu).
  - Disposição com quatro entradas: a partir de 900 px, duas e duas, com a segunda fila aberta por um filete (`line`) a toda a largura e uma régua entre as colunas; os papéis ficam na mesma linha dentro de cada fila. Três colunas, como em "Chave na mão", deixavam a Câmara sozinha numa segunda fila, com dois terços da faixa vazios; com duas e duas as colunas deixam de cair nas de "Chave na mão", mas "Custos por casa." fica entre as duas secções. Abaixo de 900 px, lista centrada.
  - A Câmara Municipal de Pombal nomeia-se na secção "Parceiros.", pelo logótipo, com o nome em `.sr` (decisão do cliente a 16 de dezembro de 2026, que substitui a regra de não a nomear). Fora da secção, os textos ficam como estavam: "Projeto-piloto em Pombal" e "Renda Acessível, Pombal".

## Como verificar uma alteração

As três ferramentas precisam de Playwright com Chromium. `NODE_PATH` aponta para a pasta onde o Playwright está instalado (aqui, a instalação global do npm). As bibliotecas externas das páginas são servidas a partir de `tools/preview/vendor/` para o teste não depender da rede.

```
cd tools/preview
NODE_PATH="$(npm root -g)" node render.js ../../docs index.html /tmp/out 1440 900 none "y0,y2700,hover:.passo.ativo [data-hotspot]:not([hidden])"
NODE_PATH="$(npm root -g)" node render.js ../../docs plataforma.html /tmp/out 390 844 admin "edificio,tap:[data-unit='3.2']"
```

`render.js` captura a 1x e imprime "no errors" quando a página não deu erros. Passos: um nome de rota (captura da página inteira), `yNNNN` (desloca e captura o ecrã), `hover:<seletor>` (na landing, só os pontos do passo ativo se podem apontar: `.passo.ativo [data-hotspot]:not([hidden])`), `tap:<seletor>`, `click:<seletor>` (imprime a posição de scroll antes e depois, para confirmar que a página não saltou).

Para ver o 3D como num aparelho real (densidade, anti-serrilhado, toque), usar `captura.js`:

```
cd tools/preview
NODE_PATH="$(npm root -g)" node captura.js ../../docs index.html /tmp/v3 portatil none "y0,y900,y1800,y2700,y3600,y4500"
NODE_PATH="$(npm root -g)" node captura.js ../../docs index.html /tmp/v3 telemovel none "y0,y664,y1328,y1992,y2656,y3320"
NODE_PATH="$(npm root -g)" node captura.js ../../docs plataforma.html#edificio /tmp/v3 telemovel admin "#edificio,tap:[data-unit='3.2']"
NODE_PATH="$(npm root -g)" node captura.js ../../docs plataforma.html#casa /tmp/v3 telemovel tenant "#casa,#t-edificio" reduzido
NODE_PATH="$(npm root -g)" node captura.js ../../docs index.html /tmp/v3 portatil none "y0,espera:3000,rolar:900"
```

Aparelhos: `telemovel` (iPhone 13, janela 390 x 664 CSS a 3x, toque), `deitado` (844 x 390 a 3x), `portatil` (1440 x 900 a 2x) ou `LxA@D` (por exemplo `1366x768@1`). Passos: `yNNNN`, `ver:<seletor>`, `#rota`, `tap:` e `click:<seletor>` (scroll antes e depois), `passar:<seletor>` (rato por cima), `tecla:<nome>` (por exemplo `tecla:Escape`), `espera:NNNN`, e `fotogramas:NNNN` ou `rolar:NNNN` para tempos de fotograma. Opções: `escuro`, `reduzido` (movimento reduzido), `semwebgl`. Cada captura imprime uma linha JSON com o tamanho de cada tela em píxeis do aparelho e CSS, se tem anti-serrilhado (MSAA), a posição de scroll, o passo ativo da landing, o `data-state` e os erros. Os passos separam-se por vírgulas, por isso os seletores não podem ter vírgulas. A página aceita `?qualidade=alta`, `media` ou `baixa` para forçar um perfil de qualidade.

Cada entrada de `handoff/v2/site-coverage.json` tem a aceitação da v3, a evidência (`evidencia_v3`), o que falta (`falta`) e, em `captura_v3`, o comando que a reproduz ou a folha de `handoff/v2/capturas/` onde se vê. As medidas de rede lenta e de mudança de preferência a meio da visita vêm de testes desta ronda que o `captura.js` não repete (ver a entrada). Os 31 comandos `captura.js` aí citados correram de novo a 6 de dezembro de 2026 sem erros.

## Versão 3: o 3D realista

O ramo `gd/site-v3-realista` muda o 3D das duas páginas e o que o acompanha: cartazes, avisos de "indicativo" junto ao modelo, mensagens sem WebGL ou sem JavaScript. Na plataforma mudam também a disposição com o telemóvel deitado e o toque no perfil antes de a página acabar de carregar. Os textos das secções da landing e as vistas da plataforma sem 3D ficam iguais à v2 publicada, salvo o modelo de privacidade de 6 de dezembro de 2026 (ver Proteção de dados): a ficha Privacidade da landing e, na plataforma, o detalhe da fração, a vista Frações e os relatórios de entrada e saída, o assistente local, a escolha de perfil, os acessos no ecrã da casa, as notas de rodapé do Estado e da Partilha solar e a frase da humidade no relatório de cada fração. Também muda a landing com a secção das entidades de 6 de dezembro de 2026 (ver Entidades do projeto), com os logótipos de 15 de dezembro de 2026 (a confirmar) e a Câmara Municipal de Pombal de 16 de dezembro de 2026: a secção nova "Parceiros." e, para caber no orçamento de palavras, seis cortes de texto repetido em "Chave na mão.", em "Custos por casa." e no rodapé (lista em Medidas da v3).

- Forma e aspeto separados. A forma sai de `docs/geometria.js` (`POLI_GEO`, 433 caixas com ids estáveis, nos grupos estrutura, fachada, núcleo, interior, cobertura, pv e exterior). O aspeto sai de `docs/materiais.js` (`POLI_MAT`, versão 1.1): materiais de parede, painel, rede e alumínio, céu e sol, chão e relva, plano de corte, rede lisa ao longe, resolução e anti-serrilhado. Não desenhar caixas nem materiais à parte nas páginas; a documentação de cada função está no topo de cada módulo.
- Luz. Céu de ambiente gerado no próprio navegador e sol com direção e sombras. Na landing o sol está fixo (azimute 135, elevação 48; 85 no corte); na plataforma segue a hora simulada e a posição de Pombal, e de noite fica só a luz do céu. O norte não está no projeto: o código usa `NORTE = 0` (entrada virada a sul) até haver confirmação.
- Resolução. Não há um teto fixo de densidade: cada tela tem um orçamento de píxeis do aparelho, parado e em movimento, por perfil (alto 5,4 e 3,4 milhões; médio 5,2 e 2,2; baixo 1,3 e 1,1), com densidade máxima 3x e nunca abaixo de 1x. O telemóvel desenha à densidade inteira do ecrã (3x); uma tela grande desce até caber. O perfil sai do aparelho (núcleos, memória, poupança de dados), não da largura do ecrã; só os aparelhos fracos descem ao baixo, que também reduz sombras e texturas.
- Anti-serrilhado (MSAA). Ligado sempre que a densidade fica abaixo de 2,5x ou a tela não passa de 1,6 milhões de píxeis do aparelho; acima disso a densidade desce até caber, desde que fique perto de 2,5x ou mais; se não couber, o MSAA desliga e a densidade mantém-se. O MSAA fixa-se quando a tela é criada: um telemóvel que abre a landing já deitado fica sem ele. A rede passa a superfície lisa quando cada losango fica abaixo de 3 píxeis do aparelho (com 15 % de histerese), para não cintilar.
- Relva. A mesma nas duas páginas (cor, luz e forma em `RELVA`), com sombra de contacto junto às paredes (`CONTACTO`). Na landing a relva fica a 16 px de cada borda do quadro e a 24 px da coluna de texto; na plataforma o chão é o perfil compacto, com uma faixa de relva de 1,6 a 2,6 m que desvanece para o fundo da página; no tema escuro a relva quase não se vê.
- Cartazes. Os quadros fixos de cada passo são desenhados pela própria página em WebGL com movimento reduzido e gravados em WebP por `cartazes.js`. Servem quem não tem WebGL ou JavaScript (`picture` em `noscript` em cada figura) e a espera do 3D. O esboço da capa aparece só com CSS antes de qualquer script.
- Cenas. `handoff/v2/geometria/manifesto-cenas.json` descreve as 11 cenas: esboço, passos 0 a 5 e fecho da landing, o edifício do administrador e do inquilino e o corte da casa do inquilino. Não há ficheiros GLB nem .blend: a cena monta-se no navegador a partir dos dois módulos.

### Cartazes

Sempre que a landing mudar o que se vê nos passos (geometria, materiais, luz, enquadramento ou margens do guião), refazer os cartazes:

```
cd tools/preview
NODE_PATH="$(npm root -g)" node cartazes.js
```

Grava em `docs/img/v2/` 44 ficheiros: 36 cartazes dos passos (6 passos, claro e escuro, em 720, 1280 e 1600), 2 do fecho (claro e escuro, em 1600) e 6 do esboço da capa (claro e escuro, nas três larguras). Imprime as larguras reais do esboço recortado: vão à mão no `srcset` do esboço e nas duas linhas de pré-carga (`<link rel="preload" as="image">`) de `index.html`. O total de `docs/img/v2/` tem de ficar abaixo de 2 000 000 bytes (`du -cb docs/img/v2/*`); a qualidade WebP por omissão (73) foi escolhida para isso. Requer também python3 com Pillow.

- O esboço da capa sai recortado à caixa do modelo com 2 % de folga, e a página mostra-o contido nas margens do passo 0, com a mesma folga devolvida por CSS. Se as margens do passo 0 mudarem, mudar também `.esboco img` em `index.html`.
- O Chromium usado nos testes desenha WebGL por software (SwiftShader). As capturas servem para comparar imagens, mas os quadros por segundo e os tempos de transição medidos assim não representam um telemóvel ou portátil reais: confirmar a fluidez em aparelho.

## Medidas da v3

Medidas a 6 de dezembro de 2026 sobre a árvore de trabalho do ramo `gd/site-v3-realista` (tamanhos de `index.html`, `plataforma.html` e `docs/` medidos de novo depois do modelo de privacidade; `index.html`, `docs/` e a primeira carga da landing, de novo depois da secção das entidades; `index.html`, `plataforma.html`, `docs/` e as duas primeiras cargas, de novo a 15 de dezembro de 2026, com os logótipos; `index.html`, `docs/` e a primeira carga da landing, de novo a 16 de dezembro de 2026, com a Câmara Municipal de Pombal), com Chromium 158 (Playwright 1.63) e WebGL por software (SwiftShader, ANGLE sobre Vulkan) num Xeon de 2,3 GHz com 4 núcleos virtuais. Os tempos não representam um aparelho real; servem para comparar versões na mesma máquina.

Tamanho dos recursos, em bytes (gzip -9 entre parênteses):

| Ficheiro | v3 | v2 publicada |
| --- | --- | --- |
| `index.html` | 179 868 (54 380) | 166 632 (43 214) |
| `plataforma.html` | 215 966 (71 613) | 178 335 (57 703) |
| `geometria.js` | 48 025 (13 191) | 31 952 (8 760) |
| `materiais.js` | 89 749 (30 043) | não existia |
| three r128, `three.min.js` | 603 445 (148 737) | igual |
| GSAP 3.12.5 e ScrollTrigger | 72 214 (28 012) e 43 380 (17 663) | igual |
| `OrbitControls.js` (só a plataforma) | 26 375 (5 396) | igual |
| Aileron 400, 600 e 700 | 17 044, 18 008 e 18 204 | igual |
| Cartazes `docs/img/v2/` (44) | 1 888 972 (720: 311 166; 1280: 651 342; 1600: 926 464) | não existiam |
| Pasta `docs/` (`du -sb docs`) | 2 711 129 | 592 913 |

- Primeira carga, comprimida e sem imagens: landing 345 277 bytes (HTML, dois módulos, três bibliotecas e três fontes) mais o esboço da capa (20 a 55 kB conforme a largura); plataforma 322 236 bytes. Medido a 15 de dezembro de 2026 e, na landing, de novo a 16 de dezembro de 2026. Os quatro logótipos inline de 15 de dezembro de 2026 somam 27 468 bytes no HTML da landing (de 148 840 para 177 509 bytes com o CSS da secção; comprimido, de 42 156 para 53 509, mais 11 353 bytes na primeira carga). O da Câmara Municipal de Pombal soma 1 719 bytes; com a entrada e o CSS, o HTML passa de 177 509 para 179 868 bytes (comprimido, mais 866 bytes na primeira carga).
- O maior cartaz é `passo-5-escuro-1600.webp` (79 496 bytes). Ficam publicados sem uso `Aileron-300.woff2` (17 748) e `archivo-wdth.woff2` (90 104): retirá-los é decisão do cliente.
- Palavras visíveis na landing a 390 px: 292, com a Câmara Municipal de Pombal (16 de dezembro de 2026: o papel "Câmara Municipal" soma 2 palavras, depois de o cliente tirar "apoio institucional" a 17 de dezembro de 2026 e o nome fica em `.sr`); 290 só com os quatro logótipos de "Parceiros." (os nomes das entidades passaram a `.sr` a 15 de dezembro de 2026); 298 com os nomes em texto (antes da secção, 299 pela mesma contagem; v2 publicada: 296; orçamento 300). Contagem: palavras do texto visível do `body` a 390 x 844, menos `.sr` e `.saltar`. A secção somava 21 palavras com os nomes em texto (13 com os logótipos) e os cortes tiram 22, sem perder informação visível:
  - em "Chave na mão.", "com prazo e custo controlados" (já no passo 1 e no passo 5) e "do edifício";
  - no lead dos custos, "por casa, por piso e por edifício" (são as colunas da tabela);
  - "2 T1 + 2 T2" passa a "4 casas" (a composição está no passo 2);
  - no rodapé, a assinatura "Casas que duram." (já é o título da capa) e a terceira ligação "Ver a plataforma" (ficam a do cabeçalho e a do fecho). Estes dois cortes mudam o rodapé que o cliente fixou a 3 de dezembro de 2026 e ficam pendentes da decisão dele (ver Questões em aberto, Entidades da landing, ponto 3).
- "66 m² úteis" e "87 m² úteis" ficam até o cliente decidir o critério das áreas.

Telas 3D em píxeis do aparelho (todas com MSAA, salvo indicação):

| Vista | v3 | v2 publicada |
| --- | --- | --- |
| Landing, portátil 1440 x 900 a 2x | 2880 x 1800 | 2880 x 1800 |
| Landing, telemóvel 390 x 664 a 3x | 1170 x 876 | 780 x 584 |
| Landing, telemóvel deitado 844 x 390 a 3x | 2532 x 1170, sem MSAA quando abre já deitado | |
| Landing, 820 x 1180 a 2x; 1024 x 768 a 2x; 1366 x 768 a 1x | 1640 x 1228; 2048 x 1536; 1366 x 768 | |
| Plataforma, administrador no portátil | 1268 x 792 (634 x 396 CSS) | |
| Plataforma, administrador no telemóvel | 1074 x 717 | |
| Plataforma, inquilino no telemóvel, casa e edifício | 1074 x 906 e 1074 x 1074 | 537 x 453 e 537 x 537 |
| Plataforma, telemóvel deitado, administrador e inquilino | 2189 x 706 e 1990 x 735 | |

Tempos de fotograma (SwiftShader, não um aparelho real), intervalo entre quadros desenhados, de duas ou três corridas na mesma máquina:

- Landing no portátil, a rolar de 0 a 900: mediana 550 a 617 ms, percentil 90 de 717 a 933 ms, tarefa longa maior entre 875 e 982 ms.
- Landing no telemóvel, a rolar de 0 a 664: mediana 217 a 267 ms, percentil 90 de 333 a 417 ms, tarefa longa maior entre 513 e 594 ms.
- Plataforma, rotação do administrador: 283 a 300 ms no portátil (percentil 90 de 300 a 317 ms) e 233 ms no telemóvel (uma corrida).

Outras verificações desta ronda: nenhum erro de página em todas as capturas; CLS 0 na carga da landing no portátil e no telemóvel; escolher uma fração por clique ou toque não move a página (scroll 0/0, 409/409, 1063/1063); a ordem de foco e o Escape funcionam; o scroll inverso passa pelos passos 5 a 0 por ordem; perder o contexto WebGL na landing mantém a posição e passa à versão parada, e na plataforma, sem restauro, mostra o texto de recurso; sem WebGL, a landing mostra os cartazes e a plataforma o texto de recurso ou a planta. Em rede lenta (2 s de latência e 50 kB/s, servidor local com gzip), no telemóvel: o texto aparece aos 2,2 s, o esboço aos 7,2 s e o 3D aos 13,7 s na landing (CLS 0,0045), e a plataforma mostra o 3D aos 12,1 s (CLS 0,0094), sem erros nem versão parada. As bibliotecas foram servidas localmente nesse teste, por isso a latência das CDN não está medida.

## Publicação

O GitHub Pages serve a pasta `docs/` do ramo escolhido nas definições (Settings, Pages, pasta /docs). Cada push nesse ramo publica. Endereço: https://poli.living. A v3 está no ramo `gd/site-v3-realista` e não está publicada: o Pages só muda de ramo por decisão do cliente. No DNS do domínio só ficam os quatro A e os quatro AAAA do GitHub e o CNAME www; os A 15.197.148.33 e 3.33.130.190 (estacionamento do registador) impedem o certificado HTTPS.

## Questões em aberto

Só o cliente ou o projeto as resolvem. Até lá, o site marca como indicativo o que não está no projeto. Os pormenores de leitura estão em `handoff/v2/geometria/pressupostos.md`, secção 7.

- Norte: não está indicado em nenhuma folha do projeto. O código usa `NORTE = 0` (entrada virada a sul); a direção do sol na plataforma e a orientação dos painéis dependem disto.
- Tipologia da fração 0.3 (piso 0, frente à direita): desenhada com um só quarto (50,32 m² úteis), porque o átrio lhe tira uma faixa; o briefing conta dois T1 e dois T2 por piso. Muda a área anunciada e a permilagem.
- Critério das áreas: o site mostra 66 e 87 m²; o cliente indicou 65,71 e 87,45 m²; as áreas úteis calculadas são 50,17 e 67,15 m². As áreas do cliente só batem com a zona bruta com varanda. As permilagens da partilha solar saem destas áreas.
- Número de sensores: a landing desenha 17 (8 na fachada, 3 na cobertura, 6 nas juntas), o cartão da cobertura diz "8 pontos" com "Indicativo." e a plataforma conta 23 sensores. Fixar o número e a posição.
- Solar térmico: está no briefing e a landing nomeia-o no passo 4 ("Água quente: Solar térmico"), mas não está desenhado no projeto nem no 3D. Fixar coletores, posição e se entram no desenho.
- Fotovoltaico: não está desenhado no projeto. O site desenha 8 painéis de 8 x 2 m a 10°, indicativos; a simulação de energia da plataforma usa 30° e azimute 180; os 38 kWp vêm do briefing. Fixar a configuração e alinhar desenho e simulação.
- Postes: o desenho tem 21 por fachada comprida, com passo de 1,00 m e 50 mm de secção; o cliente fixou 65 x 65 mm contínuos e alguns renders sugerem passo maior. Confirmar passo, secção e se as emendas a cada piso são reais.
- Cobertura: casa das máquinas do elevador ou saída para a cobertura (o site desenha uma caixa junto ao núcleo, por validar).
- Escada: sentido de subida e altura dos espelhos (0,18 m estimados).
- Entrada: sentido de abertura da porta, corrimão da rampa e função dos 4 armários do átrio.
- Instalações sanitárias: bases de duche não desenhadas (duche de pavimento contínuo?).
- Terreno: cota à volta do edifício (a base das empenas está a -0,75).
- Rede: malha real com o fornecedor (a quadrícula do desenho pode ser simbólica) e a faixa de rede abaixo do patamar exterior, não modelada.
- Vista explodida da landing (passo 1): validar a sequência de montagem com o engenheiro.
- Casa do inquilino: o alerta de humidade está no quarto junto à empena ("Quarto"); é um pressuposto.
- Custos por casa (T1, T2), por piso e por edifício: em estudo. A landing mostra "Em estudo" na secção de custos; quando houver valores, mostrar sem IVA com a nota "Acresce IVA à taxa em vigor."
- Confirmar com a E-REDES se aceita coeficientes de partilha dinâmicos a cada 15 minutos; caso contrário a sobra de uma fração é vendida em vez de passar às outras.
- Decidir o cenário da energia solar: A (solar gratuito para as frações, só o excedente para o fundo) ou B (tarifa solar a metade do preço da rede, a favor do fundo).
- Modelo de gestão do edifício por definir; a plataforma foi desenhada para servir qualquer um.
- Design system: fontes publicadas sem uso (Aileron 300 e archivo-wdth) e o raio de 2 px em `.dot`; retirar ou acertar precisa de decisão do cliente.
- Entidades da landing ("Parceiros."), decisões do cliente:
  (1) autorização de cada entidade (Poliune, Buildity, Universidade de Leiria e Oeste, Vigobloco e Câmara Municipal de Pombal) para o uso do seu logótipo: o cliente decidiu publicar a 15 de dezembro de 2026, juntou a Câmara a 16 de dezembro de 2026 e trata das autorizações. Se uma entidade recusar, o nome dela volta a texto (Aileron 600);
  (2) a Buildity está na secção a pedido expresso do cliente (6 de dezembro de 2026), que lhe deu o papel depois de avisado de que fica na mesma página que "Uma marca Poliune" e os contactos da Poliune; se mudar de ideias, retirar a entrada da Buildity e rever a grelha de "Parceiros." para três entradas (Poliune, a entrada conjunta da Universidade e da Vigobloco, e a Câmara);
  (3) o rodapé perde a assinatura "Casas que duram." e a ligação "Ver a plataforma", que o briefing de 3 de dezembro de 2026 fixava (`brief-v2.txt`, rodapé da v3 e da v4). Se o cliente as quiser de volta, repor as duas e cortar 6 palavras noutro sítio para ficar nas 300.

## Por fazer ou a confirmar

- A agenda de Pombal na plataforma é de exemplo: a Câmara publica a agenda em PDF mensal; importar exige tratamento ou dados estruturados da Câmara.
- Landing em ecrãs baixos: com o telemóvel deitado, no passo 2, o anel de relva fica assimétrico; os avisos "indicativo" com fundo tapam a base do edifício com o telemóvel deitado e a 1366 x 768 no passo 2; sem MSAA quando a página abre já deitada.
- Landing, passos 2 para 3: troca brusca do interior cortado para a laje fechada a meio da transição. Passos 1 para 2: confirmar se os postes aparecem por cima do corte a meio da transição.
- Casa do inquilino: a etiqueta "Quarto" fica por cima da cama em algumas vistas; cada troca entre "A minha casa" e "O edifício" cria um contexto WebGL novo.
- Etiquetas soltas e encaixe inverso lento (3,5 a 6,5 s) vistos só em SwiftShader: confirmar em aparelho real, com a fluidez de todas as transições e da rotação.
- Logótipos de "Parceiros.": pedir à Poliune e à Vigobloco o vetorial original para substituir os vetorizados. A Vigobloco só tem 305 x 65 px no site: a 1:1 o traço é limpo, mas o ® e "pré-fabricados" ficam com o detalhe dessa resolução.
- Partilha solar sem saltos ao escolher uma fração ou mudar a hora (15 de dezembro de 2026), a validar pelo cliente. A tabela curta das frações tem sempre 7 linhas: as 6 primeiras e, na 7.ª, a fração escolhida ou, sem escolha fora delas, a fração seguinte. Abaixo de 640 px a 7.ª linha tem sempre a altura de um cartão de 4 campos (145 px), mesmo numa fração vaga. No bloco «Mais», a nota da noite fica por baixo da lista da cascata; de dia o lugar fica vazio, com a mesma altura (uma linha; duas a 320 px). Cada valor da lista reserva a largura do mais largo ("100 %" e "0,0 kW"), para o nome ao lado partir sempre no mesmo sítio.
- Apresentação e documento de estratégia não nomeiam a Vigobloco (decisão do cliente a 3 de dezembro de 2026). Desde 6 de dezembro de 2026, o nome da empresa aparece só na secção das entidades da landing ("Parceiros."); nos textos do produto continua "pré-fabricado".
- Privacidade (6 de dezembro de 2026): a cláusula de dados, o anexo de informação, o prazo de acesso ao detalhe e o prazo de conservação têm de ser redigidos com o jurídico; os 30 dias da plataforma são valor de simulação. Na simulação, "pedido de manutenção" é uma ordem de trabalho em aberto dessa fração.
- Privacidade: no Home Assistant, a regra de o administrador só abrir o detalhe com alerta ou pedido é de procedimento (botão, motivo e registo); a separação entre inquilinos é técnica (MQTT com uma conta por fração). Confirmar no servidor real o utilizador interno do Mosquitto e o `context.user_id` no registo.
- Privacidade: a vista Partilha solar mostra o consumo de cada fração a cada 15 minutos, necessário para a repartição, e a nota da vista di-lo; confirmar com o jurídico se esse detalhe fica na finalidade ou se o administrador deve ver só totais diários.
- Privacidade, decisões do cliente: (1) se qualquer ordem de trabalho da fração abre o detalhe do interior (hoje sim, mesmo a da ligação do contador da 1.3) ou só as de humidade, ventilação, água e VMC; (2) a exceção dos textos e relatórios para o próprio inquilino (ver Proteção de dados); (3) "Cada consulta fica registada" vale para a plataforma, mas para as contas de administração do Home Assistant é garantia de procedimento e auditoria: dizê-lo no anexo do contrato ou escrever "Cada consulta pela plataforma fica registada"; (4) o motivo da consulta começa vazio e a proposta tirada do alerta ou do pedido só entra com "Usar a proposta"; em alternativa, marcar no registo que o motivo é a proposta automática.
- Privacidade, na simulação: "Registar saída" arquiva o registo de acessos do inquilino que sai (CSV das frações, coluna "Acessos arquivados de inquilinos anteriores") e "Registar entrada" ignora alertas e pedidos anteriores à entrada. No servidor real, o procedimento de saída e entrada está no guia de instalação, secção 7, ponto 6.
