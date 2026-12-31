# construcao-montagem.blend

Animação da construção do edifício, a mesma do passo "Feito em fábrica." de poli.living, gravada em chaves (keyframes) a partir do guião procedimental de `tools/obra/montagem.py`. Feito a 31 dez 2026 com `tools/obra/exportar-blend.py` em Blender 5.3 (bpy). Abrir em Blender 5.3 ou mais recente.

- 1099 imagens a 24 im/s (45,8 s), câmara de obra parada, interpolação constante (uma pose por imagem, como no filme).
- Capítulos por imagem: terreno 1 a 102, núcleo 103 a 249, paredes 250 a 440, lajes 441 a 621, fachada 622 a 761, varandas 762 a 935, cobertura 936 a 1099. O filme do site usa as imagens 1 a 935, acelerado para menos de 10 s.
- Texturas empacotadas no ficheiro; as de vírgula flutuante em meia precisão (DWAA). Motor Cycles; perfil de saída 1920 x 1080, 24 amostras.
- Não ficou em chaves: a escavação do poço e a marcação a giz no capítulo do terreno (o guião move os vértices por função). No ficheiro aparecem já no estado final.
- Para regenerar: `POLI_OBRA=<pasta de trabalho com geo.json e ativos> python tools/obra/exportar-blend.py --saida construcao-montagem.blend`, com o Python que tem o módulo bpy.
