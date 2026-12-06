# PoliLiving: gestão do edifício e partilha da energia solar

Dec 1, 2026 · @Gonçalo Duarte

Atualizado a 6 de dezembro de 2026: novo modelo de proteção de dados (decisão do cliente), na secção Duas vistas, dados separados.

## Resumo

O edifício produz energia solar como um todo e reparte-a automaticamente pelas frações segundo a permilagem: um T2 recebe mais do que um T1, na proporção da sua área. O que nenhuma fração consegue usar é vendido à rede como um só produtor, e essa receita entra num fundo do edifício para pinturas, reparações e obras.

A mesma plataforma tem duas vistas com dados separados:

- **Administrador do edifício:** vê o edifício inteiro, a energia, o fundo e os alertas. Das frações vê estados, alertas e médias; o detalhe das leituras de uma casa só abre com um alerta ativo ou um pedido de manutenção nessa fração, com um motivo escrito que fica registado.
- **Inquilino:** vê tudo da sua casa, a sua quota solar e a sua poupança, os números globais do edifício e o registo de quem consultou as leituras da casa. Nunca vê dados de outra fração.

Tudo corre num servidor local no edifício. A regra de partilha é uma só e é igual para todos: cada um sabe quanto recebe e porquê.

A partilha automática por permilagem e a venda do excedente dependem do regime de autoconsumo coletivo e de uma entidade gestora. Os pontos a confirmar com a E-REDES e a ERSE estão no Enquadramento legal.

## Duas vistas, dados separados

Cada pessoa vê o que precisa para o seu papel e nada mais. A separação é feita no servidor do edifício, não no ecrã: os dados de uma fração nunca chegam ao ecrã de outra fração.

| Informação | Administrador do edifício | Inquilino |
| --- | --- | --- |
| Produção solar, consumo total e venda à rede | Sim | Sim, valores do edifício |
| Fundo do edifício: receita e despesas | Sim | Sim, saldo e utilização |
| Envolvente e estrutura (cobertura, juntas, painéis) | Sim | Estado geral |
| Equipamentos comuns (elevador, VMC, bombas de calor, inversor) | Sim | Avisos que o afetam |
| Energia da fração: consumo, quota solar, poupança | Consumo a cada 15 minutos e totais, necessários para a partilha e a faturação (a confirmar com o jurídico se basta o total diário) | Sim, a sua fração |
| Sensores dentro da casa (humidade, CO2, temperatura por divisão, fuga de água, filtro da VMC) | Estado, alerta e médias da fração; o estado do filtro da VMC (vida restante), que serve o plano de manutenção | Sim, a sua fração |
| Leituras detalhadas de uma casa | Só com alerta ativo ou pedido de manutenção nessa fração, com motivo escrito e por prazo limitado | Sim, e o registo de cada consulta |
| Dados de outras frações | Não aplicável | Nunca |

Regras de proteção de dados aplicadas (decisão do cliente a 6 de dezembro de 2026; substitui o modelo anterior, em que o detalhe de uma casa dependia do consentimento do inquilino, pedido na plataforma):

- **Base e finalidade:** as leituras do interior de cada casa (temperatura, humidade, CO2 do quarto, fuga de água, filtro da VMC, energia da fração) vão para o servidor do edifício ao abrigo de uma cláusula do contrato de arrendamento, com um anexo de informação sobre dados pessoais. A finalidade é fechada: manutenção e segurança do edifício (humidade e condensação, ventilação, fugas de água, filtro da VMC, avarias de sensores, energia e repartição solar).
- **Nunca para vigiar:** os dados nunca servem para controlar a ocupação, a presença ou os hábitos do inquilino. Não há sensores de movimento.
- **Minimização:** o administrador vê sempre estados, alertas e médias de cada fração, não as leituras por divisão.
- **Detalhe só com motivo:** o detalhe das leituras do interior de uma fração abre-se quando há um alerta ativo nessa fração ou um pedido de manutenção, com um motivo escrito. O acesso dura um prazo limitado, ligado ao alerta ou ao pedido; a plataforma simulada usa 30 dias como valor de simulação.
- **Registo de acessos:** cada consulta fica registada (quem, quando, motivo) e o inquilino vê esse registo no ecrã da casa. Não há botão de dar ou retirar consentimento: o ecrã explica a regra do contrato e mostra o registo.
- **Direitos do inquilino:** vê tudo da sua casa e pode pedir uma cópia dos seus dados.
- **Assistente local:** usa as leituras do interior de uma fração só quando há um alerta ativo ou um pedido de manutenção nessa fração, e diz qual foi o motivo. Exceção, a confirmar com o cliente: os textos e relatórios para o próprio inquilino, entregues só a essa fração, usam contadores, médias e alertas, sem precisar dessa base.
- **Separação entre inquilinos:** total. Os dados de uma fração nunca chegam a outra; os ecrãs das casas não têm conta no servidor de gestão e cada um lê só o tópico da sua fração (ver o guia de instalação, secção 7).
- **Dados no edifício:** as leituras ficam no servidor local. Para fora sai apenas o necessário: os totais de energia para a repartição e alertas.
- **Conservação:** o prazo de conservação dos dados fica definido no contrato.

O inquilino vê tudo num ecrã dentro da casa; o acesso pelo telemóvel fica para uma fase seguinte, sem quebrar a separação entre frações (guia de instalação, secção 7). O administrador usa a plataforma de gestão.

## Partilha da energia solar por permilagem

A produção da cobertura é repartida a cada 15 minutos, que é o intervalo em que os contadores inteligentes medem. A regra é uma só, automática e igual para todos.

1. **Quota por permilagem.** Cada fração tem direito a uma parte da produção igual à sua permilagem. Um T2 com mais área tem mais permilagem e recebe mais.
2. **Nada se perde dentro do edifício.** Se uma fração consome menos do que a sua quota, a sobra volta ao total e é repartida pelas frações que ainda estão a consumir, também por permilagem.
3. **Partes comuns.** Se todas as frações estiverem servidas, a sobra alimenta o elevador, a iluminação e os equipamentos comuns. Isto reduz a despesa do condomínio.
4. **Água quente.** Se ainda sobrar, as bombas de calor de AQS aquecem os depósitos antecipadamente, também por permilagem. A água quente funciona como bateria.
5. **Venda à rede.** O que resta é vendido como produção do edifício e a receita entra no fundo do edifício.

Exemplo com quatro frações, num quarto de hora em que a cobertura produz 5,0 kWh. As áreas são ilustrativas: T1 com 65 m² e T2 com 87 m².

| Fração | Permilagem no exemplo | Consumo (kWh) | Quota inicial (kWh) | Recebe da sobra (kWh) | Solar recebido (kWh) | Vem da rede (kWh) |
| --- | --- | --- | --- | --- | --- | --- |
| T1 A | 214 ‰ | 0,50 | 1,07 | 0,00 | 0,50 | 0,00 |
| T1 B | 214 ‰ | 2,00 | 1,07 | 0,43 | 1,50 | 0,50 |
| T2 A | 286 ‰ | 1,00 | 1,43 | 0,00 | 1,00 | 0,00 |
| T2 B | 286 ‰ | 2,50 | 1,43 | 0,57 | 2,00 | 0,50 |
| Total | 1000 ‰ | 6,00 | 5,00 | 1,00 | 5,00 | 1,00 |

O T1 A e o T2 A não usam toda a quota. A sobra de 1,00 kWh vai para o T1 B e o T2 B, na proporção 214 para 286. Nenhum kWh solar sai do edifício enquanto houver consumo cá dentro.

A permilagem é a da constituição da propriedade horizontal. Se o edifício ficar com um único proprietário, usa-se a mesma regra com coeficientes proporcionais à área útil de cada fração.

## Excedente vendido à rede e fundo do edifício

O edifício vende o excedente como um único produtor e a receita entra num fundo do edifício, com movimentos visíveis para todos na plataforma. A venda rende pouco por kWh: o maior valor está em consumir a energia dentro do edifício. Por isso a regra de partilha esgota primeiro o consumo interno e só depois vende.

Para o fundo crescer de forma relevante há uma segunda opção: uma **tarifa solar do edifício**. Cada kWh solar que uma fração recebe é pago a um preço fixo abaixo do da rede, e essa receita também entra no fundo. O inquilino continua a pagar menos do que pagaria à rede.

| Cenário por ano | Fundo do edifício | Poupança total dos inquilinos | Poupança por fogo |
| --- | --- | --- | --- |
| A. Energia solar gratuita para as frações, só o excedente vendido | cerca de 1.000 a 1.400 € | cerca de 5.400 € | cerca de 340 € |
| B. Tarifa solar a metade do preço da rede, mais o excedente vendido | cerca de 3.700 a 4.100 € | cerca de 2.700 € | cerca de 170 € |

Pressupostos, a validar no projeto de eletricidade: 38 kWp na cobertura, cerca de 55 MWh produzidos por ano, cerca de 30 MWh consumidos dentro do edifício e 20 a 27 MWh vendidos; rede a cerca de 0,18 €/kWh, venda a cerca de 0,05 €/kWh, tarifa solar a 0,09 €/kWh; 16 fogos, quatro por piso, dois T1 e dois T2. Valores sem IVA; acresce IVA à taxa em vigor.

O fundo tem regras simples, escritas no regulamento do edifício: só paga conservação e obras (pinturas, impermeabilização, equipamentos comuns); cada entrada e saída aparece na plataforma; o saldo é apresentado uma vez por ano.

## Enquadramento legal

O modelo encaixa no autoconsumo coletivo previsto no Decreto-Lei n.º 15/2022, que organiza o Sistema Elétrico Nacional. Os pormenores seguem o regulamento de autoconsumo da ERSE e os procedimentos da E-REDES. Esta secção resume o essencial; nada aqui substitui parecer jurídico.

- **Autoconsumo coletivo:** as frações e as partes comuns do mesmo edifício partilham a produção de uma unidade de produção comum.
- **Entidade gestora (EGAC):** é obrigatória. Comunica à E-REDES como se reparte a energia e gere a relação com os participantes. Pode ser o proprietário, o condomínio ou uma empresa contratada.
- **Regulamento interno:** os participantes aprovam as regras de partilha, os preços e o destino da receita.
- **Repartição:** a E-REDES aplica coeficientes de partilha aos dados de 15 minutos dos contadores.
- **Licenciamento:** com 38 kWp a instalação passa os 30 kW, o que implica registo prévio e certificado de exploração na DGEG.
- **Venda do excedente:** faz-se por contrato com um comercializador ou agregador, em nome de quem detém a instalação.

A confirmar antes de fechar o modelo:

- [ ] Se a E-REDES aceita coeficientes dinâmicos calculados pela EGAC a cada 15 minutos (permilagem com redistribuição da sobra) ou se é preciso usar coeficientes fixos.
- [ ] Quem detém a instalação e vende a energia, e como a receita chega ao fundo.
- [ ] Tratamento fiscal da receita da venda e da tarifa solar.
- [ ] Inclusão da partilha e dos dados de energia no contrato de arrendamento.

## O que ganha cada parte

| Parte | O que ganha | O que vê na plataforma |
| --- | --- | --- |
| Inquilino | Fatura mais baixa, casa mais saudável, regra de partilha que entende | A sua casa, a sua quota solar e poupança, o estado e o fundo do edifício |
| Proprietário ou promotor | Edifício conservado com dinheiro próprio do edifício, avarias detetadas cedo, ativo com estado medido | Tudo o que é do edifício, alertas das frações, fundo, partilha de energia |
| Condomínio ou gestor | Despesa comum mais baixa, receita para obras, operação num único painel | Igual ao proprietário, com as ordens de trabalho |
| Município | Habitação acessível com custos de energia mais baixos e relatórios do edifício | Relatório anual agregado, sem dados de frações |

A mensagem para quem arrenda é curta: a casa recebe energia solar todos os dias, na proporção do seu tamanho, e o que sobra paga a conservação do prédio.

## Implementação técnica

Tudo assenta em peças correntes e num servidor local no edifício. A partilha calcula-se no edifício e a repartição oficial é feita pela E-REDES com os mesmos dados.

| Peça | Função |
| --- | --- |
| Contadores inteligentes E-REDES, um por fração e um das partes comuns | Medição oficial a cada 15 minutos, base da faturação |
| Medidor no inversor e um medidor por fração no quadro | Leitura em tempo real para a plataforma e para comandar a AQS |
| Servidor local (Home Assistant) | Recolhe dados, calcula a partilha, guarda o histórico, separa as vistas |
| Comando das bombas de calor de AQS (Modbus) | Aquece os depósitos quando há sobra |
| Plataforma, vista administrador | Edifício, energia, fundo, alertas, ordens de trabalho, comunicações |
| Plataforma, vista inquilino | Ecrã na casa: a sua casa, a sua quota, o edifício, o tempo e a agenda de Pombal (telemóvel numa fase seguinte) |
| Agente local (modelo de linguagem aberto) | Relatório mensal de cada fração com a partilha explicada, resumos para o administrador |

O cálculo corre a cada 15 minutos: lê a produção e os consumos, aplica a regra de partilha, liga a AQS onde há sobra e regista o que foi vendido. No fim do mês, cada fração recebe o seu extrato: solar recebido, energia da rede, poupança e contributo para o fundo.

## Decisões em aberto

- [ ] Cenário A (solar gratuito) ou B (tarifa solar a favor do fundo).
- [ ] Ordem entre partes comuns e frações: a proposta dá prioridade às frações.
- [ ] Quem é a entidade gestora do autoconsumo coletivo.
- [ ] Quem detém a instalação fotovoltaica e o contrato de venda.
- [ ] Regras de uso do fundo e quem as aprova.
- [ ] Cláusula de dados e anexo de informação sobre dados pessoais no contrato de arrendamento, com a finalidade fechada, o prazo de acesso ao detalhe e o prazo de conservação (o modelo foi decidido a 6 de dezembro de 2026; a redação fica com o jurídico).
