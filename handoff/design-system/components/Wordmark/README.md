# Wordmark

Logótipo PoliLiving (marca escolhida pelo cliente a 30 de dezembro de 2026): quadrado cheio em `orange` com o quadrado em contorno em `ink`, seguido de "Poli" em Aileron 700 e "Living" em Aileron 400, juntos.

- Markup: `<span class="plv-mark"><b>Poli</b><span>Living</span></span>`. A marca entra pelo CSS (`::before`), por isso o HTML é só texto. Variante `plv-mark--sm` para o cartucho e rodapés; `plv-mark--inv` sobre `surface-inverse` e sobre fotografia escura (texto branco, marca laranja e branca).
- O consumidor fornece só o contentor; o tamanho base é 28px, ajustável com `font-size`. A marca mede 0,66 em e o espaço até ao texto 0,4 em.
- Não recolorir o texto, não separar "Poli" de "Living", não usar só o quadrado laranja, não usar como título. Em espaços pequenos (favicon, ícone, selo) usar a marca sozinha, de `assets/Logos/poliliving/`.
