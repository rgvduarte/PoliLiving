# PoliLiving: guia de instalação em Home Assistant

3 de dezembro de 2026. Versão de referência: Home Assistant 2026.11 em Home Assistant OS; tudo o que aqui se descreve existe desde 2026.10. Em versões anteriores, "Ferramentas" chamava-se "Ferramentas de programador" (até 2026.8) e as "Apps" "add-ons" (até 2026.2).

Este guia liga cada vista da plataforma simulada (`docs/plataforma.html`) a uma configuração real para o edifício de Pombal: 16 frações, quatro por piso, pisos 0 a 3, dois T1 e dois T2 por piso, cerca de 38 kWp na cobertura.

## 1. Arquitetura

Um servidor no edifício corre o Home Assistant OS. Para fora saem só os totais de energia para a repartição e os alertas. Tempo em Pombal pela integração `open_meteo`; agenda e plano de manutenção em `local_calendar`; alertas e ordens de trabalho em `local_todo`.

| Origem | Como chega | Integração |
| --- | --- | --- |
| Potência de cada fração e das partes comuns (17 contadores no quadro geral) | Modbus RTU por RS-485, gateway para Modbus TCP | `modbus` (só em YAML) |
| Inversor, contador totalizador, bomba de calor de AQS | Modbus TCP | `modbus` ou a integração do fabricante |
| Envolvente: caleiras, juntas, painéis (23 sensores) | LoRaWAN, gateway interior | servidor LoRaWAN local em App, publica por MQTT |
| Interior das casas: temperatura, humidade, CO2 por divisão, filtro da VMC | LoRaWAN ou Zigbee | MQTT ou `zha` |

## 2. Pisos, frações e nomes

Criar quatro pisos ("Piso 0" a "Piso 3") e uma área por fração ("Fração 0.1" a "Fração 3.4") no seu piso, mais "Cobertura", "Partes comuns", "Quadro geral" e "Central de AQS". Etiquetas "T1" e "T2" nas frações: gatilhos e vistas visam um piso ou uma etiqueta em vez de listas de entidades.

| Tipo | Frações | Área útil | Permilagem por fração |
| --- | --- | --- | --- |
| T1 | 8 | 65 m² | 53,45 ‰ |
| T2 | 8 | 87 m² | 71,55 ‰ |
| Piso | 4 | 304 m² | 250 ‰ |

Até existir a constituição da propriedade horizontal, a permilagem é a proporção da área útil.

Nomes, com a fração 2.1 como exemplo; produção, partes comuns e AQS seguem o padrão (`sensor.pv_energia_15min`, `sensor.comuns_energia_15min`, `sensor.aqs_energia_15min`).

| Entidade | Função |
| --- | --- |
| `sensor.fracao_2_1_potencia` | Potência lida ao contador Modbus, em W |
| `sensor.fracao_2_1_energia` | Energia acumulada pelo integrador, em kWh |
| `sensor.fracao_2_1_energia_15min`, `_mes`, `_ano` | Contadores de 15 minutos, mensal e anual |
| `sensor.fracao_2_1_solar_15min`, `_rede_15min`, `_sobra_15min`, `_solar_dia` | Resultado da partilha |
| `binary_sensor.fracao_2_1_aviso` | Estado da fração (normal, aviso), ver secção 6 |
| `input_boolean.fracao_2_1_consentimento`, `_pedido_acesso` | Autorização do inquilino às leituras do interior; pedido do administrador |

## 3. Energia a 15 minutos

Cadeia por fração: leitura Modbus de potência, integrador para energia, contador de 15 minutos. A integração `modbus` configura-se em YAML; os auxiliares criam-se em Definições, Dispositivos e serviços, Auxiliares.

```yaml
# configuration.yaml: registo de potência ativa do contador de cada fração
modbus:
  - name: quadro_geral
    type: tcp
    host: 192.168.10.20
    port: 502
    sensors:
      - name: Fração 2.1 potência
        device_address: 9
        address: 12
        input_type: input
        data_type: float32
        unit_of_measurement: W
        device_class: power
        state_class: measurement
```

Integrador: auxiliar "Integração (soma de Riemann)" sobre `sensor.fracao_2_1_potencia`, com `method: left` (o valor anterior vale até à leitura seguinte), `unit_time: h` e `unit_prefix: k`.

```yaml
# Auxiliar "Contador de consumo", campos do formulário; repetir com monthly e yearly
name: Fração 2.1 energia 15min
source: sensor.fracao_2_1_energia
cycle: quarter-hourly
```

Se o contador expuser energia acumulada, usar esse registo como origem e dispensar o integrador. O auxiliar `min_max` (tipo `sum`) serve só para a potência instantânea do edifício, `sensor.edificio_potencia`, nunca para somar kWh: o resultado não entra nas estatísticas de energia. No painel de Energia, cada contador de fração entra como dispositivo, a produção como fonte solar e o totalizador como rede.

## 4. Partilha solar

A cada 15 minutos, 10 segundos depois do fecho (`time_pattern` com `minutes: "/15"` e `seconds: 10`), lê-se o atributo `last_period` dos 17 contadores e da produção. A regra é a da plataforma, pela ordem: quota por permilagem, sobra redistribuída pelas frações ainda em consumo, partes comuns, água quente antecipada, venda à rede.

| Cálculo | Onde |
| --- | --- |
| Quota fixa (produção × permilagem) | Auxiliar de modelo, um por fração |
| Cascata com redistribuição | Pequena integração personalizada em `custom_components/partilha_solar` (uma pasta com três ficheiros: manifesto, inicialização e plataforma `sensor`): a redistribuição é um ciclo, que um modelo Jinja não exprime de forma legível |
| Comando da AQS | Auxiliar de modelo `sensor.excedente_instantaneo` (produção menos `sensor.edificio_potencia`), com `device_class: power` e unidade kW, exigidos pelo gatilho abaixo |

```yaml
# Comando da AQS: liga a bomba de calor com 2 kW de excedente durante 5 minutos
triggers:
  - trigger: power.crossed_threshold
    target:
      entity_id: sensor.excedente_instantaneo
    options:
      threshold:
        type: above
        value:
          number: 2
          unit_of_measurement: kW
      for: "00:05:00"
```

A integração publica, por fração, `solar_15min`, `rede_15min` e `sobra_15min`, e para o edifício `comuns_solar_15min`, `aqs_15min` e `venda_15min`; valores do intervalo, não acumulados: os contadores diários e mensais que alimentam vistas e extratos levam `delta_values` ligado. Escreve ainda `/share/egac/partilha-AAAA-MM-DD.csv`, 96 linhas com o coeficiente de cada fração, para a entidade gestora entregar à E-REDES. Se a E-REDES só aceitar coeficientes fixos, o ficheiro leva a permilagem e a cascata fica para informação e para a AQS (ponto em aberto no `HANDOFF.md`).

## 5. Painéis

Três painéis, vistas `sections`, cartões `tile`, `distribution`, `todo-list`, `calendar`, `markdown` e de energia.

| Vista da plataforma | Painel | Conteúdo |
| --- | --- | --- |
| Estado do edifício | `painel-admin`, uma secção por piso | Um `tile` por fração com `binary_sensor.fracao_x_aviso`; `tile` da envolvente |
| Partilha solar | `painel-admin` | `energy-solar-graph`, `energy-devices-graph`, `distribution` com os cinco destinos da produção |
| Fundo do edifício | `painel-admin` | `input_number.fundo_saldo` e `markdown`; a contabilidade fica fora do Home Assistant |
| Alertas | `painel-admin` | `todo-list` da lista "Alertas" |
| Manutenção | `painel-admin` | `calendar` do calendário "Manutenção"; botão que cria item em "Ordens de trabalho" |
| Comunicações | `painel-admin` | Um `input_text` por destino (todos, piso, fração) e script de envio |
| Frações | `painel-admin` | Ocupação (`input_boolean`), estado do consentimento, ligação à área |
| Assistente local, Relatórios | `painel-admin` | `logbook` dos scripts da noite; `markdown` dos contadores mensais e anuais |
| A minha casa, A minha energia, Relatório | `painel-casa`, secção da fração | `tile` por divisão e filtro da VMC, bloco de consentimento, `sensor.fracao_x_solar_dia`, extrato em `markdown` |
| O edifício, Avisos | `painel-casa` e `painel-entrada` | Totais do edifício, `energy-distribution`, saldo do fundo, `markdown` com os `input_text` do destino |

Ecrã da entrada: utilizador não administrador próprio, navegador em modo quiosque, barra lateral oculta no perfil. Ecrãs das casas: um só `painel-casa`, uma secção por fração, visível apenas ao utilizador dessa fração.

```yaml
# painel-casa, uma secção por fração
type: sections
sections:
  - type: grid
    visibility:
      - condition: user
        users:
          - 6b1f3c2e9d8a4f0b9c7e5d3a1b2c4d6e   # utilizador "Fração 2.1"
    cards:
      - type: heading
        heading: Fração 2.1
      - type: tile
        entity: sensor.fracao_2_1_solar_dia
        name: Sol hoje
      - type: tile
        entity: sensor.fracao_2_1_quarto_humidade
```

## 6. Alertas

Os alertas são automações que criam um item na lista "Alertas" e avisam o administrador. O gatilho depende do sensor:

- Humidade: a regra da plataforma é 6 noites seguidas, por isso o gatilho é de hora e não `humidity.crossed_threshold` com `for` de horas, que um reinício ou uma falha de rádio reinicia. Auxiliares: `threshold` na humidade do quarto (75, histerese 3), `history_stats` com as horas desse binário ligado nas últimas 8 horas e um `counter` de noites húmidas. Às 06:00 uma automação incrementa o contador se houve 4 horas ou mais, senão repõe-no a zero; ao chegar a 6 cria o item e avisa.
- Potência (AQS, secção 4): `power.crossed_threshold`, gatilho específico que trata `unavailable` e `unknown` sozinho.
- CO2, filtro e caleira: sem gatilho específico em 2026.11, logo `numeric_state`. Este volta a armar-se quando a entidade passa por `unavailable` ou `unknown` (arranque, falha de rádio) e dispararia sem cruzamento; a condição abaixo rejeita esses casos, perdendo cruzamentos reais que passem por `unavailable`. Compensa: um alerta duplicado é só uma tarefa a mais.

| Alerta | Gatilho |
| --- | --- |
| Humidade alta no quarto | `time` às 06:00, contador de noites húmidas a 6 |
| CO2 alto no quarto | `numeric_state` acima de 1200 durante 30 minutos |
| Filtro da VMC | `numeric_state` abaixo de 15 |
| Água na caleira | `numeric_state` acima do nível de referência |
| Contador sem comunicar | `state` para `unavailable` durante 30 minutos, sem guarda |

```yaml
alias: Alerta, CO2 alto no quarto
mode: queued
triggers:
  - trigger: numeric_state
    entity_id:
      - sensor.fracao_2_1_quarto_co2
      - sensor.fracao_2_2_quarto_co2
    above: 1200
    for:
      minutes: 30
conditions:
  - condition: template
    value_template: >-
      {{ trigger.platform == 'numeric_state'
         and trigger.from_state is not none
         and is_number(trigger.from_state.state) }}
actions:
  - action: todo.add_item
    target:
      entity_id: todo.alertas
    data:
      item: "{{ trigger.to_state.name }} alto"
      description: "Verificar a VMC do quarto e contactar o inquilino."
  - action: notify.mobile_app_administrador
    data:
      message: "{{ trigger.to_state.name }} acima de 1200 ppm há 30 minutos."
```

Uma automação por tipo de alerta, com a lista de entidades, `trigger.to_state.name` no texto e `mode: queued`: dois sensores a cruzar o limiar juntos, ou logo após um reinício, criam os dois itens; em `single` o segundo perdia-se.

`binary_sensor.fracao_2_1_aviso`, o estado da fração no `painel-admin`, é um auxiliar `group` de sensores binários (qualquer ligado) sobre auxiliares `threshold` da humidade (75), CO2 (1200) e filtro (15).

## 7. Consentimento e separação de dados

Utilizadores: um administrador, um não administrador por fração e um para o ecrã da entrada. O `painel-admin` fica marcado "Só administradores"; o `painel-casa` usa a visibilidade por utilizador da secção 5.

Por fração: `input_boolean.fracao_2_1_pedido_acesso`, `input_text.fracao_2_1_consentimento_finalidade`, `input_boolean.fracao_2_1_consentimento` e `input_datetime.fracao_2_1_consentimento_ate`. O script "Pedir acesso" do administrador liga o pedido e escreve a finalidade; ambos aparecem na secção da fração no `painel-casa`, onde só o inquilino liga e desliga o consentimento (ligá-lo desliga o pedido). No `painel-admin`, a secção com as leituras do interior tem a condição de visibilidade `state` sobre o consentimento, e o botão "Consultar leituras" corre um script que chama `logbook.log` sobre essa entidade (o inquilino vê cada consulta num cartão `logbook`) e acrescenta uma linha (data, utilizador, fração, finalidade) a `/share/consentimento/acessos-fracao-2-1.csv` por `shell_command`. O `logbook` vive no `recorder` e apaga-se ao fim de `purge_keep_days` (10 dias por omissão); o CSV é o registo de acessos da passagem de pasta e do relatório de saída, e entra na cópia de segurança (secção 9). Uma automação com `trigger: time` em `input_datetime.fracao_2_1_consentimento_ate` desliga o consentimento e acrescenta o fim do prazo ao mesmo ficheiro.

A visibilidade é só apresentação. O Home Assistant só distingue administradores de não administradores; qualquer utilizador autenticado lê qualquer entidade pelo histórico ou pela API. Entre administrador e inquilinos a separação é real; entre inquilinos não é. Se o contrato promete que as leituras do interior nunca saem da casa, cada fração precisa de uma caixa própria (um Home Assistant pequeno) que guarda as leituras e publica para o servidor do edifício, por MQTT com credenciais e ACL por fração, só o estado (normal, aviso) e, com o consentimento ligado, as leituras pedidas. A lista de material inclui esta opção.

## 8. Assistente local

O Assist corre com reconhecimento e síntese de voz locais (Apps) e agente de conversação local, sem internet. As respostas fixas usam o gatilho `conversation`, determinista, sem modelo de linguagem. O satélite de voz está na área da fração e a resposta encontra a fração por essa área.

```yaml
alias: Assistente, sol de hoje
triggers:
  - trigger: conversation
    command:
      - "quanto sol (recebeu|deu) [a] [minha] casa hoje"
actions:
  - set_conversation_response: >-
      {% set ents = area_entities(area_id(trigger.device_id))
         | select('search', '_solar_dia$') | list %}
      {% if not ents %}Não encontro a fração deste aparelho.
      {% elif not has_value(ents[0]) %}Ainda não tenho a leitura de hoje.
      {% else %}Hoje a sua casa recebeu {{ states(ents[0]) | float(0) | round(1) }} kWh de energia solar.{% endif %}
```

Permissões, como na escada da plataforma: expor ao Assist apenas sensores e contadores (Definições, Assistentes de voz, Expor); nunca válvulas, bombas de calor nem interruptores, que ficam em automações fixas. As tarefas da noite (relatórios mensais, resumo de alertas, textos dos ecrãs) são scripts com gatilho de hora que leem os contadores mensais e escrevem em `/share/relatorios/`; o relatório de cada fração só aparece na secção dessa fração.

## 9. Cópias de segurança e atualizações

Em Definições, Sistema, Cópias de segurança: cópia automática diária às 04:00, depois dos scripts da noite, com base de dados e pasta `share`, retenção global de 14 cópias, encriptação ligada e o kit de emergência impresso junto à documentação do edifício. Segundo destino, disco externo ou partilha de rede, com retenção própria de 60 dias (roda dentada junto ao destino). Uma vez por mês, uma cópia manual sai do edifício; a retenção não apaga cópias manuais. Sem a chave, uma cópia não é um ponto de recuperação.

Recuperar pelo caminho mais estreito: automação, painel ou auxiliar que ficou mal repõe-se só esse objeto; uma entidade, área ou integração apagada exige restaurar a cópia completa, perdendo tudo desde então; uma App avariada restaura-se parcialmente, só essa App.

Atualizações: o Core sai todos os meses. Ler as notas da versão, fazer cópia antes, atualizar primeiro o Core e depois as Apps, fora das janelas 23:45 a 00:15 e 03:00 a 03:30 (fecho do dia e scripts da noite). Sistema operativo: trimestral, mesma regra. Depois de atualizar ou restaurar, confirmar que nenhum contador está `unavailable` e o registo de erros está limpo.

## 10. Lista de material

Preços indicativos, sem IVA, sem cablagem, mão de obra de eletricista, inversor nem contadores da E-REDES. O Home Assistant não tem licenças.

| Item | Quantidade | Unitário (€) | Total (€) |
| --- | --- | --- | --- |
| Servidor do edifício: mini PC x86, 16 GB, SSD 1 TB, Home Assistant OS | 1 | 450 | 450 |
| UPS 600 VA para servidor, switch e gateways | 1 | 120 | 120 |
| Switch PoE 16 portas | 1 | 180 | 180 |
| Contadores de energia Modbus RTU monofásicos (frações e partes comuns) | 17 | 45 | 765 |
| Gateways RS-485 para Modbus TCP | 2 | 70 | 140 |
| Interface Modbus da bomba de calor de AQS | 1 | 150 | 150 |
| Gateway LoRaWAN interior | 1 | 300 | 300 |
| Sensores LoRaWAN da envolvente (nível de água, humidade em juntas) | 23 | 90 | 2.070 |
| Sensores interiores por fração (3 de temperatura e humidade, 1 de CO2) | 16 | 230 | 3.680 |
| Sensor de estado do filtro da VMC | 16 | 60 | 960 |
| Ecrã da casa: tablet 8" com suporte de parede | 16 | 160 | 2.560 |
| Ecrã da entrada: monitor 24" e mini reprodutor | 1 | 420 | 420 |
| Disco externo para cópias de segurança | 1 | 80 | 80 |
| **Total** | | | **11.875** |
| Opcional: caixa por fração para as leituras do interior (secção 7) | 16 | 99 | 1.584 |

Acresce IVA à taxa em vigor.
