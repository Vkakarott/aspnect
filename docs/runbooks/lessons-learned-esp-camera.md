# Lessons Learned: ESP32-C3 OLED + Camera

Objetivo: registrar o que aprendemos na integração fim-a-fim e o ganho real de cada bugfix.

## Resultado final
- O fluxo câmera -> serial -> ESP -> OLED funcionou e cumpriu o propósito.
- Ainda existe perda pontual de frames e pequenos delays em picos, mas o comportamento ficou previsível e utilizável.
- A extensão para `Heltec WiFi LoRa 32 V2` reaproveita esse aprendizado, mas precisa respeitar as diferenças de hardware entre `ESP32-C3`, `ESP32` clássico e `Heltec V3`.

## O que os bugfixes trouxeram

### 1) Fix de ambiente Python/MediaPipe
Problema:
- Ambiente inconsistente (venv não ativo, versões divergentes e APIs diferentes do MediaPipe).

Correção:
- Padronização para Python `3.11.x`.
- Uso de MediaPipe via Tasks API com arquivo `hand_landmarker.task`.

Ganho:
- Inicialização estável do tracking.
- Menos erro de import/runtime no início da sessão.

### 2) Fix de contrato serial e parser
Problema:
- Ambiguidade entre modelos de comando (`DOWN/MOVE/UP` vs `DRAW`).

Correção:
- Congelamento do protocolo v1 em `PING/CLEAR/DRAW` com CRC XOR.
- Parser robusto no ESP com descarte de frame inválido sem travar loop.

Ganho:
- Host e firmware passaram a falar exatamente o mesmo protocolo.
- Erros de frame deixaram de derrubar renderização.

### 3) Fix de backend serial USB no ESP32-C3
Problema:
- Diferenças de backend (`Serial`, `Serial0`, `USBSerial`) e flags USB causaram falhas de build e/ou ausência de comunicação visível.

Correção:
- Ajuste de build flags no PlatformIO para o modo USB usado no projeto.
- Alias serial explícito no firmware conforme backend ativo.

Ganho:
- Build voltou a ficar reproduzível.
- Canal serial ficou funcional para testes contínuos.

Aplicação na Heltec V2:
- Como a placa usa `CP2102`, o caminho mais seguro para esta extensão é manter `Serial` e evitar a lógica de USB nativo herdada do `ESP32-C3`.

### 4) Fix de throughput para reduzir timeout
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

### 5) Fix de observabilidade para debug
Problema:
- Dúvida recorrente se havia recepção no ESP ou se o problema era só mapeamento/render.

Correção:
- Diagnóstico visual no OLED para indicar linha recebida e frame válido parseado.
- Ajuste para reduzir logs seriais excessivos no caminho crítico.

Ganho:
- Debug mais rápido para separar problema de transporte vs parser vs render.
- Menor interferência de I/O de log na performance.

## Trade-offs aceitos no MVP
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
