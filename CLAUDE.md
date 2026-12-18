# PoliLiving

Site e plataforma simulada em `docs/`, servidos pelo GitHub Pages em poli.living. HTML, CSS e JS puros, sem build. Ler `HANDOFF.md` antes de alterar seja o que for: tem o mapa das pastas, as regras do cliente e a forma de verificar.

Regras curtas:

- Design system e logótipo PoliLiving intocáveis. Aileron 400, 600 e 700. Sem sombras, sem gradientes, raio 0 (pílulas nos botões).
- Português europeu, sem travessões nem duplo hífen. Nos textos do produto, nunca "Vigobloco": dizer "pré-fabricado"; o nome da empresa só aparece na secção das entidades ("Parceiros." na landing). Sempre "Baupanel".
- Nenhuma ferramenta, skill, assistente ou repositório nomeado nas páginas. Créditos permitidos: "Dados meteorológicos: Open-Meteo" e a secção das entidades da landing ("Parceiros."), que nomeia Poliune, EcoThings (decisão de 18 dez 2026), Buildity, Universidade de Leiria e Oeste (antigo Instituto Politécnico de Leiria), Vigobloco (decisão de 6 dez 2026), Baupanel (decisão de 17 dez 2026) e Câmara Municipal de Pombal (decisão de 16 dez 2026), cada uma pelo seu logótipo monocromático na cor do texto, com o nome em `.sr` (decisão do cliente de 15 dez 2026, publicada; o cliente trata da autorização de cada entidade e, se uma recusar, o nome dela volta a texto). Cada logótipo é uma ligação, na mesma janela, para o site oficial da entidade, com o nome dela em `.sr` dentro da ligação (pedido do cliente de 17 dez 2026): Poliune https://poliune.pt, Buildity https://buildity.pt, Universidade de Leiria e Oeste https://www.ulo.pt, Vigobloco https://www.vigobloco.pt, Baupanel https://baupanel.pt e Câmara Municipal de Pombal https://www.cm-pombal.pt. A EcoThings é a única sem ligação, porque não tem site (pedido do cliente de 18 dez 2026: "Não tem site, por isso coloca só o logo"): o logótipo fica num `span` com a mesma caixa, sem realce, foco nem alvo de toque, e o nome em `.sr` no `dt`. A Universidade de Leiria e Oeste, a Vigobloco e a Baupanel (logótipo da Baupanel Portugal, de baupanel.pt) partilham, por esta ordem, o cartão "Desenvolvimento da estrutura pré-fabricada". Os logótipos estão inline em `docs/index.html`; as cópias em `handoff/design-system/assets/Parceiros/` são iguais e mudam junto com elas. A EcoThings tem cartão próprio, o segundo, a seguir à Poliune, com o papel "Arquitetura" (só esta palavra), pelo logótipo que o cliente enviou a 18 dez 2026, vetorizado numa só cor. A Buildity tem entrada própria, sem palavra de grupo, marca ou relação com a Poliune. A Câmara Municipal de Pombal é a quinta e última entrada, pelo logótipo do cabeçalho de cm-pombal.pt (só POMBAL, sem "Centro Natural de Portugal"), com o papel "Câmara Municipal"; fora dessa secção os textos ficam como estavam.
- three.js r128 UMD e GSAP 3.12.5 por cdnjs ficam fixos. Não migrar APIs nem acrescentar bundler ou frameworks.
- Simples: uma ideia por ecrã. A landing tem orçamento de 300 palavras visíveis a 390 px.
- Na plataforma, selecionar uma fração ou mudar a hora atualiza no lugar, sem a página saltar. Em ecrãs tácteis o 3D roda sozinho e a lista é o comando.
- Na landing o scroll é por páginas (decisão de 18 dez 2026): setas, PageUp/PageDown e Espaço levam ao passo ou secção seguinte ou anterior, os dois botões fixos só aparecem com a história no ecrã e nunca tapam texto, e o encaixe ao toque nunca mexe na página com o dedo no ecrã. Claim da capa: "Acessível. Inteligente. Para durar."
- Privacidade (decisão de 6 dez 2026, substitui o consentimento do inquilino): as leituras do interior vão para o servidor do edifício pela cláusula do contrato, só para manutenção e segurança, nunca para ocupação ou hábitos. O administrador vê estados, alertas e médias; o detalhe de uma fração só abre com alerta ativo ou pedido de manutenção nessa fração, motivo escrito e prazo limitado, e cada consulta fica no registo que o inquilino vê. Entre inquilinos, separação total.
- Verificar com `tools/preview/render.js` (ver `HANDOFF.md`) antes de fazer commit. Cada push publica.

Skills em `.claude/skills/` (ver o README dessa pasta).

Geometria 3D (ramo `gd/site-v2-3d`):

- O modelo do edifício sai de uma só geometria mestre, `docs/geometria.js`, derivada do projeto de arquitetura (ver `handoff/v2/geometria/`). Landing e plataforma leem dela; não desenhar caixas à parte.
- Piso 0 e três pisos. Paredes brancas recuadas, painéis pré-fabricados cinzentos nas empenas com juntas verticais, rede, postes e caixilhos em alumínio natural. Postes 65 x 65 mm contínuos do chão à cobertura; a própria rede é a platibanda da cobertura, sem guarda acima. Empenas cegas, entrada e rampa mantidas.
- Os documentos de referência (PDF do projeto, folhas e imagens de conceito) ficam em `privado/`, fora do git e fora de `docs/`. Nunca publicar.
- Fotovoltaico, potências, poupanças e sensores: não inventar; o que não estiver no projeto fica marcado como indicativo.
- Não publicar sem aprovação: o GitHub Pages só muda de ramo por decisão do cliente.
