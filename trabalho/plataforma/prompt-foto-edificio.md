# Edifício da plataforma: do traçado 3D à fotografia

Método do guia da Omnya Lab (dez 2026): o 3D decide o que está onde; um modelo de imagem (Seedream 5.5 no Higgsfield, 2,5 créditos por foto em 4K) dá os materiais e a luz. A primeira foto fixa o aspeto; as seguintes levam-na anexada.

Imagens de partida: `tools/obra/plataforma/edificio/hero2.py` traça `frente.png` e `tras.png` a 2400 x 1350 (câmara a 6 graus, 55 mm, azimute 158 e -22), com a envolvente: rua, relva, árvores, serra com mata, céu de tarde.

Atenção na plataforma: as marcas e o realce das frações seguem a geometria do 3D. A foto tem de manter cada aresta, vão e varanda no mesmo sítio, senão as marcas saem do lugar.

## Prompt 1 (frente; depois anexar o resultado à de trás)

Image 1 is a 3D render of a real four-storey social housing building in central Portugal, seen from the street. Turn it into a real photograph taken from exactly the same spot, with the same lens and the same framing. Every building edge, window, balcony, railing bar, rooftop solar panel, kerb, road marking, tree trunk and the horizon stay exactly where they are, same size, same count. Do not add, move or remove anything.

Real materials: smooth light grey precast concrete panels with thin real vertical joints, white rendered walls set back behind the balconies, vertical natural aluminium bars on the railings, clear glass with faint soft reflections of the sky, matt dark blue photovoltaic panels on the flat roof. Grey asphalt road with worn white dashes, light concrete pavement, slightly dry Mediterranean lawn with uneven patches.

The trees of image 1 only mark position and height: photograph real ones. Real holm oaks and stone pines with rough textured trunks and irregular crowns, some leaves dry, soft hills behind covered with pine and eucalyptus woodland under light haze.

Light: warm late afternoon, sun from the front left, bright and airy, whites stay clean, soft long shadows. Shot on a full frame camera, 50 mm lens, f/8. No people, no cars, no text, no logo, not a render, no CGI look.

## Prompt 2 (trás)

Igual ao prompt 1, anexando a foto da frente como image 2: "Same building, same materials, same light and same time of day as image 2. Image 1 is the view from the back garden side."

## Depois de ter as fotos

1. Guardar como `docs/media/edificio-frente.webp` e `docs/media/edificio-tras.webp`, no mesmo tamanho do traçado (2400 x 1350), sem recortar.
2. Conferir, por cima do traçado, que as arestas do edifício não andaram mais de uns 10 px. Se andaram, repetir a foto com o prompt mais curto e a mesma semente.
3. As projeções em `docs/plataforma.html` (bloco HERO) ficam as do traçado: não é preciso mexer.

## Feito a 30 dez 2026

Corrido pelo conector Higgsfield (Seedream 5.5, 4K, 2,5 créditos por imagem, 5 no total). A mistura a 50 % entre foto e traçado não mostrou desvio nas arestas, nas duas vistas. As fotos estão em `docs/media/edificio-frente.webp` e `docs/media/edificio-tras.webp`; os traçados 3D que lhes deram origem ficam em `trabalho/plataforma/edificio/`.

## Fotografias do site público (30 dez 2026, noite)

Sete imagens fixas do site (bairro, capa, cobertura, construção, lajes, plantas, sala) passaram pelo mesmo método:
render Cycles sem marca de água como imagem 1, prompt de geometria trancada por cena, Seedream 5.5 a 4K, 2,5 créditos
cada. Verificação por sobreposição a 50 %: as seis exteriores e a sala sem fantasmas. A planta virou maqueta de cartão
(coerente, mas de outro registo em relação ao filme do capítulo) e ficou em espera em trabalho/site/foto/.
Primeiro fotograma do filme da capa também fotografado (capa-inicio-foto.webp), com a foto da capa como imagem 2,
para servir de fotograma inicial a um clipe guiado pelo filme 3D (Seedance 2.0: início, fim e vídeo de referência).
