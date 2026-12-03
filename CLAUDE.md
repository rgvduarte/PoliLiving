# PoliLiving

Site e plataforma simulada em `docs/`, servidos pelo GitHub Pages em poli.living. HTML, CSS e JS puros, sem build. Ler `HANDOFF.md` antes de alterar seja o que for: tem o mapa das pastas, as regras do cliente e a forma de verificar.

Regras curtas:

- Design system e logótipo PoliLiving intocáveis. Aileron 400, 600 e 700. Sem sombras, sem gradientes, raio 0 (pílulas nos botões).
- Português europeu, sem travessões nem duplo hífen. Nunca "Vigobloco": dizer "pré-fabricado". Sempre "Baupanel".
- Nenhuma ferramenta, skill, assistente ou repositório nomeado nas páginas. Único crédito permitido: "Dados meteorológicos: Open-Meteo".
- three.js r128 UMD e GSAP 3.12.5 por cdnjs ficam fixos. Não migrar APIs nem acrescentar bundler ou frameworks.
- Simples: uma ideia por ecrã. A landing tem orçamento de 240 palavras visíveis a 390 px.
- Na plataforma, selecionar uma fração ou mudar a hora atualiza no lugar, sem a página saltar. Em ecrãs tácteis o 3D roda sozinho e a lista é o comando.
- Privacidade: o administrador vê estados e alertas; leituras do interior de uma casa só com consentimento do inquilino.
- Verificar com `tools/preview/render.js` (ver `HANDOFF.md`) antes de fazer commit. Cada push publica.

Skills em `.claude/skills/` (ver o README dessa pasta).
