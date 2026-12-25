# PoliLiving: guia de instalação em Home Assistant

3 de dezembro de 2026; secções 1, 2, 5, 6, 7, 8 e 10 revistas a 6 de dezembro de 2026 para o novo modelo de proteção de dados (decisão do cliente). Versão de referência: Home Assistant 2026.11 em Home Assistant OS; tudo o que aqui se descreve existe desde 2026.10. Em versões anteriores, "Ferramentas" chamava-se "Ferramentas de programador" (até 2026.8) e as "Apps" "add-ons" (até 2026.2).

Este guia liga cada vista da plataforma simulada (`docs/plataforma.html`) a uma configuração real para o edifício de Pombal: 16 frações, quatro por piso, pisos 0 a 3, dois T1 e dois T2 no piso tipo e três T1 e um T2 no piso 0, cerca de 38 kWp na cobertura.

## 1. Arquitetura

Um servidor no edifício corre o Home Assistant OS. As leituras do interior de cada casa chegam a este servidor ao abrigo da cláusula de dados do contrato de arrendamento (secção 7). Para fora saem só os totais de energia para a repartição e os alertas. Tempo em Pombal pela integração `open_meteo`; agenda e plano de manutenção em `local_calendar`; alertas e ordens de trabalho em `local_todo`.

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
| T1 | 9 | 65 m² | 54,44 ‰ |
| T2 | 7 | 87 m² | 72,86 ‰ |
| Piso 0 | 4 | 282 m² | 236,18 ‰ |
| Piso 1, 2 ou 3 | 4 | 304 m² | 254,61 ‰ |

Até existir a constituição da propriedade horizontal, a permilagem é a proporção da área útil.

Nomes, com a fração 2.1 como exemplo; produção, partes comuns e AQS seguem o padrão (`sensor.pv_energia_15min`, `sensor.comuns_energia_15min`, `sensor.aqs_energia_15min`).

| Entidade | Função |
| --- | --- |
| `sensor.fracao_2_1_potencia` | Potência lida ao contador Modbus, em W |
| `sensor.fracao_2_1_energia` | Energia acumulada pelo integrador, em kWh |
| `sensor.fracao_2_1_energia_15min`, `_mes`, `_ano` | Contadores de 15 minutos, mensal e anual |
| `sensor.fracao_2_1_solar_15min`, `_rede_15min`, `_sobra_15min`, `_solar_dia` | Resultado da partilha |
| `binary_sensor.fracao_2_1_aviso` | Estado da fração (normal, aviso), ver secção 6 |
| `sensor.fracao_2_1_temperatura_media`, `_humidade_media` | Médias da casa (auxiliar `min_max`, tipo média, sobre as divisões): as leituras do interior que a administração vê sempre |
| `input_boolean.fracao_2_1_alerta`, `input_boolean.fracao_2_1_pedido` | Alerta aberto (ligado ao criar o item em "Alertas", desligado quando a fração deixa de ter alertas abertos) e pedido de manutenção (ordem de trabalho aberta), ver secções 6 e 7 |
| `binary_sensor.fracao_2_1_base` | Base para abrir o detalhe do interior: alerta ou pedido ligado, ver secção 7 |
| `input_datetime.fracao_2_1_base_ate`, `input_boolean.fracao_2_1_detalhe` | Fim do prazo de acesso ao detalhe; detalhe aberto durante uma sessão curta depois de uma consulta com motivo |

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

Um painel do Home Assistant para a administração, `painel-admin`, com vistas `sections` e cartões `tile`, `distribution`, `todo-list`, `calendar`, `markdown` e de energia. Os ecrãs das casas e o da entrada não são painéis do Home Assistant: são uma página fixa que lê o Mosquitto (secção 7).

| Vista da plataforma | Painel | Conteúdo |
| --- | --- | --- |
| Estado do edifício | `painel-admin`, uma secção por piso | Um `tile` por fração com `binary_sensor.fracao_x_aviso`; `tile` da envolvente |
| Partilha solar | `painel-admin` | `energy-solar-graph`, `energy-devices-graph`, `distribution` com os cinco destinos da produção |
| Fundo do edifício | `painel-admin` | `input_number.fundo_saldo` e `markdown`; a contabilidade fica fora do Home Assistant |
| Alertas | `painel-admin` | `todo-list` da lista "Alertas"; resolver um item desliga a base da fração quando ela fica sem alertas abertos (secção 6) |
| Manutenção | `painel-admin` | `calendar` do calendário "Manutenção"; botão que cria item em "Ordens de trabalho" |
| Comunicações | `painel-admin` | Um `input_text` por destino (todos, piso, fração) e script de envio |
| Frações | `painel-admin` | Ocupação (`input_boolean`), base de consulta (`binary_sensor.fracao_x_base`), ligação à área |
| Assistente local, Relatórios | `painel-admin` | `logbook` dos scripts da noite; `markdown` dos contadores mensais e anuais |
| A minha casa, A minha energia, Relatório | Página do ecrã da casa, fora do Home Assistant | Leituras por divisão e filtro da VMC de `fracao/2_1/leituras`, regra do contrato e registo de acessos de `fracao/2_1/acessos/#`, cópia dos dados de `fracao/2_1/copia`, solar do dia, extrato e relatório de `fracao/2_1/relatorio` |
| O edifício, Avisos | Página do ecrã da casa e do ecrã da entrada | Totais do edifício, saldo do fundo e avisos comuns de `edificio/#`; avisos de uma fração em `fracao/2_1/avisos` |

Ecrãs das casas e da entrada: página fixa instalada no próprio tablet, navegador em modo quiosque, sem conta no Home Assistant. Uma conta não administradora não separa frações, mesmo com a secção visível só a esse utilizador: lê qualquer entidade pelo histórico ou pela API. A ligação, o tópico de cada ecrã e a rede estão na secção 7.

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
  - action: input_boolean.turn_on
    target:
      entity_id: >-
        input_boolean.fracao_{{ trigger.entity_id.split('_')[1] }}_{{ trigger.entity_id.split('_')[2] }}_alerta
```

Uma automação por tipo de alerta, com a lista de entidades, `trigger.to_state.name` no texto e `mode: queued`: dois sensores a cruzar o limiar juntos, ou logo após um reinício, criam os dois itens; em `single` o segundo perdia-se.

`binary_sensor.fracao_2_1_aviso`, o estado da fração no `painel-admin`, é um auxiliar `group` de sensores binários (qualquer ligado) sobre auxiliares `threshold` da humidade (75), CO2 (1200) e filtro (15). Segue o valor do momento: liga e desliga com a leitura, por isso não serve de base para abrir o detalhe do interior.

A base é o alerta aberto. Cada automação de alerta de uma fração liga `input_boolean.fracao_x_alerta` no mesmo passo em que cria o item, como no exemplo acima; o nome de cada sensor de uma fração começa por "Fração 2.1", para o item o levar. O auxiliar fica ligado enquanto houver um item aberto dessa fração na lista "Alertas", resolva-se o item pelo cartão `todo-list` ou por um script:

```yaml
alias: Base de consulta, alertas resolvidos
mode: queued
triggers:
  - trigger: state
    entity_id: todo.alertas
actions:
  - action: todo.get_items
    target:
      entity_id: todo.alertas
    data:
      status: needs_action
    response_variable: abertos
  - repeat:
      for_each: >-
        {{ states.input_boolean | selectattr('state', 'eq', 'on')
           | map(attribute='entity_id') | select('match', 'input_boolean.fracao_')
           | select('search', '_alerta$') | list }}
      sequence:
        - variables:
            fr: "{{ repeat.item.split('_')[2] ~ '.' ~ repeat.item.split('_')[3] }}"
        - if:
            - condition: template
              value_template: >-
                {{ abertos['todo.alertas']['items'] | map(attribute='summary')
                   | select('contains', 'Fração ' ~ fr) | list | count == 0 }}
          then:
            - action: input_boolean.turn_off
              target:
                entity_id: "{{ repeat.item }}"
```

O estado de `todo.alertas` é o número de itens por fazer, por isso muda quando um item é resolvido.

## 7. Proteção de dados e separação entre frações

Modelo decidido pelo cliente a 6 de dezembro de 2026. Substitui o da versão de 3 de dezembro, em que a administração só via as leituras do interior com o consentimento do inquilino, ligado e desligado por ele no ecrã.

As leituras do interior de cada casa (temperatura, humidade e CO2 por divisão, fuga de água, filtro da VMC, energia da fração) vêm para este servidor ao abrigo de uma cláusula do contrato de arrendamento, com um anexo de informação sobre dados pessoais. A finalidade é fechada: manutenção e segurança do edifício (humidade e condensação, ventilação, fugas de água, filtro da VMC, avarias de sensores, energia e repartição solar). Nunca servem para controlar ocupação, presença ou hábitos; não há sensores de movimento. O prazo de conservação fica definido no contrato: acertar por ele o `purge_keep_days` do `recorder` e a limpeza do registo de acessos.

| Quem | Vê | Onde |
| --- | --- | --- |
| Administração | Estados, alertas e médias de cada fração; o detalhe de uma fração só com base (alerta ativo ou pedido de manutenção nessa fração), motivo escrito e dentro do prazo | `painel-admin`, contas nominativas com dois fatores |
| Inquilino | Tudo da sua casa, o registo de acessos e a cópia dos seus dados | Ecrã da casa, que lê só o tópico da sua fração |
| Outra fração | Nada | ACL do Mosquitto e rede dos ecrãs |

O filtro da VMC conta como estado de equipamento: a vida restante, em percentagem, serve o plano de manutenção e a administração vê-a sempre, como na plataforma. A energia de cada fração a cada 15 minutos serve a repartição solar e também se vê sempre (ponto a confirmar com o jurídico, ver `HANDOFF.md`). O detalhe que depende de base é o das divisões: temperatura, humidade e CO2 por divisão e o histórico da fuga de água.

### Separação entre inquilinos

Os ecrãs não têm conta no Home Assistant. Cada ecrã é uma página fixa que liga à App do Mosquitto por MQTT sobre WebSocket (porta 1884, ou 8884 com TLS) e só lê o tópico da sua fração e os dados comuns do edifício.

1. Na App do Mosquitto, um utilizador por fração com o nome do tópico (`2_1`, `2_2`, ...) e um para o ecrã da entrada (`entrada`), cada um com palavra-passe própria, guardada só no seu tablet. Trocar a palavra-passe quando muda o inquilino.
2. ACL ligada pela pasta de personalização da App (opção `customize`, pasta `/share/mosquitto/`). O padrão `%u` é o utilizador MQTT: o ecrã da 2.1 lê `fracao/2_1/#` e nada de outra fração. A única escrita de um ecrã é o pedido de cópia dos dados.

```
# /share/mosquitto/acl.conf
acl_file /share/mosquitto/accesscontrollist
```

```
# /share/mosquitto/accesscontrollist
# Ecrãs: cada um lê só a sua fração e os dados comuns do edifício
pattern read fracao/%u/#
pattern read edificio/#
pattern write fracao/%u/pedidos
# Home Assistant: publica os valores de cada fração e os dados comuns
user homeassistant
topic readwrite #
```

   O utilizador com que o Home Assistant liga ao broker, e o do servidor LoRaWAN (com escrita só nos seus tópicos), têm de constar do ficheiro: com uma ACL ativa, um utilizador sem linhas não lê nem escreve nada. Confirmar o nome do utilizador interno na documentação da App da versão instalada.
3. O Home Assistant publica os valores de cada fração no seu tópico, como mensagens retidas, para o ecrã os ter logo ao ligar. Uma automação por fração, ou uma só com a lista das frações:

```yaml
alias: Ecrã da casa, fração 2.1
mode: queued
triggers:
  - trigger: state
    entity_id:
      - sensor.fracao_2_1_quarto_humidade
      - sensor.fracao_2_1_quarto_co2
      - sensor.fracao_2_1_solar_dia
  - trigger: time_pattern
    minutes: "/15"
actions:
  - action: mqtt.publish
    data:
      topic: fracao/2_1/leituras
      retain: true
      payload: >-
        {{ {'quarto_humidade': states('sensor.fracao_2_1_quarto_humidade'),
            'quarto_co2': states('sensor.fracao_2_1_quarto_co2'),
            'solar_dia': states('sensor.fracao_2_1_solar_dia'),
            'hora': now().isoformat()} | to_json }}
```

   Os dados comuns (produção, saldo do fundo, tempo em Pombal pela integração `open_meteo`, comunicações para todo o edifício) vão para `edificio/...`; uma comunicação para um piso publica-se no tópico de cada fração desse piso.
4. Rede: os ecrãs ficam numa VLAN própria, e a firewall só deixa essa VLAN chegar à porta WebSocket do Mosquitto no servidor: nem ao Home Assistant, nem à internet, nem a outro ecrã. Ligar o isolamento entre clientes nessa rede (no ponto de acesso ou no switch) e, com TLS, instalar o certificado do servidor nos tablets.
5. Pedido de cópia: o ecrã publica em `fracao/2_1/pedidos`; uma automação com gatilho `mqtt` no tópico `fracao/+/pedidos` regista o pedido numa lista própria, "Pedidos de dados", que nunca liga `input_boolean.fracao_x_pedido` nem dá base para abrir o detalhe. A mesma automação corre o script de cópia, que junta o histórico das entidades dessa fração guardado no `recorder` e as linhas dessa fração no ficheiro de registo de acessos e publica o resultado em `fracao/2_1/copia`, sem retenção; o ecrã, que espera a resposta, oferece-a para transferir. A cópia não passa pela administração. O script de cópia escreve-se e testa-se na instalação; a plataforma simulada gera a cópia logo, com o que o ecrã já recebe.
6. Saída e entrada de inquilino: antes de entregar o tablet ao inquilino seguinte, arquivar as linhas da fração no ficheiro de registo (entram no relatório de saída e ficam fora da vista do novo inquilino), publicar uma mensagem vazia retida em cada tópico retido da fração (`fracao/2_1/leituras`, `fracao/2_1/avisos` e cada `fracao/2_1/acessos/<data>` do inquilino que sai, com as datas tiradas do ficheiro de registo), trocar a palavra-passe da fração e limpar os dados do navegador do tablet. Confirmar com um cliente MQTT, ligado com a conta nova da fração e subscrito a `fracao/2_1/#`, que não chega nenhuma mensagem do inquilino anterior. Na entrada, desligar `input_boolean.fracao_2_1_alerta` e `input_boolean.fracao_2_1_pedido`: alertas e pedidos anteriores à entrada não abrem o detalhe da casa nova, e um alerta ou uma ordem de trabalho novos voltam a ligá-los.
7. Telemóvel: o ecrã da casa no telemóvel do inquilino fica para uma fase seguinte. Terá de chegar só ao tópico da fração, com a mesma conta MQTT da fração por um acesso remoto seguro ao Mosquitto, sem conta no Home Assistant e sem abrir a VLAN dos ecrãs.

### Administração

Contas nominativas, uma por pessoa e nunca partilhadas, com autenticação de dois fatores (TOTP, ativada no perfil de cada utilizador). O `painel-admin` fica marcado "Só administradores" e mostra por fração o estado (`binary_sensor.fracao_x_aviso`), os alertas e as médias da casa.

A base de consulta de cada fração é o auxiliar de modelo `binary_sensor.fracao_2_1_base`, ligado com `input_boolean.fracao_2_1_alerta` ou `input_boolean.fracao_2_1_pedido` ligados. O alerta liga-se ao criar o item em "Alertas" e desliga-se quando a fração fica sem alertas abertos (secção 6); o pedido liga-se ao registar uma ordem de trabalho da fração e desliga-se quando ela fecha. Nenhum dos dois segue o valor do momento de um sensor, e os pedidos de cópia de dados não os ligam. Quando a base passa de desligada a ligada (gatilho `state` com `from: "off"` e `to: "on"`, que ignora o arranque), uma automação escreve em `input_datetime.fracao_2_1_base_ate` o fim do prazo de acesso, contado desse momento pelo prazo do contrato; enquanto a base ficar ligada o prazo não se reescreve. Quando a base desliga, ou o prazo acaba, outra automação desliga `input_boolean.fracao_2_1_detalhe`.

O detalhe abre só por uma sessão curta, para cada abertura voltar a pedir motivo e a ficar registada. `input_boolean.fracao_2_1_detalhe` cria-se em YAML com `initial: false`, para fechar depois de um reinício, e uma automação desliga-o 30 minutos depois de ligar:

```yaml
alias: Detalhe do interior, fim da sessão
mode: parallel
triggers:
  - trigger: state
    entity_id:
      - input_boolean.fracao_2_1_detalhe
      - input_boolean.fracao_2_2_detalhe
    to: "on"
    for:
      minutes: 30
actions:
  - action: input_boolean.turn_off
    target:
      entity_id: "{{ trigger.entity_id }}"
```

Durante esses 30 minutos outra conta de administração que abra o painel vê a mesma secção sem linha nova; se o cliente quiser fechar também isso, encurta-se a sessão.

O detalhe por divisão fica numa secção com condição de visibilidade `state` sobre `input_boolean.fracao_2_1_detalhe`. Só o script "Consultar leituras" o liga, e só com base ligada, dentro do prazo e com um motivo escrito. Cada consulta regista-se em três sítios: no diário (`logbook.log`), numa linha do ficheiro de registo de acessos pela integração File (`notify.send_message`; a pasta `/share/acessos/` tem de estar em `allowlist_external_dirs`) e no tópico da fração, que o ecrã da casa mostra.

```yaml
alias: Consultar leituras
fields:
  fracao:
    name: Fração, por exemplo 2_1
    required: true
    selector:
      text:
  motivo:
    name: Motivo da consulta
    required: true
    selector:
      text:
        multiline: true
sequence:
  - condition: template
    value_template: >-
      {{ is_state('binary_sensor.fracao_' ~ fracao ~ '_base', 'on')
         and now().timestamp() < state_attr('input_datetime.fracao_' ~ fracao ~ '_base_ate', 'timestamp') | float(0)
         and motivo | trim | length >= 10 }}
  - action: logbook.log
    data:
      name: "Fração {{ fracao }}"
      message: "consulta das leituras do interior. Motivo: {{ motivo }}"
      entity_id: "binary_sensor.fracao_{{ fracao }}_base"
  - action: notify.send_message
    target:
      entity_id: notify.registo_de_acessos
    data:
      message: >-
        {{ now().isoformat() }};{{ fracao }};{{ context.user_id }};"{{ motivo | replace('"', '""') }}"
  - action: mqtt.publish
    data:
      topic: "fracao/{{ fracao }}/acessos/{{ now().strftime('%Y%m%dT%H%M%S') }}"
      retain: true
      payload: >-
        {{ {'quando': now().isoformat(), 'quem': 'Administrador do edifício', 'motivo': motivo} | to_json }}
  - action: input_boolean.turn_on
    target:
      entity_id: "input_boolean.fracao_{{ fracao }}_detalhe"
```

O `context.user_id` guarda quem correu o script; confirmar na versão instalada que chega preenchido quando o script corre a partir do painel, e, se não chegar, juntar ao script um campo com o nome de quem consulta.

O ficheiro de registo de acessos é o registo durável: entra na cópia de segurança (secção 9), no relatório de saída e na cópia pedida pelo inquilino. O diário vive no `recorder` e apaga-se ao fim de `purge_keep_days`. As mensagens retidas em `fracao/2_1/acessos/` apagam-se com uma mensagem vazia retida no mesmo tópico: na saída do inquilino (ponto 6 acima) ou no fim do prazo de conservação, o que vier primeiro.

A visibilidade é só apresentação: um administrador do Home Assistant consegue ler qualquer entidade pelo histórico ou pela API. Para a administração, a regra do detalhe é de procedimento e prova-se pelo registo: contas nominativas, dois fatores, o detalhe só pelo script de consulta, e o diário e o ficheiro de registo a mostrar cada consulta com o seu motivo. Rever o registo contra os alertas e os pedidos, por exemplo uma vez por mês. A frase "cada consulta fica registada", que a plataforma e a landing mostram, vale assim para as consultas pela plataforma; para as contas de administração do Home Assistant a garantia é de procedimento e auditoria, e o anexo do contrato deve dizê-lo (decisão do cliente, ver `HANDOFF.md`). Entre inquilinos a separação é técnica: nenhum ecrã tem conta no Home Assistant e cada um só lê o seu tópico.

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

Permissões, como na escada da plataforma: expor ao Assist apenas sensores e contadores do edifício (Definições, Assistentes de voz, Expor); nunca válvulas, bombas de calor nem interruptores, que ficam em automações fixas, e nunca entidades de frações: um satélite responde sobre qualquer entidade exposta. As respostas sobre uma casa usam só o gatilho `conversation` com a área do satélite, como no exemplo. As tarefas da noite que procuram a causa provável de um alerta só leem as leituras do interior das frações com `binary_sensor.fracao_x_base` ligado, dizem esse motivo no texto e registam a leitura como uma consulta (secção 7). As tarefas da noite (relatórios mensais, resumo de alertas, textos dos ecrãs) são scripts com gatilho de hora que leem os contadores mensais e escrevem em `/share/relatorios/`. Os textos e relatórios para o próprio inquilino usam contadores, médias e alertas da fração, não as leituras por divisão, e são entregues só a essa fração, no seu tópico (`fracao/2_1/relatorio`); é a exceção à regra do alerta ou pedido, que fica para o que serve a administração (a confirmar com o cliente, ver `HANDOFF.md`).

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
| Switch PoE 16 portas, gerível (VLAN dos ecrãs, secção 7) | 1 | 180 | 180 |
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

A caixa por fração da versão de 3 de dezembro (16 a 99 €, opcional) deixou de ser precisa: a separação entre frações faz-se no Mosquitto e na rede dos ecrãs (secção 7). Confirmar o preço do switch gerível e, se os ecrãs ligarem por Wi-Fi, do ponto de acesso com a rede dos ecrãs numa VLAN própria (não incluído).

Acresce IVA à taxa em vigor.
