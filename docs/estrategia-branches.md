# Estratégia de branches e dispositivos

Status: **aprovada pelo dono e em execução** na branch `refactor/device-profiles` (aguardando ordem para o merge na `main`).
Data do levantamento: 2026-12-07.

Decisões do dono:
1. Pastas por dispositivo na `main` (não a alternativa B).
2. Nomes: `apps/firmware`, `esp32c3-042`, `heltec-v2`.
3. O commit local da `main` (`7381659`, só docs) foi enviado para `origin/main`.
4. O splash e a animação de espera da `device/heltech-display` entram no produto, em `devices/heltec-v2/assets/`.
5. Após o merge, `device/heltech` vira histórico (apagar só com `git branch -d`, se totalmente integrada); `love` fica como branch própria, intacta.

A seção 1 abaixo registra a situação **antes** da migração.

Ajustes feitos na execução (diferenças em relação ao esboço da seção 2):
- Não há `board_config.h`: cada placa tem um único `devices/<nome>/board.cpp` que implementa `core/include/board.h`.
- O `platformio.ini` usa `src_dir = .` e `build_src_filter = -<*> +<core/src/>` + `+<devices/<nome>/>`, sem `-I` por placa.
- O estado vigente está em `README.md` (raiz), `apps/firmware/README.md` e `packages/gesture-contract/device-profiles.md`.

## 1. Situação atual

### Branches

| Branch | Local | Remoto | Situação |
|---|---|---|---|
| `main` | `7381659` | `dfe7a5c` | Local está **1 commit à frente** do remoto (`docs: consolidate setup and capture lessons learned...`), ainda não enviado. |
| `device/heltech` | `cbd4e46` | `cbd4e46` | Sincronizada. Contém toda a `main` local + 4 commits (Heltec V2, canvas 128x64, ajuste no renderer, modelo `.task`). |
| `device/heltech-display` | `0a6a794` | — | Só local. Contém a `main` + commits de Heltec + splash bitmap (`triunfo_logo.h`) + animação de espera. |
| `love` | `ed90e55` | — | Só local. Contém a `main` + commits de Heltec + splash bitmap + animação de "love" com contador de dias. |

Todas as branches de dispositivo partem da `main` atual (a `main` é ancestral de todas).

### Qual hardware a `main` assume hoje

A `main` **não é genérica**: ela assume o **ESP32-C3 com OLED 0.42"** (controlador 128x64, janela visível ~72x40).

Evidências na `main`:
- `apps/esp32-c3-oled/platformio.ini`: `[env:esp32c3]`, `board = esp32-c3-devkitm-1`, flags `ARDUINO_USB_MODE=1` / `ARDUINO_USB_CDC_ON_BOOT=0`, porta fixa `/dev/cu.usbmodem101`.
- `firmware/src/main.cpp`: SDA=5, SCL=6, sem pino de reset, calibração `offset 28,26` e canvas `72x32`, transporte `HWCDC`/`USBSerial`.
- `firmware/src/frame_parser.cpp`: `CANVAS_W = 72`, `CANVAS_H = 32` fixos.
- `apps/camera-control/configs/default.yaml` e `config.py`: `oled.width = 72`, `oled.height = 32`.
- `apps/camera-control/src/camera_control/app.py`: texto `"ROI OLED 72x32"` fixo.
- `apps/esp32-c3-oled/test/host_stream_smoke.py`: `CANVAS_W/H = 72/32`.
- `packages/gesture-contract/serial-protocol-v1.md`: canvas lógico `72x32` e offsets de calibração do C3 escritos no contrato.
- `README.md` e runbooks: descrevem o ESP32-C3 como o alvo.
- O próprio nome da pasta `apps/esp32-c3-oled` é de um dispositivo.

A `device/heltech` troca todos esses pontos para a Heltec WiFi LoRa 32 V2 (SDA=4, SCL=15, RST=16, canvas `128x64`, offset `0,0`, `Serial` via CP2102), **inclusive em código que deveria ser comum** (camera-control, contrato, teste de host).

### O que é comum

- `apps/camera-control/` — captura, rastreamento de mão, ROI, cliente serial. O único acoplamento ao hardware é o tamanho do canvas (`oled.width/height`) e o texto do overlay. `protocol.py` não valida limites, então já é genérico.
- `apps/camera-control/assets/models/hand_landmarker.task` — modelo MediaPipe, independe da placa.
- `packages/gesture-contract/serial-protocol-v1.md` — gramática dos frames (`PING`, `DRAW`, `CLEAR`, `SEQ`, `CRC`), baud, charset. Comum, **exceto** a seção de canvas/calibração.
- Firmware, partes lógicas: `serial_reader`, `command_queue`, `frame_parser` (menos as constantes de canvas), `renderer` (já recebe `RendererConfig` com offset/tamanho).
- `docs/architecture`, `docs/decisions`, `infra/`, `tools/`, `packages/shared-config`, `packages/telemetry-contract`.

### O que é específico de dispositivo

- Placa/env PlatformIO, flags de build, porta de upload.
- Pinos I2C e reset do OLED; sequência de reset; clock do I2C.
- Construtor do U8g2 (controlador, pino de reset, rotação).
- Transporte serial (`HWCDC`/`USBSerial` no C3 nativo vs `Serial` com CP2102 na Heltec).
- Canvas visível e calibração (offset, largura, altura).
- Bitmaps e animações (`triunfo_logo.h`, splash, standby, "love").
- Runbooks de setup e lições aprendidas de cada placa (ex.: modo USB do C3).

## 2. Proposta

### Princípio

`main` = código comum + docs gerais + **todos os dispositivos suportados**, cada um isolado em sua pasta.
Branches `device/<nome>` deixam de ser o lugar permanente de um hardware: servem para trabalho em andamento e experimentos, e voltam para a `main` quando estáveis.

### Por que pastas na `main` em vez de uma branch por dispositivo

- Uma correção no parser, no protocolo ou no camera-control precisa chegar a todas as placas. Com uma branch por placa, isso vira cherry-pick manual em N branches, e as branches divergem (já está acontecendo: `device/heltech` alterou código comum).
- Com pastas, um único `pio run` compila todas as placas, então quebrar uma placa ao mexer no código comum aparece na hora.
- Branches longas por dispositivo continuam possíveis para casos que não devem ir para a `main` (ver "Branches pessoais" abaixo).

Custo: exige uma refatoração inicial pequena no firmware (seção 3). Se ela não compensar agora, a alternativa B abaixo vale como passo intermediário.

### Estrutura alvo

```
apps/
  camera-control/                  # comum
    configs/
      default.yaml                 # sem tamanho de canvas
      devices/
        esp32c3-042.yaml           # oled: 72x32
        heltec-v2.yaml             # oled: 128x64
  firmware/                        # renomeado de esp32-c3-oled
    platformio.ini                 # um [env:<device>] por placa
    core/                          # comum: serial_reader, command_queue, frame_parser, renderer
      include/ src/
    devices/
      esp32c3-042/
        board_config.h             # pinos, canvas, calibração, transporte serial
        board.cpp                  # init do display e da serial
        README.md                  # setup, pinout, lições da placa
      heltec-v2/
        board_config.h
        board.cpp
        assets/                    # bitmaps específicos, se houver
        README.md
    test/                          # host_stream_smoke.py lê o canvas de parâmetro/config
packages/
  gesture-contract/
    serial-protocol-v1.md          # gramática comum; canvas = "definido pelo perfil do dispositivo"
    device-profiles.md             # tabela: dispositivo → canvas, offsets, transporte
docs/
  devices/                         # (ou links para devices/*/README.md)
  runbooks/                        # só runbooks gerais
```

`platformio.ini` (esboço):

```ini
[env]
framework = arduino
platform = espressif32
lib_deps = olikraus/U8g2
monitor_speed = 115200
build_src_filter = +<../core/src/> 

[env:esp32c3_042]
board = esp32-c3-devkitm-1
build_flags = -I devices/esp32c3-042 -D ARDUINO_USB_MODE=1 -D ARDUINO_USB_CDC_ON_BOOT=0
build_src_filter = ${env.build_src_filter} +<../devices/esp32c3-042/>

[env:heltec_v2]
board = heltec_wifi_lora_32_V2
build_flags = -I devices/heltec-v2
build_src_filter = ${env.build_src_filter} +<../devices/heltec-v2/>
```

Uso: `pio run -e heltec_v2`, `pio run -e esp32c3_042`, ou `pio run` para todas.

### Regras de branch

| Branch | Para quê | Pode ir para a `main`? |
|---|---|---|
| `main` | Código comum + todos os dispositivos suportados + docs gerais. Sempre compila para todos os envs. | — |
| `device/<nome>` | Trabalho em andamento numa placa (portar, calibrar). Mexe só em `devices/<nome>/` e no perfil dela. | Sim, quando estável. |
| `feat/<tema>`, `fix/<tema>` | Mudanças no código comum. | Sim. |
| Branches pessoais/demo (ex.: `love`) | Conteúdo que não faz parte do produto. | Não; ficam como branches próprias. |

Regra prática: se um commit numa `device/<nome>` altera `core/`, `camera-control/` ou `gesture-contract/`, ele deveria ser uma branch `feat/`/`fix/` separada para a `main`.

### README da `main` (conteúdo proposto)

- O que é o projeto (câmera → gestos → protocolo serial → display embarcado), sem citar uma placa como "a" placa.
- Tabela de dispositivos suportados:

| Dispositivo | Env PlatformIO | MCU | Display | Canvas | Transporte | Status |
|---|---|---|---|---|---|---|
| ESP32-C3 + OLED 0.42" | `esp32c3_042` | ESP32-C3 | SSD1306 128x64 (janela ~72x40) | 72x32 | USB nativo (HWCDC) | Validado |
| Heltec WiFi LoRa 32 V2 | `heltec_v2` | ESP32 | SSD1306 0.96" 128x64 | 128x64 | CP2102 (`Serial`) | Validado |

- Como compilar para cada placa e como iniciar o camera-control com o perfil da placa (`--device heltec-v2`).
- Política de branches (resumo desta página).
- Como adicionar um dispositivo: criar `devices/<nome>/`, um env no `platformio.ini`, um perfil em `camera-control/configs/devices/`, uma linha na tabela.

### Alternativa B (mais simples, sem refatorar agora)

Manter o firmware como está e tratar cada placa como branch `device/<nome>` de longa duração, com a `main` contendo só o comum.
Problema: hoje o firmware inteiro vive em `apps/esp32-c3-oled` e é específico do C3, então uma `main` "só comum" ficaria sem firmware compilável, e cada correção comum exigiria cherry-pick em todas as `device/*`. Recomendo B apenas como ponte de curto prazo.

## 3. Plano de migração (para aprovação; nada foi executado)

1. Enviar ou descartar o commit local da `main` que está à frente do remoto (`7381659`), decisão do dono.
2. Numa branch `refactor/device-profiles` a partir da `main`:
   1. Renomear `apps/esp32-c3-oled` → `apps/firmware`; mover lógica para `core/`.
   2. Extrair do `main.cpp` e do `frame_parser.cpp` o que é de placa para `devices/esp32c3-042/board_config.h` / `board.cpp` (canvas passa a vir de `board_config.h`).
   3. Trazer a Heltec da `device/heltech` como `devices/heltec-v2/` (pinos 4/15/16, canvas 128x64, `Serial`).
   4. camera-control: perfis em `configs/devices/*.yaml` e opção `--device`; overlay já usa `roi.width/height` na `device/heltech` (aproveitar).
   5. Contrato: tirar canvas e offsets fixos de `serial-protocol-v1.md`; criar `device-profiles.md`.
   6. `host_stream_smoke.py`: canvas por argumento.
   7. Validar `pio run -e esp32c3_042` e `pio run -e heltec_v2`, e os testes do camera-control.
   8. Atualizar README e docs; runbooks específicos vão para `devices/<nome>/README.md`.
3. Merge em `main` (com ordem do dono).
4. Depois: `device/heltech` vira histórico (ou é apagada, com ordem do dono); `device/heltech-display` é revisada para decidir o que entra em `devices/heltec-v2/assets/`; `love` segue como branch própria.

## 4. Decisões pendentes para o dono

- Aprovar pastas por dispositivo na `main` (recomendado) ou ficar com branches por dispositivo (alternativa B).
- Nome da pasta do firmware (`apps/firmware` sugerido) e dos dispositivos (`esp32c3-042`, `heltec-v2`).
- O que fazer com o commit local da `main` à frente do remoto.
- Se `device/heltech-display` (splash `triunfo_logo.h`, animação de espera) entra no produto ou fica como demo.
- Destino de `device/heltech` e `love` depois da migração.
