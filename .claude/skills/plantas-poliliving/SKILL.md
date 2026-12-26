---
name: plantas-poliliving
description: Desenhar plantas, mapas e esquemas de implantação com o traço do design system PoliLiving, minimalistas e legíveis na apresentação e nas folhas em PDF. Usar sempre que se gera uma imagem de planta, mapa ou diagrama para poli.living ou para a apresentação da obra.
---

# Plantas e mapas PoliLiving

Uma planta PoliLiving é uma folha quase branca onde só o que importa tem cor. O leitor percebe em dois segundos o que é nosso, o que é do sítio e o que falta decidir.

## Traço

Desenho de atelier, não mapa de GIS: nunca fotografia aérea por baixo do desenho, nunca manchas de cor a imitar relva, asfalto ou passeios.

- Papel branco `#ffffff`. O relevo entra só como curvas de nível de metro a metro, em fio `#e6e4df` de 0,8 px (numa folha de 1920 x 1080; o PNG final sai a 2880 x 1620 com `deviceScaleFactor` 1,5).
- Contexto em fio e cinzento: ruas só pelas bermas (`#b9b6b0`, 0,9 px, faixa de 5 m), casas vizinhas em cinzento claro `#e9e7e2` cheio e sem contorno, árvores em círculos de fio `#d3cfc7`, caminhos, passeios e lugares de estacionamento só em contorno. Zona verde tramada a 45° em `#c9d5bd`, com berma `#b9c8ab`.
- O que é nosso tem a cor da marca: o limite do terreno a laranja `#cd500e` em tracejado simples (`10 5`, 1,6 px) e as setas das entradas. Os blocos a preto cheio `#141414`, com os nomes a branco por dentro. Em destaque secundário (os lugares), laranja esbatido `#f6dccd` com contorno laranja de 0,8 px.
- Tinta `#141414` para cotas e chamadas, a 0,8 e 0,9 px, com tiques oblíquos nas cotas. Nunca traço-ponto, contornos duplos, sombras, gradientes, cantos redondos ou halos.

## Texto

- Aileron: nome a 600 (20 a 22 px), valor a 400 (18 a 19 px), em tinta. Contexto (nomes de rua, zona verde, linhas elétricas, escala) em maiúsculas pequenas e espaçadas: 13 px, espaçamento de 0,16 em, cinzento `#8a8780`. Sem halo nem fundo atrás do texto: o papel branco chega.
- Cada etiqueta diz uma coisa: nome em cima, valor em baixo, alinhados à esquerda. Chamada em fio fino que acaba num ponto de 2,6 px.
- No máximo oito etiquetas por planta. O resto fica no texto do capítulo ou nas pílulas.
- Nomes de rua ao longo da rua, em cinzento. Norte e escala pequenos, num canto livre, nunca encostados a uma etiqueta.

## Composição

- Na página, ao lado do texto, só se vê a faixa central da imagem (cerca de 60% da largura). Tudo o que importa fica entre 20% e 80% da largura; o gerador da página recebe a zona em `ZONA` em `tools/obra/gerar-pagina.js`.
- Três planos para um terreno: o sítio (envolvente, 300 a 400 m), a implantação (blocos, entrada, zona verde, cotas, linhas elétricas) e o estacionamento (lugares em destaque, totais). Cada um responde a uma pergunta; não repetir etiquetas de um para o outro.
- O que não está confirmado diz-se no texto do capítulo ("Estudo preliminar. A confirmar: ..."), não no desenho.

## Como gerar e verificar

1. Geometria em metros num `cena.json` (terreno, blocos, ruas, casas, árvores, lugares, grelha do relevo). Referência: `tools/obra/terreno-2/plantas.py` e `planta.sh`, que renderizam com Playwright e as fontes de `docs/fonts`. Curvas de nível por `cv2.findContours` sobre a grelha reamostrada a 1 m; bermas por `shapely` (`buffer` das linhas das ruas e união dos polígonos).
2. PNG 2880 x 1620 para WebP de qualidade 84, nas duas larguras (1920 e 2880, com sufixo `-g`), em `docs/obra-pombal-7f3k/media/`.
3. Registar a origem com `tools/obra/registar-media.py` para o gerador aceitar a imagem como definitiva.
4. Ver a planta no lugar: `tools/obra/testes/cortes.js` a 1920x1080, 1180x820, 390x664 e 820x1180, e uma captura de cada capítulo. Nenhuma etiqueta cortada, nenhum texto sobre outro.
