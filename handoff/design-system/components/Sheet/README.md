# Sheet

A folha: diapositivo 1920 x 1080 (ou A4 paisagem) com área de conteúdo e cartucho à direita, como uma folha de projeto de execução.

- Estrutura: `.plv-sheet` > `.plv-sheet__body` (conteúdo) + `.plv-cart` (cartucho).
- O consumidor fornece o título (`.plv-sheet__title`, afirmação com ponto final), o lead opcional, o conteúdo e os campos do cartucho: Projeto, Local, Folha (número grande em `.plv-cart__sheet`), Data e Versão em `ref`.
- O endosso Poliune (`.plv-cart__by`) vai no fundo do cartucho, logótipo a 22px de altura.
- Uma ideia por folha. Não pôr texto no cartucho além dos campos.
