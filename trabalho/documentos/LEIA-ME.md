# Documentos técnicos de um edifício PoliLiving (30 dez 2026)

Gerados a partir de `tools/obra/docs/` (fontes em git). Um só edifício, 16 habitações, classe A+. Sem preços nos documentos: o mapa de quantidades tem as colunas de preço em branco para o concorrente.

| Ficheiro | Conteúdo | Gerar com |
| --- | --- | --- |
| `PoliLiving-caderno-de-encargos.pdf` | Cláusulas técnicas gerais e 17 capítulos (materiais, execução, receção), notas legais sobre o procedimento | `node tools/obra/docs/gerar-caderno.js` |
| `PoliLiving-mapa-de-quantidades.pdf` e `.xlsx` | 17 capítulos, 101 artigos medidos sobre a geometria mestre; Excel com fórmulas de total | `node tools/obra/docs/gerar-mapa.js` e `python3 tools/obra/docs/gerar-mapa-xlsx.py` |
| `PoliLiving-especialidades.pdf` | Memórias de arquitetura, ventilação, ITED, eletricidade, climatização e fotovoltaico (projeto base) | `node tools/obra/docs/gerar-especialidades.js` |
| `PoliLiving-pre-certificado-energetico.pdf` | Simulação REH por fração, classe A+ com 21 kWp; não é um certificado do SCE | `node tools/obra/docs/gerar-certificado.js` |

Decisões do cliente incorporadas: tudo elétrico, termoacumulador, split na sala e pré-instalação nos quartos, só fotovoltaico, vidro duplo sem controlo solar, XPS na cobertura, lã de rocha, estores exteriores manuais, tela asfáltica de xisto branco (sem gravilha), guardas em barras verticais, rodapé PVC branco, fachada Baupanel no mapa com a variante B (betão pré-fabricado de 20 cm) em alternativa.

Hipóteses da simulação energética a confirmar no projeto de execução: altitude 80 m (zona I1 V2), frente a sul, 0,6 renovações por hora, Uw 1,6 a 1,8 W/m²°C, produção fotovoltaica de 1 400 kWh/kWp.ano.

Precisa de `NODE_PATH=/home/user/PoliLiving/node_modules:/opt/node-tools/node_modules` (Playwright) e de `openpyxl` para o Excel.

## Briefing, requisitos e controladores, nota aos pré-estudos (31 de dezembro de 2026)

| Ficheiro | O que é | Gerar |
| --- | --- | --- |
| `PoliLiving-briefing-especialidades.pdf` | Briefing do promotor aos projetistas: solução regulamentar de menor custo por especialidade, com as decisões de dezembro e o anexo da infraestrutura da plataforma. Substitui o briefing de 1 de dezembro de 2026. | `node tools/obra/docs/gerar-briefing.js` |
| `PoliLiving-especialidades-e-controladores.pdf` | Requisitos de projeto por especialidade e lista de controladores a comprar, por bloco, com sensores por cabo. Substitui a versão de 1 de dezembro de 2026. | `node tools/obra/docs/gerar-controladores.js` |
| `PoliLiving-pre-estudos-nota-de-atualizacao.pdf` | Diferenças entre os seis pré-estudos de 28 de dezembro e os documentos de 30 de dezembro, com as decisões em aberto. | `node tools/obra/docs/gerar-nota-pre-estudos.js` |
| `pre-estudos-28dez/` | Os seis pré-estudos para orçamentação de especialidades e o ficheiro completo, tal como emitidos a 28 de dezembro de 2026 (marca anterior; a fonte não está neste repositório). | não se gera |
| `anterior-1dez/` | As versões de 1 de dezembro de 2026 do briefing e dos requisitos e controladores (marca anterior, ReportLab). | não se gera |

Os três geradores usam `papel.js`, `edificio.js` e `quantidades.js` como os restantes, e precisam do `NODE_PATH` indicado acima.

## Elevador (31 de dezembro de 2026)

O elevador de todos os documentos é a plataforma elevatória tipo homelift da proposta Primelift P25-0991.2, de 22 de outubro de 2025 (modelo Personlift Innova, catálogo Eleser): 450 kg, 6 pessoas, 0,15 m/s, 4 acessos, caixa de 1,60 x 1,80 m, poço de 0,20 m, altura do último piso de 2,66 m, curso de 8,93 m, central hidráulica de motor submerso, monofásica de 4 cv. A proposta e as fichas técnicas ficam fora do git, em `privado/fornecedores/elevador-primelift/`, e na Drive (05 Documentos técnicos, pasta "Elevador Primelift"). Substitui o ascensor elétrico de 630 kg que o caderno de encargos, o mapa de quantidades e o pack de especialidades diziam a 30 de dezembro.
