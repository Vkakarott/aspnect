# firmware

Firmware das placas do espnect: recebe frames do [protocolo serial v1](../../packages/gesture-contract/serial-protocol-v1.md) e desenha o traço no OLED.
É um único projeto PlatformIO, com um env por placa.

## Placas

| Placa | Env | Canvas |
|---|---|---|
| [ESP32-C3 + OLED 0.42"](devices/esp32c3-042/README.md) | `esp32c3_042` | 72x32 |
| [Heltec WiFi LoRa 32 V2](devices/heltec-v2/README.md) | `heltec_v2` | 128x64 |

## Build e gravação

No diretório `apps/firmware`:

```bash
pio run                            # compila todas as placas
pio run -e esp32c3_042             # compila uma placa
pio run -e heltec_v2 -t upload     # grava uma placa
pio device monitor -b 115200       # abre o monitor serial
```

O canvas vem da placa (`boardCanvas()`) e precisa ser o mesmo do perfil usado no camera-control (`--device <placa>`).
Setup completo e problemas comuns: [`docs/runbooks/firmware-setup.md`](../../docs/runbooks/firmware-setup.md).

## Estrutura

```text
platformio.ini         um [env] comum + um [env:<placa>] por placa
core/                  código comum a todas as placas
  include/board.h      contrato que cada placa implementa
  src/main.cpp         setup() e loop() genéricos
  src/serial_reader    junta bytes até formar uma linha
  src/frame_parser     valida a linha (formato, CRC, canvas)
  src/command_queue    fila curta, descarta o frame mais antigo
  src/renderer         desenha e liga os pontos do traço
devices/<placa>/       tudo que é específico de uma placa
  board.cpp            pinos, display, serial, canvas, splash, tela de espera
  assets/              bitmaps da placa, se houver
  README.md            hardware, pinos e particularidades
test/
  host_stream_smoke.py teste de stream a partir do host
hardware/, configs/    reservados (vazios)
```

## Comportamento da tela
1. No boot, a placa mostra o splash (`boardShowSplash`).
2. Enquanto não há desenho, `boardTickIdle` pode animar a tela de espera.
3. O primeiro `DRAW` limpa a tela e começa o traço; a tela de espera para.
4. Um `CLEAR` limpa o desenho e volta para a tela de espera.

## Flags de diagnóstico
Em `core/src/main.cpp`, desligadas por padrão:
- `ENABLE_SERIAL_DEBUG`: escreve na serial cada frame recebido, rejeitado ou executado. Disputa a porta com o stream; use só para diagnóstico.
- `ENABLE_RX_VISUAL_DIAG`: pisca os pixels (0,0) e (1,0) do canvas a cada linha recebida. Apaga esses pixels do desenho.

## Adicionar uma placa
Veja "Como adicionar uma placa" no [README da raiz](../../README.md#como-adicionar-uma-placa).

## Teste de stream
[`docs/runbooks/esp32-stream-validation.md`](../../docs/runbooks/esp32-stream-validation.md) descreve o teste de 10 minutos com `test/host_stream_smoke.py`.
