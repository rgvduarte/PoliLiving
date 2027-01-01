# Pombal B: filme da montagem no Grok Imagine, troço a troço

O Grok faz vídeo a partir de uma imagem e de um prompt curto. Não lê vídeos de referência nem aceita imagem final. Por isso o filme faz-se em cinco troços de 6 segundos, cada um a partir de uma fotografia já realista, e junta-se depois.

Regra de ouro: a imagem de partida manda no aspeto. Todas as imagens desta pasta já são fotorrealistas (vêm do filme do Pombal A e da primeira tentativa do B), por isso o Grok não tem de inventar materiais, só o movimento.

## Como fazer cada troço

1. Abrir o Grok Imagine, modo vídeo.
2. Carregar a imagem do troço (pasta `imagens/`).
3. Colar o prompt do troço, sem mais nada.
4. Duração 6 segundos, formato 16:9, sem som.
5. Gerar duas variantes. Descarregar as duas e dar-lhes o nome indicado (`seg1-a.mp4`, `seg1-b.mp4`, e assim por diante).
6. Enviar os ficheiros aqui no chat. Eu escolho a melhor variante de cada troço, junto, acerto a cor e o grão para ficar igual ao do A, corto para cerca de 12 segundos e instalo no Pombal B.

Se a câmara mexer, ou aparecerem pessoas grandes, ou o edifício mudar de forma, repetir o troço com esta linha à frente do prompt:

```
Static locked-off camera, no zoom, no pan. People tiny in the distance. The building keeps exactly the shape and materials of the image.
```

## Troço 1: terreno e chegada da grua

Imagem: `imagens/01-terreno-fundacoes.jpg`. Ficheiros: `seg1-a.mp4`, `seg1-b.mp4`.

```
Photoreal construction footage, static camera, warm afternoon light, central Portugal. A white mobile crane on a truck drives in from the right and parks beside the empty concrete foundation slab. Two workers in hi-vis walk across the slab. Slow and steady, nothing else changes, no text.
```

## Troço 2: núcleo de betão

Imagem: `imagens/02-nucleo.jpg`. Ficheiros: `seg2-a.mp4`, `seg2-b.mp4`.

```
Photoreal construction footage, static camera, warm afternoon light. The white crane lifts another tall grey precast concrete wall panel and lowers it slowly next to the standing panels of the stair core; workers guide it and fix it with diagonal steel props. Slow and steady, no camera movement, no text.
```

## Troço 3: painéis de fachada com aberturas

Imagem: `imagens/03-paineis-fachada.jpg`. Ficheiros: `seg3-a.mp4`, `seg3-b.mp4`.

```
Photoreal construction footage, static camera, warm afternoon light. The white crane lifts grey precast concrete facade panels with the window openings already cut and sets them on the next floor of the building; workers fix each panel with diagonal steel props, and a precast floor slab is lowered in between. Slow and steady, no camera movement, no text.
```

## Troço 4: lajes, cobertura e escoras a descer

Imagem: `imagens/04-lajes-cobertura.jpg`. Ficheiros: `seg4-a.mp4`, `seg4-b.mp4`.

```
Photoreal construction footage, static camera, warm afternoon light. The white crane lowers the last precast roof slab onto the grey concrete building; workers then unhook and take down the diagonal steel props one by one. The building keeps its exact shape. Slow and steady, no camera movement, no text.
```

## Troço 5: acabamento, guardas e grua a recolher

Imagem: `imagens/05-acabamento.jpg`. Ficheiros: `seg5-a.mp4`, `seg5-b.mp4`.

```
Photoreal construction footage, static camera, warm afternoon light. Workers fit slender natural aluminium posts and thin vertical aluminium bar guards on the open balconies of the white building, floor by floor, then the same bar screen along the roof edge; the white crane folds its boom. The building keeps its exact shape, no timber, no camera movement, no text.
```

## Para conferir

`imagens/referencia-edificio-acabado.jpg` é o edifício acabado como tem de ficar no fim do troço 5: paredes brancas recuadas atrás das varandas, empenas em betão cinzento, guardas e platibanda em barras verticais de alumínio.

## Notas

- As imagens 3 e 4 vêm da primeira tentativa (720p), ampliadas para 1080p. O Grok refaz os pixéis, por isso não faz mal.
- A câmara das imagens 3 e 4 está um pouco mais perto do que a das outras. Na junção eu suavizo com um fundido curto, como o filme do A faz aos 3 segundos.
- Se o Grok só der 5 segundos ou 10, tanto faz: eu corto.
