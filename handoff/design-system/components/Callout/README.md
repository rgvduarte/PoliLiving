# Callout

Anotação sobre um desenho técnico: ponto marcado, linha de chamada fina e texto com leitura monoespaçada.

- Contentor `.plv-draw` com um `<svg>` que usa as classes `cut` (planos de betão), `ln` (traço principal), `dr` (traço secundário), `lead` (linha de chamada) e `s-orange`, `s-sky`, `s-ink` (sensores e pontos).
- Cada chamada é um `.plv-call` posicionado em absoluto: `.plv-call__l` (o quê), `.plv-call__v` (leitura ou quantidade), `.plv-call__t` opcional.
- O consumidor fornece o desenho simplificado do projeto e as posições. A linha de chamada termina junto ao texto, nunca o atravessa.
