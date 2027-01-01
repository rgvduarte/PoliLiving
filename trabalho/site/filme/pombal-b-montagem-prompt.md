# Pombal B: filme da montagem em fotorrealismo (pedido de 1 jan 2027)

Objetivo: o mesmo filme fotorreal da montagem que já está em Pombal A e na apresentação genérica, mas com a fachada do Pombal B: painéis de betão pré-fabricado cinzento de 20 cm, sem Baupanel nem reboco branco.

## O que vai no zip

- `referencia-fotorreal-pombal-a.mp4`: o filme fotorreal da montagem do Pombal A (11 s, 1920 x 1080, sem marca de água). É a referência de estilo, luz, câmara e ritmo. Na ferramenta, vai como vídeo de referência.
- `pombal-b-montagem-3d.mp4`: o filme 3D da montagem do Pombal B (7 s, sem marca de água). É a referência de geometria: os painéis, as aberturas, as guardas e a ordem da montagem.
- `fotogramas/pombal-b-montagem-01.jpg` a `-14.jpg`: dois fotogramas por segundo do filme 3D do B. Usar o 01 como primeira imagem (terreno com as fundações) e o 14 como última imagem (edifício acabado). Os do meio servem para conferir o resultado ou como imagens de referência extra, se a ferramenta aceitar mais do que duas.
- `grelha.png`: os 14 fotogramas numa só imagem, para ver de relance.

## Prompt (em inglês, é a língua em que estes modelos respondem melhor)

Photoreal construction time-lapse of a four-storey social housing building being assembled from precast concrete panels, on a flat gravel lot in central Portugal, seen from a fixed elevated camera across the street. Match the reference video exactly: same camera position, same framing, same lens, same light, same pace, same photographic look, same grain and same colour. The only change is the building: every outer wall is a smooth light grey precast concrete panel, 20 cm thick, with thin real joints between panels, and there are no white rendered walls anywhere.

Sequence, in this order: empty lot with the shallow foundations already cast, a flat concrete slab with a grid of low grey strips; a white mobile crane on a truck arrives and parks at the right; the crane lifts the full-height grey concrete panels of the stair and lift core, one at a time, and workers fix them with steel props; the crane lifts the grey facade panels with the window openings already cut, one floor at a time, each panel held by diagonal steel props until the floor slab locks it; the precast floor slabs drop in between the panels; the last slab closes the roof; the balcony railings, thin vertical natural aluminium bars, are fitted last; the crane folds its boom and the building stands finished, grey concrete panels with clean joints, dark window frames, natural aluminium railings, no white walls.

Real materials and real light: warm afternoon sun from the front left, soft long shadows, clear blue sky with a few clouds, holm oaks and stone pines behind the lot, dry grass, a tarmac road with white markings in the foreground. Workers in hi-vis, small in frame. The camera never moves. Photoreal, full frame camera, 35 mm lens, no text, no logo, no watermark, no cartoon look, not a 3D render.

## Notas de uso

- Duração: pedir 10 s a 1080p, 16:9. O filme do A tem 11 s; se a ferramenta só der 5 s, gerar duas metades (fundações até às paredes; lajes até ao fim) e juntar.
- Se a ferramenta aceitar primeira e última imagem, usar o fotograma 01 e o 14. Se aceitar só uma, usar o 14 (o edifício acabado é o que tem de sair certo).
- Se a fachada sair branca ou com reboco, repetir com a frase "no white walls, all walls are grey precast concrete panels" no início do prompt.
- Se o grua ou as pessoas saírem dobradas, baixar o movimento: acrescentar "slow and steady, no fast motion".
- Depois de gerado, guardar o original em `trabalho/site/filme/` e instalar como `prazo.mp4` e passos do Pombal B com `tools/marca/agua-tudo.sh`, como se fez para o A.
