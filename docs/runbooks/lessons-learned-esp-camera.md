# Lições aprendidas: câmera + placa OLED

Objetivo: registrar o que aprendemos na integração de ponta a ponta e o ganho real de cada correção.
Os itens 1 a 5 vêm do MVP no ESP32-C3; o item 6, da entrada da Heltec WiFi LoRa 32 V2.

## Resultado
- O fluxo câmera → serial → placa → OLED funciona e cumpriu o propósito.
- Ainda há perda pontual de frames e pequenos atrasos em picos, mas o comportamento é previsível e utilizável.
- A Heltec WiFi LoRa 32 V2 reaproveitou esse aprendizado, respeitando as diferenças de hardware entre ESP32-C3, ESP32 clássico e Heltec V3.

## O que cada correção trouxe

### 1) Ambiente Python e MediaPipe
Problema:
- Ambiente inconsistente (venv não ativo, versões divergentes e APIs diferentes do MediaPipe).

Correção:
- Padronização para Python `3.11.x`.
- Uso de MediaPipe via Tasks API com arquivo `hand_landmarker.task`.

Ganho:
- Inicialização estável do tracking.
- Menos erro de import/runtime no início da sessão.

### 2) Contrato serial e parser
Problema:
- Ambiguidade entre modelos de comando (`DOWN/MOVE/UP` vs `DRAW`).

Correção:
- Congelamento do protocolo v1 em `PING/CLEAR/DRAW` com CRC XOR.
- Parser robusto no ESP com descarte de frame inválido sem travar loop.

Ganho:
- Host e firmware passaram a falar exatamente o mesmo protocolo.
- Erros de frame deixaram de derrubar renderização.

### 3) Backend serial USB no ESP32-C3
Problema:
- Diferenças de backend (`Serial`, `Serial0`, `USBSerial`) e flags USB causaram falhas de build e/ou ausência de comunicação visível.

Correção:
- Ajuste de build flags no PlatformIO para o modo USB usado no projeto.
- Alias serial explícito no firmware conforme backend ativo.

Ganho:
- Build voltou a ficar reproduzível.
- Canal serial ficou funcional para testes contínuos.

Aplicação na Heltec V2:
- Como a placa usa `CP2102`, ela usa `Serial` e não tem a lógica de USB nativo do ESP32-C3 (que ficou só em `devices/esp32c3-042/board.cpp`).

### 4) Vazão para reduzir timeouts
Problema:
- Escritas repetidas e taxa alta saturavam serial (`Serial write timeout`), criando backlog e sensação de travamento.

Correção:
- Redução de taxa de envio no host (`max_draw_fps`).
- Deadzone espacial (`min_oled_step_px`) para cortar pontos redundantes.
- Envio de 1 ponto por frame de desenho, com conexão dos traços no firmware.
- Fila curta no ESP com política de descarte do mais antigo.

Ganho:
- Menos timeout em sequência.
- Latência percebida mais estável.
- Sistema prefere estado mais atual em vez de atrasar acumulando backlog.

### 5) Observabilidade para debug
Problema:
- Dúvida recorrente se havia recepção no ESP ou se o problema era só mapeamento/render.

Correção:
- Diagnóstico visual no OLED para indicar linha recebida e frame válido parseado.
- Ajuste para reduzir logs seriais excessivos no caminho crítico.

Ganho:
- Debug mais rápido para separar problema de transporte, parser e desenho.
- Menor interferência de I/O de log na performance.

Depois:
- O diagnóstico visual ficou desligado por padrão (`ENABLE_RX_VISUAL_DIAG`), porque piscava e apagava dois pixels do desenho a cada linha recebida.

### 6) Uma placa nova sem duplicar o projeto
Problema:
- A Heltec começou numa branch própria que trocava valores fixos do ESP32-C3 (canvas, pinos, serial) inclusive no código comum, e as duas versões passaram a divergir.

Correção:
- Firmware separado em `core/` (comum) e `devices/<placa>/` (específico), com um env PlatformIO por placa.
- Canvas definido por perfil de placa, no firmware e no camera-control (`--device`).

Ganho:
- Uma correção no código comum vale para todas as placas, e `pio run` compila todas de uma vez.
- Detalhes: [`docs/estrategia-branches.md`](../estrategia-branches.md).

## Compromissos aceitos no MVP
- Perda controlada de alguns frames para manter responsividade.
- Limite de FPS e deadzone reduzem granularidade, mas melhoram estabilidade.
- Transporte USB priorizado para debug e validação rápida (Wi-Fi fica como evolução).

## Riscos remanescentes
- Instabilidade de porta serial no macOS (`/dev/cu.*` vs `/dev/tty.*`) ainda pode ocorrer entre sessões.
- Sensibilidade a iluminação/ruído de câmera ainda impacta jitter.
- Configuração de backend USB no ESP pode variar entre versões de core/framework.
- A `Heltec WiFi LoRa 32 V2` não deve ser tratada como equivalente à `V3`, porque a própria Heltec informa mudança de MCU entre elas.

## Próximos passos recomendados
1. Consolidar teste de soak de 10 minutos como critério de release local.
2. Registrar baseline de parâmetros (FPS, deadzone, fila) por hardware.
3. Adicionar telemetria leve de throughput (frames enviados/aplicados/dropped).
