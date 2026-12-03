# MetricRow

Linhas de barras horizontais para comparar valores com nome: produção, consumo, poupança, humidade.

- `.plv-rows` > `.plv-row` com `.plv-row__k` (nome), `.plv-row__bar > i` (largura em % via `style="width:…"`) e `.plv-row__v` (valor em `data`).
- Variantes de cor por significado: `plv-row--sun` (orange), `--save` (turquoise), `--water` (sky), `--ref` (concrete-600). Sem variante: ink.
- O consumidor calcula as percentagens em relação ao maior valor da lista. Ordenar do maior para o menor.
