# espnect

**Desenhe no ar e veja o traço aparecer num display OLED.**
A câmera do Mac rastreia sua mão, o movimento do dedo indicador vira comandos de desenho e uma placa ESP32 desenha em tempo real.

`ESP32-C3` `ESP32` · `C++ / Arduino / PlatformIO` · `Python 3.11` · `OpenCV + MediaPipe` · `Protocolo serial v1`

---

## Como funciona

```mermaid
flowchart LR
    CAM["Câmera do Mac"] --> HOST["camera-control<br/>rastreia a mão e reconhece gestos"]
    HOST -->|"USB serial<br/>PING · DRAW · CLEAR"| CORE["firmware/core<br/>leitura · validação · fila · desenho"]
    CORE --> BOARD["firmware/devices/&lt;placa&gt;<br/>pinos · display · canvas"]
    BOARD --> OLED["Display OLED"]
```

1. **camera-control** (Python) captura a câmera, detecta a mão com MediaPipe e converte a ponta do indicador para coordenadas do canvas da placa.
2. **Protocolo serial v1** leva os pontos em linhas de texto com checksum (`DRAW|17|10,3;11,4|..`).
3. **firmware** (C++) valida cada linha, enfileira e desenha o traço no OLED. O núcleo é comum; o que muda de uma placa para outra fica na pasta dela.

Gestos: indicador esticado desenha, pinça (polegar + indicador) apaga.

## Dispositivos suportados

| Dispositivo | Pasta | Env PlatformIO | `--device` | MCU | Display | Canvas | Serial |
|---|---|---|---|---|---|---|---|
| ESP32-C3 + OLED 0.42" | [`devices/esp32c3-042`](apps/firmware/devices/esp32c3-042/README.md) | `esp32c3_042` | `esp32c3-042` | ESP32-C3 | SSD1306, janela visível ~72x40 | 72x32 | USB nativo |
| Heltec WiFi LoRa 32 V2 | [`devices/heltec-v2`](apps/firmware/devices/heltec-v2/README.md) | `heltec_v2` | `heltec-v2` | ESP32 | SSD1306 0.96" 128x64 | 128x64 | CP2102 |

As duas placas estão validadas. O canvas de cada uma está em [`device-profiles.md`](packages/gesture-contract/device-profiles.md).

## Quick start

Pré-requisitos: [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/index.html) (`pio`), Python 3.11 e uma webcam.

### 1. Preparar o camera-control (uma vez)

```bash
cd apps/camera-control
python3.11 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
```

O modelo `assets/models/hand_landmarker.task` já vem no repositório.

### 2. Gravar o firmware e desenhar

**ESP32-C3 + OLED 0.42"**

```bash
cd apps/firmware
pio run -e esp32c3_042 -t upload

cd ../camera-control
PYTHONPATH=src .venv/bin/python -m camera_control --device esp32c3-042 --serial-port /dev/cu.usbmodem101
```

**Heltec WiFi LoRa 32 V2**

```bash
cd apps/firmware
pio run -e heltec_v2 -t upload

cd ../camera-control
PYTHONPATH=src .venv/bin/python -m camera_control --device heltec-v2 --serial-port /dev/cu.usbserial-XXXX
```

Use `pio device list` para descobrir a porta. O `--device` precisa ser a mesma placa gravada no firmware: é ele que define o tamanho do canvas. Sem `--serial-port`, o app abre só a visualização da câmera.

### Testes e builds

A partir da raiz do repositório:

```bash
(cd apps/firmware && pio run)                                          # compila todas as placas
(cd apps/camera-control && PYTHONPATH=src .venv/bin/python -m pytest -q)
```

## Estrutura do repositório

```text
apps/
  camera-control/          app Python: câmera, gestos e envio serial
    configs/default.yaml   parâmetros de câmera, tracking, gestos e overlay
    configs/devices/       um perfil (canvas) por placa
  firmware/                projeto PlatformIO, um env por placa
    core/                  código comum: serial, parser, fila, renderer, loop
    devices/<placa>/       board.cpp, assets e README da placa
    test/                  teste de stream a partir do host
packages/
  gesture-contract/        protocolo serial v1 e perfis de dispositivo
docs/
  architecture/            visão técnica
  runbooks/                setup, validação e lições aprendidas
infra/, tools/             reservados para CI, ambientes e utilitários
```

## Branches

| Branch | Uso |
|---|---|
| `main` | Código comum + todas as placas suportadas + docs. Sempre compila para todos os envs. |
| `device/<placa>` | Trabalho em andamento numa placa (portar, calibrar). Volta para a `main` quando estável. |
| `feat/…`, `fix/…`, `refactor/…`, `docs/…` | Mudanças no código comum ou na documentação. |
| branches de demonstração (ex.: `love`) | Conteúdo fora do produto; não entram na `main`. |

Se uma mudança numa `device/<placa>` mexe em `core/`, `camera-control/` ou `gesture-contract/`, ela vai numa branch própria para a `main`. Motivação e histórico: [`docs/estrategia-branches.md`](docs/estrategia-branches.md).

## Como adicionar uma placa

1. Criar `apps/firmware/devices/<placa>/board.cpp` implementando [`core/include/board.h`](apps/firmware/core/include/board.h): canvas, serial, display, splash e tela de espera.
2. Adicionar `[env:<placa>]` em [`apps/firmware/platformio.ini`](apps/firmware/platformio.ini) com `build_src_filter = ${env.build_src_filter} +<devices/<placa>/>`.
3. Criar `apps/camera-control/configs/devices/<placa>.yaml` com o mesmo canvas do firmware.
4. Registrar a placa em [`device-profiles.md`](packages/gesture-contract/device-profiles.md) e na tabela acima.
5. Escrever `apps/firmware/devices/<placa>/README.md` (pinos, calibração, particularidades).
6. Conferir com `pio run` (todas as placas) e os testes do camera-control.

## Documentação

| Documento | Conteúdo |
|---|---|
| [`apps/firmware/README.md`](apps/firmware/README.md) | Estrutura do firmware e build |
| [`apps/camera-control/README.md`](apps/camera-control/README.md) | Setup, execução, gestos e ajustes do app Python |
| [`packages/gesture-contract/serial-protocol-v1.md`](packages/gesture-contract/serial-protocol-v1.md) | Protocolo serial |
| [`docs/README.md`](docs/README.md) | Índice de arquitetura e runbooks |

## Licença e créditos

Este repositório ainda não define uma licença.

Usa projetos de terceiros, cada um com a sua licença: [MediaPipe](https://github.com/google-ai-edge/mediapipe) (modelo Hand Landmarker), [OpenCV](https://opencv.org/), [U8g2](https://github.com/olikraus/u8g2) e o [Arduino core para ESP32](https://github.com/espressif/arduino-esp32).
