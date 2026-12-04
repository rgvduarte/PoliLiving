# PoliLiving: guia de passagem

Estado do projeto a 3 de dezembro de 2026, para quem pegar nele a seguir.

## O que é

PoliLiving é a linha de habitação acessível da Poliune para municípios, para arrendamento ou venda, entregue chave na mão: edifícios-tipo replicáveis em painéis pré-fabricados (lajes e painéis estruturais pré-fabricados, paredes de limite Baupanel), com monitorização passiva, partilha da energia solar por permilagem e um servidor local de gestão. O primeiro edifício é o projeto "Renda Acessível", em Pombal: 16 fogos, quatro por piso em quatro pisos (piso 0 a 3), dois T1 e dois T2 por piso, cobertura fotovoltaica de cerca de 38 kWp, solar térmico, bomba de calor para AQS, VMC e ar condicionado.

## Onde está cada coisa

| Pasta | Conteúdo |
| --- | --- |
| `docs/` | O site publicado no GitHub Pages: `index.html` (página de apresentação) e `plataforma.html` (plataforma de gestão simulada). Fontes em `docs/fonts/`, imagem de partilha em `docs/img/`. |
| `handoff/design-system/` | O sistema de design PoliLiving: `README.md` (livro de marca), `tokens.json` (cores, tipografia, espaçamentos), `components/` (pré-visualizações e guias), `assets/Logos/`. |
| `handoff/apresentacao/` | A apresentação inicial, 16 folhas 16:9: `deck.json` (ordem), `deck.css`, `slides/*.html`. As imagens do logótipo Poliune nas folhas apontam para ficheiros da plataforma onde a apresentação foi publicada; substituir por `handoff/design-system/assets/Logos/` se for preciso reconstruir. As fontes referidas em `deck.json` estão em `docs/fonts/`. |
| `handoff/docs/` | Exportações em Markdown dos documentos: a estratégia de gestão e partilha solar, e o business plan anterior (desatualizado: foi feito para 20 fogos e para um modelo de gestão que ficou por definir). Também o guia de instalação Home Assistant (`deployment-home-assistant.md`), o relatório dos skills e os registos DNS do domínio. |
| `handoff/briefs/` | `brief-v2.txt`, o briefing acumulado com todas as decisões do cliente por ordem (a última secção manda), e `spec.txt`, a especificação de design que serviu de base. Nomes de ferramentas externas foram retirados. |
| `handoff/imagens/` | Imagem do logótipo para grupos de mensagens, clara e escura. |
| `tools/preview/` | Ferramenta de captura de ecrã das páginas com Playwright, usada para verificar cada alteração (ver abaixo). |

## Regras que o cliente fixou

- Design system e logótipo PoliLiving intocáveis: quadrado laranja, "Poli" a negrito e "Living" normal, fonte Aileron (pesos 400, 600 e 700; nunca 300, nunca monoespaçada), cores papel, betão e laranja Poliune.
- Simples e fácil de apanhar: uma ideia por ecrã, uma frase por vista, o resto escondido em "Mais". A página de apresentação tem um orçamento de palavras (ver briefing).
- Tom profissional e operacional, sem frases de efeito.
- Nunca escrever "Vigobloco": dizer "pré-fabricado". Escrever sempre "Baupanel".
- Nunca nomear no produto ferramentas, skills, assistentes de IA ou repositórios usados para o construir. O único crédito permitido é "Dados meteorológicos: Open-Meteo".
- Português europeu, sem travessões nem duplo hífen. Valores sem IVA com a nota "Acresce IVA à taxa em vigor." onde aparecem valores.
- Proteção de dados: o administrador vê estados e alertas das frações; as leituras do interior de uma casa só com consentimento do inquilino, com prazo e registo de acessos.
- Na plataforma, escolher uma fração ou mudar a hora atualiza no lugar, sem a página saltar para o topo. Em ecrãs tácteis o 3D não se arrasta: roda sozinho e a lista é o comando.

## Como verificar uma alteração

```
cd tools/preview
NODE_PATH= node render.js ../../docs index.html /tmp/out 1440 900 none "y0,y2700,hover:[data-hotspot]:not([hidden])"
NODE_PATH= node render.js ../../docs plataforma.html /tmp/out 390 844 admin "edificio,tap:[data-unit='3.2']"
```

Passos: um nome de rota (captura da página inteira), `yNNNN` (desloca e captura o ecrã), `hover:<seletor>`, `tap:<seletor>`, `click:<seletor>` (imprime a posição de scroll antes e depois, para confirmar que a página não saltou). Precisa de Playwright com Chromium; as bibliotecas externas das páginas são servidas a partir de `tools/preview/vendor/` para o teste não depender da rede.

## Publicação

O GitHub Pages serve a pasta `docs/` deste ramo (Settings, Pages, pasta /docs). Cada push publica. Endereço: https://poli.living. No DNS do domínio só ficam os quatro A e os quatro AAAA do GitHub e o CNAME www; os A 15.197.148.33 e 3.33.130.190 (estacionamento do registador) impedem o certificado HTTPS.

## Por fazer ou a confirmar

- Custos por casa (T1, T2), por piso e por edifício: em estudo. A landing mostra "Em estudo" na secção de custos; quando houver valores, mostrar sem IVA com a nota "Acresce IVA à taxa em vigor."
- A agenda de Pombal na plataforma é de exemplo: a Câmara publica a agenda em PDF mensal; importar exige tratamento ou dados estruturados da Câmara.
- Confirmar com a E-REDES se aceita coeficientes de partilha dinâmicos a cada 15 minutos; caso contrário a sobra de uma fração é vendida em vez de passar às outras.
- Decidir o cenário da energia solar: A (solar gratuito para as frações, só o excedente para o fundo) ou B (tarifa solar a metade do preço da rede, a favor do fundo).
- Modelo de gestão do edifício por definir; a plataforma foi desenhada para servir qualquer um.
- Apresentação e documento de estratégia já não nomeiam a Vigobloco (decisão do cliente a 3 de dezembro de 2026).
