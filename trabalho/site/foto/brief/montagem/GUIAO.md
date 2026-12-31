# Guião: filme da montagem ("Feito em fábrica.") com a qualidade da fotografia da cobertura

Data: 31 dez 2026. Para gerar no Higgsfield (Seedance 2.6, gerações grátis) e no chat do Claude (imagens ilimitadas do plano).

## 1. Objetivo

Substituir o filme 3D `docs/media/construcao.mp4` (9,75 s, 1920 x 1080, 24 im/s) por um filme fotográfico com a mesma câmara e a mesma sequência, com as texturas da fotografia da cobertura: terreno seco, gravilha, oliveiras, betão pré-fabricado com poros e manchas, alumínio natural, céu com nuvens leves.

## 2. Porque é que o filme da cobertura ficou bem

1. Partiu de duas fotografias em 4K, não do 3D. O modelo de vídeo copia o que vê nas imagens inicial e final; se estas forem fotográficas, o filme é fotográfico.
2. As fotografias foram feitas por edição: primeiro a geometria do 3D, depois as texturas de uma referência real. A geometria ficou fixa (cerca de 44 % das arestas em comum com o 3D), as texturas vieram da referência.
3. O movimento era simples e curto (uma subida de drone). Quanto menos coisas se mexem, menos o modelo inventa.

O filme da montagem tem três dificuldades a mais: grua, painéis em movimento e um edifício que cresce. Por isso o guião tem um fotograma intermédio e a opção de fazer o filme em duas metades.

## 3. Ficheiros nesta pasta

| Ficheiro | Para quê |
|---|---|
| `fabrica-3d-referencia.mp4` | Filme 3D de referência (câmara, tempos, geometria). Entra no Seedance como vídeo de referência. |
| `fabrica-3d-inicio.png` | Fotograma 0 do 3D: terreno vazio com a marcação das fundações. |
| `fabrica-3d-meio.png` | Fotograma aos 4,9 s: dois pisos de painéis com escoras, grua a pousar uma laje. |
| `fabrica-3d-fim.png` | Último fotograma do 3D: edifício completo, grua ao lado. |
| `fabrica-foto-fim.png` | Fotografia final já aprovada (mesma câmara do 3D, envolvente da cobertura). É a imagem final do filme. |
| `cobertura-foto-referencia.png` | Fotografia da cobertura: a referência de texturas. |

## 4. Passo A: fotogramas chave em fotografia (chat do Claude, ilimitado)

Modelo: Nano Banana 3 ou Seedream 5.0 Pro, 2K, formato 16:9. Pedir sempre "same camera, same framing" e verificar a olho se a estrada, as árvores e as colinas ficaram no mesmo sítio da fotografia final.

### A1. Fotograma inicial (terreno vazio)

Referências, por esta ordem: `fabrica-foto-fim.png`, `cobertura-foto-referencia.png`.

```
Edit the first photo. Remove the building, the crane, the truck and all concrete panels. Leave the empty plot: compacted gravel and dry earth with the thin white chalk outline of the foundations on the ground, exactly where the building stood. Keep the road in the foreground, the olive trees, the dry grass, the hills and the sky identical. Same camera, same framing, same light. Match the ground, gravel and tree textures of the second image. No people, no vehicles, no text, no logo.
```

### A2. Fotograma intermédio (dois pisos montados)

Referências, por esta ordem: `fabrica-3d-meio.png`, `fabrica-foto-fim.png`, `cobertura-foto-referencia.png`.

```
Turn the first image, a 3D render, into a photograph taken from exactly the same camera position and framing. Keep every element in place and at the same size: the grey precast concrete wall panels standing two floors high with their steel push-pull props, the hollow-core slab hanging from the yellow crane hook, the telescopic mobile crane and the flatbed truck on the right, the chalk foundation outline, the road in the foreground. Give them the real materials of the second and third images: concrete with pores, formwork marks and slight stains, galvanised steel props, dry grass, gravel, olive trees, light clouds. Daylight, soft shadows in the same direction as the second image. No people, no extra vehicles, no text, no logo.
```

### A3. Fotograma final

Já existe: `fabrica-foto-fim.png`. Não gerar outro, para a última imagem do filme bater com a imagem fixa que o site mostra a seguir.

### Verificação dos fotogramas

Antes de gastar gerações de vídeo, comparar cada fotograma com o 3D correspondente: estrada, árvores, colinas, grua e painéis no mesmo sítio. Se um elemento saltou de posição, repetir a geração (é ilimitado). Enviar os três para esta sessão: faço a medição das arestas em comum (meta: 40 % ou mais).

## 5. Passo B: testes a 480p (Kling 4.5 Preview, 6 grátis)

Servem só para ver se o modelo entende o movimento. Mesmo prompt do passo C, com imagem inicial A1 e final `fabrica-foto-fim.png`. Se os painéis se deformarem ou a grua mudar de forma, ajustar o prompt antes de gastar os 1080p.

## 6. Passo C: filme em 1080p (Seedance 2.6, 4 grátis)

Parâmetros: 16:9, 1080p, sem áudio. Vídeo de referência `fabrica-3d-referencia.mp4`.

### C1. Filme inteiro, 10 s (primeira tentativa)

Imagem inicial A1, imagem final `fabrica-foto-fim.png`.

```
Photoreal construction timelapse from a fixed tripod camera, same framing as the start and end images. Follow the reference video exactly for timing, camera and geometry. A telescopic mobile crane lifts grey precast concrete wall panels and hollow-core slabs from a flatbed truck and places them floor by floor, held by steel props, until the four-storey building stands complete with its aluminium vertical-bar balcony railings and white window frames. Real materials: concrete with pores and formwork marks, galvanised steel, dry grass, gravel, olive trees, light clouds. Daylight, soft shadows. Smooth, continuous motion, no morphing, no flicker, no camera movement, no people, no added vehicles, no text, no logo. End exactly on the end image.
```

### C2. Se a geometria fugir: duas metades de 5 s

Metade 1: imagem inicial A1, imagem final A2, vídeo de referência cortado aos 4,9 s (peça-me o ficheiro `fabrica-3d-referencia-1.mp4`).

```
Photoreal construction timelapse from a fixed tripod camera, same framing as the start and end images. Follow the reference video for timing and geometry. A telescopic mobile crane lifts grey precast concrete wall panels from a flatbed truck and stands them on the chalk outline, held by steel push-pull props, building the first two floors; the last slab hangs from the hook as in the end image. Real materials: concrete with pores and formwork marks, galvanised steel, dry grass, gravel, olive trees. Daylight, soft shadows. Smooth motion, no morphing, no camera movement, no people, no text, no logo. End exactly on the end image.
```

Metade 2: imagem inicial A2, imagem final `fabrica-foto-fim.png`, vídeo de referência a partir dos 4,9 s (`fabrica-3d-referencia-2.mp4`).

```
Photoreal construction timelapse from a fixed tripod camera, same framing as the start and end images. Follow the reference video for timing and geometry. The crane places the remaining slabs and panels, the props are removed, and the four-storey building is completed with its aluminium vertical-bar balcony railings and white window frames; the crane rests beside the building at the end. Real materials as in the images. Daylight, soft shadows. Smooth motion, no morphing, no camera movement, no people, no text, no logo. End exactly on the end image.
```

Junto as duas metades aqui com um fundido de 0,5 s no fotograma A2.

## 7. O que faço com o resultado

1. Medição: arestas em comum entre o último fotograma e `fabrica-foto-fim.png`; cortes bruscos (diferença média entre fotogramas acima de 12).
2. Se houver um salto, corto e fundo as partes, como no filme da cobertura.
3. Marca de água, cartaz inicial novo, instalação em `docs/media/construcao.mp4`, versão anterior guardada em `trabalho/site/filme`, commit, publicação, cópia na Drive.

## 8. Critérios para aprovar

- Câmara fixa do princípio ao fim.
- Último fotograma igual à fotografia final (a transição para a imagem fixa do site não pode saltar).
- Nenhum veículo, pessoa ou elemento a mais; a grua mantém a forma.
- Texturas do terreno e das árvores iguais às da fotografia da cobertura.
- Sem texto nem logótipos gerados (a marca de água é posta depois).

## 9. Custos, se os grátis não chegarem

Seedance 2.0 por esta ligação: 120 créditos por 10 s a 1080p, 45 a 720p. Fotogramas em 4K por edição: 2,5 créditos cada. Orçamento realista com duas tentativas: 250 a 300 créditos.
