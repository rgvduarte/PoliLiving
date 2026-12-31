# Guião: filme da montagem da Obra Pombal B (paredes de fachada em betão pré-fabricado)

Data: 31 dez 2026. Para gerar no Higgsfield (Seedance 2.6) com as gerações grátis. Faz par com `../montagem/GUIAO.md`
(variante A, Baupanel): a câmara, a sequência e as imagens finais são as mesmas; só muda o que a grua põe na fachada.

## 1. O que muda do A para o B

Na variante A a fachada é Baupanel: painéis leves postos ao alto a partir da varanda, depois betão projetado e tinta branca.
Na variante B a fachada é um painel de betão pré-fabricado de 20 cm, como as empenas: vem de fábrica com os vãos já abertos,
a grua pousa-o e ele sobe com as lajes. Isola por dentro, com lã mineral e placa de gesso. O resultado final é igual ao A: as
paredes pintadas de branco, caixilhos de alumínio, postes e rede. Por isso a imagem final do filme é a mesma fotografia
(`fabrica-foto-fim.png`, na pasta `../montagem/`).

## 2. Ficheiros nesta pasta

| Ficheiro | Para quê |
|---|---|
| `fabrica-b-3d-referencia.mp4` | Filme 3D do B (10 s, 1920 x 1080, 24 im/s): terreno, núcleo, paredes, lajes, fachada em betão e varandas. Entra no Seedance como vídeo de referência. |
| `fabrica-b-3d-referencia-1.mp4`, `-2.mp4` | O mesmo filme cortado aos 4,9 s, para a opção das duas metades. |
| `fabrica-b-3d-inicio.png` | Fotograma 0: terreno vazio com a marcação das fundações (igual ao A). |
| `fabrica-b-3d-meio.png` | Fotograma aos 4,9 s: paredes laterais e central de pé com escoras, lajes a entrar. |
| `fabrica-b-3d-fim.png` | Último fotograma do 3D: edifício completo, grua ao lado. |

Da pasta `../montagem/` usam-se ainda `fabrica-foto-fim.png` (imagem final, já aprovada) e `cobertura-foto-referencia.png`
(referência de texturas). O fotograma inicial fotográfico A1 do guião A serve tal e qual para o B: o terreno vazio é o mesmo.

## 3. Passo A: fotogramas chave em fotografia (chat do Claude, ilimitado)

Só falta o fotograma intermédio; o inicial (A1 do guião A) e o final (`fabrica-foto-fim.png`) já existem.

### A2-B. Fotograma intermédio (paredes de betão de pé, lajes a entrar)

Referências, por esta ordem: `fabrica-b-3d-meio.png`, `fabrica-foto-fim.png`, `cobertura-foto-referencia.png`.

```
Turn the first image, a 3D render, into a photograph taken from exactly the same camera position and framing. Keep every element in place and at the same size: the grey precast concrete wall panels standing four storeys high with their steel push-pull props, the hollow-core slabs already placed on the lower floors, the yellow telescopic mobile crane on the right with a slab hanging from its hook, the flatbed truck, the gravel plot, the road in the foreground, the olive trees and the dry hills. Use the textures of the second and third photos: precast concrete with pores, formwork marks and slight staining, compacted gravel and dry earth, galvanised steel props, real olive trees, a sky with light clouds. Daylight, soft shadows, 35 mm full frame camera, no people, no text, no logo.
```

### Verificação

Comparar com `fabrica-b-3d-meio.png`: estrada, árvores, colinas, grua e paredes no mesmo sítio. Se um elemento saltou,
repetir (é ilimitado). Enviar para esta sessão: faço a medição das arestas em comum (meta: 40 % ou mais).

## 4. Passo B: testes a 480p (Kling 4.5 Preview, grátis)

Mesmo prompt do passo C, imagem inicial A1 e final `fabrica-foto-fim.png`. Servem só para ver se o modelo entende que os
painéis de fachada já vêm com os vãos abertos e são pousados inteiros. Se os painéis se deformarem ou aparecer betão
projetado, reforçar no prompt "solid precast panels with the window openings already cast".

## 5. Passo C: filme em 1080p (Seedance 2.6)

Parâmetros: 16:9, 1080p, sem áudio. Vídeo de referência `fabrica-b-3d-referencia.mp4`.

### C1-B. Filme inteiro, 10 s (primeira tentativa)

Imagem inicial A1, imagem final `fabrica-foto-fim.png`.

```
Photoreal construction timelapse from a fixed tripod camera, same framing as the start and end images. Follow the reference video exactly for timing, camera and geometry. A telescopic mobile crane lifts grey precast concrete wall panels from a flatbed truck and stands them on the chalk outline: first the two blind side walls and the central wall, held by steel push-pull props, then the hollow-core slabs floor by floor, then the facade panels, which are solid precast concrete panels of the same grey with the window openings already cast, lowered into place as whole pieces. The facade is then painted white, the aluminium window frames go in, and the aluminium posts and vertical-bar balcony railings complete the four-storey building. Real materials: concrete with pores and formwork marks, galvanised steel, dry grass, gravel, olive trees, light clouds. Daylight, soft shadows. Smooth, continuous motion, no morphing, no flicker, no camera movement, no people, no added vehicles, no sprayed concrete, no text, no logo. End exactly on the end image.
```

### C2-B. Se a geometria fugir: duas metades de 5 s

Metade 1: imagem inicial A1, imagem final A2-B, vídeo de referência `fabrica-b-3d-referencia-1.mp4`.

```
Photoreal construction timelapse from a fixed tripod camera, same framing as the start and end images. Follow the reference video for timing and geometry. A telescopic mobile crane lifts grey precast concrete wall panels from a flatbed truck and stands them on the chalk outline, held by steel push-pull props: the two blind side walls and the central wall, four storeys high, then the first hollow-core slabs. Real materials: concrete with pores and formwork marks, galvanised steel, gravel, olive trees, light clouds. Daylight, soft shadows. Smooth, continuous motion, no morphing, no flicker, no camera movement, no people, no text, no logo. End exactly on the end image.
```

Metade 2: imagem inicial A2-B, imagem final `fabrica-foto-fim.png`, vídeo de referência `fabrica-b-3d-referencia-2.mp4`.

```
Photoreal construction timelapse from a fixed tripod camera, same framing as the start and end images. Follow the reference video for timing and geometry. The crane places the remaining hollow-core slabs floor by floor, then lowers solid grey precast concrete facade panels, with the window openings already cast, into place as whole pieces. The props come out, the facade is painted white, the aluminium window frames go in, and the aluminium posts and vertical-bar balcony railings complete the four-storey building. Real materials: concrete with pores and formwork marks, galvanised steel, gravel, olive trees, light clouds. Daylight, soft shadows. Smooth, continuous motion, no morphing, no flicker, no camera movement, no people, no sprayed concrete, no text, no logo. End exactly on the end image.
```

As duas metades juntam-se nesta sessão (corte no fotograma A2-B, que é comum às duas).

## 6. Onde entra o resultado

Em `docs/obra-pombal-b-7f3k/ficheiros/media/` não há um capítulo único de montagem: a obra está repartida por `nucleo`,
`paredes`, `lajes` e `fachada`. O filme fotográfico de 10 s serve para o passo "Feito em fábrica." de uma versão B do site
público, ou para substituir o conjunto desses capítulos na apresentação B por um só, se o cliente quiser. Decide-se quando
o filme existir.
