# Pombal B: filme da montagem em fotorrealismo (pedido de 1 jan 2027)

Objetivo: o mesmo filme fotorreal da montagem que já está em Pombal A e na apresentação genérica, mas com a fachada do Pombal B: painéis de betão pré-fabricado cinzento de 20 cm, sem Baupanel nem reboco branco.

## O que vai no zip

- `referencia-fotorreal-pombal-a.mp4`: o filme fotorreal da montagem do Pombal A (11 s, 1920 x 1080, sem marca de água). É a referência de estilo, luz, câmara e ritmo. Na ferramenta, vai como vídeo de referência.
- `pombal-b-montagem-3d.mp4`: o filme 3D da montagem do Pombal B (7 s, sem marca de água). É a referência de geometria: os painéis, as aberturas, as guardas e a ordem da montagem.
- `fotogramas/pombal-b-montagem-01.jpg` a `-14.jpg`: dois fotogramas por segundo do filme 3D do B. Usar o 01 como primeira imagem (terreno com as fundações) e o 14 como última imagem (edifício acabado). Os do meio servem para conferir o resultado ou como imagens de referência extra, se a ferramenta aceitar mais do que duas.
- `grelha.png`: os 14 fotogramas numa só imagem, para ver de relance.

## Primeira tentativa (1 jan 2027, 720p, 10 s): o que saiu e o que falhou

Ficheiro: `pombal-b-montagem-tentativa-1-720p.mp4`. Saiu bem o processo: painéis cinzentos com as aberturas já cortadas, escoras diagonais, lajes a entrar, trabalhadores pequenos, luz e árvores reais, e o mesmo aproximar de câmara aos 3 s que a referência tem. Falhou o edifício acabado: janelas abertas diretamente no betão em vez de varandas corridas com parede branca recuada, guardas só até à cintura e sem prumos, sem guarda de cobertura, grua amarela em vez de branca, e aos 9 s aparece e desaparece um ecrã de ripas de madeira. O prompt v2 corrige isto: descreve o edifício acabado como o do fim do vídeo de referência e proíbe madeira e janelas abertas no betão.

## Prompt v2 (em inglês, é a língua em que estes modelos respondem melhor)

Photoreal construction time-lapse of a four-storey social housing building assembled from precast concrete panels, on a flat gravel lot in central Portugal, seen from an elevated camera across the road. Match the reference video exactly: same camera, same slow push-in, same framing, same lens, same light, same pace, same photographic look and colour. Same white mobile crane on a truck as in the reference video, not yellow.

The finished building must look exactly like the finished building at the end of the reference video and in the last image: two blind end walls of smooth light grey precast concrete panels with thin vertical joints; a street facade made of continuous open balconies running the full width of every floor; behind the balconies the walls are finished white, with tall dark window frames; the balcony guards are thin vertical natural aluminium bars, about chest height, with slender aluminium posts running from the ground to the roof; the same aluminium bar screen continues as the roof parapet. No punched windows in bare concrete on the street facade. No timber, no wooden slats, no screens, no brise-soleil, no extra floors.

Sequence, in this order: empty lot with the shallow foundations already cast, a flat slab with low grey strips; the white crane arrives and parks at the right; the crane lifts the full-height grey concrete panels of the stair and lift core, one at a time, fixed with steel props; the crane lifts the grey facade panels with the window openings already cut, one floor at a time, each panel held by diagonal steel props until the floor slab locks it; the precast floor slabs drop in between the panels; the last slab closes the roof; the props come down; the walls behind the balconies are finished white; the aluminium posts and the vertical bar guards are fitted floor by floor, last the roof parapet; the crane folds its boom and the building stands finished as described above. Nothing appears that is not in this list, and nothing that is built disappears.

Real materials and real light: warm afternoon sun from the front left, soft long shadows, clear blue sky with a few clouds, holm oaks and stone pines behind the lot, dry grass, a tarmac road with white markings in the foreground. Workers in hi-vis, small in frame, slow and steady movements. Photoreal, full frame camera, 35 mm lens, no text, no logo, no watermark, no cartoon look, not a 3D render.

## Notas de uso

- Duração: pedir 10 s a 1080p, 16:9. O filme do A tem 11 s; se a ferramenta só der 5 s, gerar duas metades (fundações até às paredes; lajes até ao fim) e juntar.
- Se a ferramenta aceitar primeira e última imagem, usar o fotograma 01 e o 14. Se aceitar só uma, usar o 14 (o edifício acabado é o que tem de sair certo).
- Se o edifício acabado voltar a sair com janelas abertas no betão, repetir com a frase "the street facade is open balconies with white walls behind and aluminium bar guards, never punched windows in concrete" no início do prompt.
- Se o grua ou as pessoas saírem dobradas, baixar o movimento: acrescentar "slow and steady, no fast motion".
- Depois de gerado, guardar o original em `trabalho/site/filme/` e instalar como `prazo.mp4` e passos do Pombal B com `tools/marca/agua-tudo.sh`, como se fez para o A.
