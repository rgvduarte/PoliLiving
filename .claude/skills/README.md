# Skills instalados

Pastas isoladas copiadas dos repositórios de origem (nunca packs inteiros). Cada pasta tem o seu LICENSE. Nada daqui entra em `docs/`: nenhum skill, ferramenta ou repositório pode ser nomeado no produto.

| Pasta | Origem | Para quê |
| --- | --- | --- |
| accessible-animation, svg-animation | iart-ai/web-animation-skills (MIT) | Movimento reduzido em três níveis, sem apagar foco e fades |
| cinematic-scroll, scroll-audit | MustBeSimo/web-design-studio (MIT) | Cena 3D guiada por scroll: estados, noscript, auditoria |
| gsap-scrolltrigger, gsap-performance | greensock/gsap-skills (MIT) | ScrollTrigger: labels, snap, refresh, will-change |
| build-threejs-scroll-worlds | MengTo/Skills (MIT), sem a pasta demo | Ledger de câmara por quadro, override mobile, dispose |
| playwright-cli | microsoft/playwright-cli (Apache-2.0) | QA em WebKit e Firefox, emulação de dispositivos; só em máquina local |
| coordinated-data-views | dembrandt/dembrandt-skills (MIT) | Lista e modelo 3D sincronizados na plataforma |
| dashboards-and-real-time-visualization | openai/plugins (MIT declarado) | Dado vivo vs histórico, leituras obsoletas, quiosque vs administrador |
| home-assistant-best-practices | homeassistant-ai/skills (MIT) | Instalação real: contadores a 15 min, dashboards por utilizador, alertas |
| poli-living-animation | kit do cliente (v2) | Migração do 3D para a geometria do projeto: inventário, geometria mestre, verificação |
| plantas-poliliving | nosso | Plantas, mapas e esquemas de implantação com o traço do design system: papel claro, uma cor, texto sem halo |

Regras que prevalecem sobre qualquer skill:

- As páginas usam three.js r128 em UMD e GSAP 3.12.5 por cdnjs, sem bundler. Não migrar APIs, não acrescentar React, Lenis, Chart.js ou build.
- Em ecrãs tácteis o 3D roda sozinho e a lista é o comando. Isto prevalece sobre "uma vista de cada vez em mobile".
- Texto das páginas em português europeu, sem travessões. Não copiar frases dos skills para texto de página.
- Verificar cada alteração com `tools/preview/render.js` antes de publicar.
