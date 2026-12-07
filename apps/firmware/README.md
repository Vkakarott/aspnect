# firmware

Firmware embarcado do espnect: recebe frames do protocolo serial v1 e desenha no OLED.
Um único projeto PlatformIO compila para todas as placas suportadas.

Responsabilidades:
- Receber comandos de desenho vindos do host (Mac).
- Validar e enfileirar frames (`PING`, `CLEAR`, `DRAW`).
- Renderizar o traço no canvas da placa, com loop estável e de baixa latência.
- Mostrar splash/tela de espera enquanto não há desenho.

## Estrutura

- `core/include/`, `core/src/`: código comum a todas as placas.
  - `board.h`: contrato que cada placa implementa (canvas, serial, display, splash, tela de espera).
  - `main.cpp`: `setup()`/`loop()` genéricos.
  - `serial_reader`, `frame_parser`, `command_queue`, `renderer`.
- `devices/<nome>/`: tudo que é específico de uma placa.
  - `board.cpp`: implementação de `board.h` (pinos, construtor U8g2, transporte serial, calibração).
  - `assets/`: bitmaps e recursos visuais da placa, se houver.
  - `README.md`: hardware, pinagem, setup e particularidades.
- `test/host_stream_smoke.py`: teste de stream a partir do host (canvas por argumento).
- `hardware/`, `configs/`: documentação elétrica e parâmetros auxiliares.

## Placas

| Placa | Env | Canvas |
|---|---|---|
| [ESP32-C3 + OLED 0.42"](devices/esp32c3-042/README.md) | `esp32c3_042` | 72x32 |
| [Heltec WiFi LoRa 32 V2](devices/heltec-v2/README.md) | `heltec_v2` | 128x64 |

## Build

```bash
pio run                              # todas as placas
pio run -e esp32c3_042               # uma placa
pio run -e heltec_v2 -t upload       # gravar
pio device monitor -b 115200
```

O canvas é definido pela placa (`boardCanvas()`) e precisa coincidir com o perfil usado no camera-control (`--device <nome>`).

## Adicionar uma placa

Ver "Como adicionar um dispositivo" no `README.md` da raiz.

Referência operacional:
- `docs/runbooks/esp32-c3-arduino-setup.md`
- `docs/runbooks/esp32-stream-validation.md`
