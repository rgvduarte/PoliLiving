# Logótipo PoliLiving

Escolha do cliente de 30 dez 2026 (marca "W1" da terceira ronda). Gerado por `tools/marca/gera-marca.py`; não editar os SVG à mão.

## A marca

Um quadrado cheio laranja e, deslocado para cima e para a direita, um quadrado em contorno. O bloco é o edifício, sólido e pré-fabricado. O contorno é a leitura que a plataforma faz dele: transparente, sobre o mesmo desenho. O laranja (`#cd500e`) é sempre o cheio.

Caixa 100 x 100: cheio em (0, 22) com lado 78; contorno em (22, 0) com lado 78 e traço 8.

## Ficheiros

- `marca-*.svg`: só o símbolo. `cor` (laranja e tinta `#141414`, para fundo claro), `cor-escuro` (laranja e branco, para fundo escuro), `preto`, `branco`.
- `logotipo-*.svg`: símbolo e wordmark "PoliLiving" (Aileron 700 para "Poli", Aileron 400 para "Living", sem espaço entre as duas, espaçamento -0,01 em), com o texto em contornos. Mesmas quatro variantes. O símbolo tem a altura da caixa das maiúsculas e fica a 0,4 em do texto.
- PNG: `marca-*-1024.png`, `logotipo-*-2400.png` (fundo transparente), `favicon-16/32/48.png`, `favicon.ico`, `favicon.svg`, `icone-app-180/512/1024.png` (fundo tinta, para iOS, Android e PWA).

## Regras

- Zona de proteção: metade do lado do símbolo em toda a volta. Tamanho mínimo: símbolo 14 px ou 4 mm; logótipo 90 px ou 24 mm de largura.
- Sobre fotografia ou render: `logotipo-branco` ou `logotipo-cor-escuro`. Sobre laranja: `marca-branco` ou `logotipo-branco`.
- Marca d'água (decisão do cliente de 30 dez 2026, também no site): `logotipo-branco` a 62 % de opacidade, canto inferior direito, altura 1,6 % da altura da imagem (22 px num fotograma 1080p), margem igual à da grelha da página. Aplica-se na exportação; os ficheiros mestre ficam sem marca.
- Não rodar, não inclinar, não acrescentar sombra, degradê nem contorno extra. Não mudar a proporção entre as duas peças. Não escrever "Poli Living" nem "Poliliving".
- Endosso "Uma marca Poliune" continua em texto ou com o logótipo Poliune pequeno, no cartucho ou na contracapa, nunca ao lado deste.
