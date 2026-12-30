PoliLiving é a linha de habitação da Poliune: edifícios de arrendamento construídos com sistemas pré-fabricados, que medem o seu próprio estado. Este sistema serve a apresentação do projeto, os documentos de conceito para Município, banco e equipa interna, e o ecrã de entrada dos edifícios.

É um ramo do sistema Poliune, não uma marca nova. Mantém a Aileron, o laranja como sinal, os ângulos retos e as réguas em vez de caixas. Muda o tom: menos catálogo de construtora, mais caderno de arquitetura.

## A ideia: a folha de desenho

Cada página e cada diapositivo comporta-se como uma folha de um projeto de execução. Tem um cartucho à direita com o projeto, a folha, a data e a versão. A imagem principal é desenho técnico em traço fino: plantas, cortes, alçados, pormenores de juntas. Os números aparecem como cotas e leituras, em letra monoespaçada.

Isto não é decoração. O produto PoliLiving é um edifício que se mede, e a linguagem visual é a do desenho que o descreve.

## Nome e assinatura

- Escrever sempre `PoliLiving`, numa palavra, P e L maiúsculos.
- Assinatura: "Acessível. Inteligente. Para durar." Aprovada pelo cliente a 18 dez 2026 (substitui "Casas que duram."). Usar só na capa, nunca repetida em cada folha.
- Endosso: "Uma marca Poliune" com o logótipo `assets/Logos/poliune-solid-works.png` pequeno no cartucho ou na contracapa. Nunca no topo da capa.

## Voz e conteúdo

- Português europeu. Frases curtas e afirmativas. Títulos são afirmações completas com ponto final ("A cobertura avisa antes de infiltrar.").
- Falar do edifício e de quem lá vive, não da tecnologia. "O sensor da casa de banho" e não "o dispositivo IoT".
- Números com fonte ou com a palavra "cerca de". Nunca números inventados para impressionar.
- Sem superlativos, sem pontos de exclamação, sem travessões nem duplo hífen: usar vírgula, dois pontos ou parênteses.
- Valores sempre sem IVA, com a nota "acresce IVA à taxa em vigor" em `caption`.
- Formato português: 1.509,86 m², 42,6 kWp, 4 941 734 €.
- Não usar a palavra "smart". Não usar "IA" como título; a IA aparece onde faz trabalho concreto.
- Buildity aparece só na secção das entidades ("Parceiros." na landing), como entidade independente e com o seu papel: inteligência artificial e monitorização. Nunca com palavras de grupo, de marca ou de relação com a Poliune (decisão do cliente a 6 de dezembro de 2026).
- Entidades em "Parceiros.": Poliune, EcoThings (decisão do cliente a 18 de dezembro de 2026: papel "Arquitetura", cartão próprio a seguir à Poliune, logótipo enviado pelo cliente), Buildity, Universidade de Leiria e Oeste (antigo Instituto Politécnico de Leiria, extinto pelo Decreto-Lei n.º 135/2026), Vigobloco, Baupanel (decisão do cliente a 17 de dezembro de 2026: logótipo da Baupanel Portugal, de baupanel.pt, no cartão "Desenvolvimento da estrutura pré-fabricada", a seguir à Universidade e à Vigobloco). A Câmara Municipal de Pombal só aparece na apresentação da obra (pedido do cliente a 26 de dezembro de 2026). Cada uma aparece pelo seu logótipo, numa só cor, a do texto (`ink`), sem gradientes, sombras nem filtros, e com o nome em texto para leitores de ecrã (decisão do cliente a 15 de dezembro de 2026; o cliente trata da autorização de cada entidade e, se uma recusar, o nome dela volta a texto). Os SVG estão em `assets/Parceiros/` e, iguais, inline em `docs/index.html`: mudam juntos. Tamanhos por equilíbrio ótico, não pela mesma altura. Não redesenhar as marcas nem lhes dar outra cor. Cada logótipo é uma ligação, na mesma janela, para o site oficial da entidade (pedido do cliente a 17 de dezembro de 2026): poliune.pt, buildity.pt, www.ulo.pt, www.vigobloco.pt e baupanel.pt, com o nome da entidade em `.sr` dentro da ligação. A EcoThings não tem site e é o único logótipo sem ligação (pedido do cliente a 18 de dezembro de 2026): mesma caixa e mesmo alinhamento, sem realce, foco nem alvo de toque, com o nome em `.sr` no `dt`. Sem sublinhado nem outra cor; ao passar o rato, `muted`; com o teclado, o anel `orange-text` do site; alvo de toque com pelo menos 44 px de altura, sem mudar o tamanho nem o lugar do logótipo.

## Cor

- Fundo `surface` branco puro. Texto corrido em `steel`, títulos e números em `ink`.
- `concrete-100` para bandas, cartucho e cabeçalhos de tabela. `concrete-300` para planos de betão nos desenhos e blocos da capa.
- `orange` é o sinal: uma marca por folha. O bloco do logótipo, o valor de referência, o ponto anotado no desenho, a série "produção solar". Texto laranja pequeno em `orange-text`.
- Cores de dados, cada uma com um só significado:
  - `orange`: sol e produção fotovoltaica.
  - `turquoise`: energia poupada, CO2 evitado, estado normal.
  - `sky`: água, humidade, AQS.
  - `danger`: alerta, sempre com a palavra escrita.
  - `concrete-600`: comparação e média.
- Tema `Papel` para documentos e impressão. Tema `Ecrã` para a TV da entrada e projeção em sala escura. O ecrã de entrada usa sempre `Ecrã`.

## Tipografia

- Aileron em toda a parte, nos pesos 300, 400, 600 e 700. Nas folhas e nos documentos de conceito os títulos grandes (`display`, `title`, `figure`) vão em peso 300: é o que distingue a PoliLiving da Poliune, que usa 700. No site poli.living e nas apresentações em ecrã os títulos vão em 600 e o texto em 400; o 700 fica para o "Poli" do logótipo e para `h2` e `label`.
- IBM Plex Mono (`mono`) só para dados: `data` em leituras e quantidades, `ref` no cartucho, cotas e números de folha. Nunca em títulos nem em etiquetas por cima de títulos.
- Etiquetas em minúsculas de frase. Não usar maiúsculas espaçadas nem eyebrows.
- Escala do diapositivo 1920 x 1080: `display` 120, `title` 64, `figure` 112, `h2` 32, `lead` 26, `body` 20, `label` 15, `caption` 13. Em A4: `body-doc` 10pt.

## Desenho técnico

- Traço principal em `ink` a 1,5px; traço secundário em `draft` a `hairline-draft`. Planos cortados em `concrete-300`.
- Os desenhos são os do projeto, simplificados: retirar cotas e texto da folha original, manter a geometria.
- Anotações com o componente `Callout`: um bloco `marker` laranja no ponto, linha de chamada fina, texto `label` e leitura em `data`.
- Sensores representados como quadrados de 10px com `radius-sm`, na cor do que medem (`sky` humidade, `orange` energia, `ink` estrutura).
- Nada de ícones, ilustrações stock, fotografias de pessoas felizes ou renders genéricos. Fotografia só de obra real, luz natural.

## Layout

- Diapositivo 1920 x 1080 com margem `space-24` e coluna de cartucho de 336px à direita (`Sheet`).
- Grelha de 12 colunas na área de conteúdo, calha `space-16`. Títulos ocupam no máximo 8 colunas.
- Uma ideia por folha. O desenho ou o gráfico ocupa pelo menos metade da área de conteúdo.
- Números-chave com `Figure`: número em `figure`, unidade em `data` ao lado, legenda em `label` por baixo.
- Tabelas com `DataTable`: sem fundo nas linhas, réguas `line`, valores à direita, total em bold com `line-strong`.
- Sem sombras, sem cantos arredondados, sem gradientes, sem cartões com borda colorida.

## Logótipo

A marca PoliLiving foi escolhida pelo cliente a 30 de dezembro de 2026: um quadrado cheio em `orange` e, deslocado para cima e para a direita, um quadrado em contorno na cor do texto. O cheio é o edifício, sólido e pré-fabricado; o contorno é a leitura que a plataforma faz dele, transparente. Numa caixa de 100, o cheio ocupa (0, 22) com lado 78 e o contorno (22, 0) com lado 78 e traço 8.

- O logótipo é a marca seguida da palavra `PoliLiving`, junta, "Poli" em Aileron 700 e "Living" em Aileron 400, a mesma altura das maiúsculas. Ficheiros em `assets/Logos/poliliving/` (`logotipo-cor.svg` para fundos claros, `logotipo-cor-escuro.svg` para fundos escuros, `logotipo-preto.svg` e `logotipo-branco.svg` para impressão numa só cor) e o componente `Wordmark`.
- A marca sozinha (`marca-cor.svg`) serve de favicon, ícone de aplicação e selo em espaços pequenos. O laranja está sempre presente: as versões a preto e a branco são só para impressão numa cor.
- Nunca o quadrado laranja sozinho (a assinatura antiga), nunca "Poli Living" separado, nunca rodar, inclinar, dar sombra ou gradiente, nunca outra cor além de `orange` com `ink` ou `surface`.
- Espaço livre à volta: metade do lado da marca. Tamanho mínimo: marca 14 px ou 4 mm; logótipo 90 px ou 24 mm.
- Nas páginas a marca entra pelo CSS, como fundo do `::before` do elemento `.marca` (ver `tools/marca/aplica-marca.py` no repositório); o HTML continua a ser `<b>Poli</b><span>Living</span>`.
- Marca de água: todas as imagens e vídeos publicados (site, apresentações, PDF) levam o logótipo completo no canto inferior direito, a 62 % de opacidade, com 2 % do lado menor de altura e 2,5 % de margem; laranja e branco sobre fundos escuros, laranja e tinta sobre fundos claros. Aplica-se na exportação (`tools/marca/marca-agua.py`); os ficheiros mestres ficam sem marca.
- Endosso "Uma marca Poliune" sempre separado do logótipo PoliLiving, no cartucho ou na contracapa.

## Marca de água e proteção do material

- Renders, plantas, filmes e folhas saem sempre com o logótipo em marca de água (regra acima). Sem marca só os ficheiros mestres, que não se publicam.
- PDF com secções inteiras por página, sem cortar tabelas; valores sem IVA com a nota em `caption`.
- Nenhuma ferramenta, assistente ou repositório nomeado nas peças publicadas. Créditos permitidos: "Dados meteorológicos: Open-Meteo" e a secção "Parceiros.".

## Formatos

- Apresentação: 16:9, tema `Papel`, exportada para PDF. Em ecrã, as apresentações da obra e o site poli.living são páginas inteiras por passo, com o filme do capítulo antes da imagem fixa, setas no ecrã e navegação por teclado.
- Documento de conceito: A4 paisagem com a mesma folha e cartucho.
- Ecrã de entrada: 16:9 vertical ou horizontal, tema `Ecrã`, só `figure`, `data` e um desenho do edifício.
