# espnect monorepo

Desenho por gestos: a câmera do Mac rastreia a mão, o traço vira comandos num protocolo serial e uma placa com display OLED desenha em tempo real.
O projeto suporta **vários hardwares**; o código comum é um só e cada placa fica isolada na sua pasta.

Blocos principais:
- `apps/camera-control`: captura da câmera, visão computacional e interpretação de gestos (Python).
- `apps/firmware`: firmware embarcado, com núcleo comum (`core/`) e uma pasta por dispositivo (`devices/<nome>/`).
- `packages/gesture-contract`: contrato serial entre os dois lados e perfis de dispositivo.

## Dispositivos suportados

| Dispositivo | Pasta | Env PlatformIO | Perfil camera-control | MCU | Display | Canvas | Serial | Status |
|---|---|---|---|---|---|---|---|---|
| ESP32-C3 + OLED 0.42" | `apps/firmware/devices/esp32c3-042` | `esp32c3_042` | `--device esp32c3-042` | ESP32-C3 | SSD1306 128x64 (janela visível ~72x40) | 72x32 | USB nativo (HWCDC) | Validado |
| Heltec WiFi LoRa 32 V2 | `apps/firmware/devices/heltec-v2` | `heltec_v2` | `--device heltec-v2` | ESP32 | SSD1306 0.96" 128x64 | 128x64 | CP2102 (`Serial`) | Validado |

Detalhes de cada placa (pinos, calibração, telas de espera) ficam no `README.md` da pasta dela.

## Uso rápido

Firmware (em `apps/firmware`):
```bash
pio run                          # compila todas as placas
pio run -e heltec_v2 -t upload   # grava uma placa
```

Câmera (em `apps/camera-control`):
```bash
PYTHONPATH=src python -m camera_control --device heltec-v2 --serial-port /dev/cu.usbserial-XXXX
```

O `--device` precisa ser o mesmo dispositivo gravado no firmware: é ele que define o tamanho do canvas.

## Branches

- `main`: código comum + todos os dispositivos suportados + docs gerais. Sempre compila para todos os envs.
- `device/<nome>`: trabalho em andamento numa placa (portar, calibrar); volta para a `main` quando estável.
- `feat/<tema>`, `fix/<tema>`, `refactor/<tema>`: mudanças no código comum.
- Branches de demonstração/pessoais (ex.: `love`) não entram na `main`.

Se uma mudança numa `device/<nome>` mexe em `core/`, `camera-control/` ou `gesture-contract/`, ela deve ir numa branch própria para a `main`.
Detalhes e motivação: `docs/estrategia-branches.md`.

## Como adicionar um dispositivo

1. Criar `apps/firmware/devices/<nome>/board.cpp` implementando `core/include/board.h` (pinos, display, serial, canvas, splash, tela de espera).
2. Adicionar `[env:<nome>]` em `apps/firmware/platformio.ini` com `build_src_filter = ${env.build_src_filter} +<devices/<nome>/>`.
3. Criar `apps/camera-control/configs/devices/<nome>.yaml` com o mesmo canvas do firmware.
4. Registrar o perfil em `packages/gesture-contract/device-profiles.md` e na tabela acima.
5. Escrever `apps/firmware/devices/<nome>/README.md`.

## Organização de ambientes (`venv`)
- Python principal em `apps/camera-control/.venv`.
- Ferramentas globais de desenvolvimento no nível do monorepo (sem `venv` compartilhado para runtime).
- Pastas de ambiente virtual não versionadas.

## Pastas-chave
- `apps/`: aplicações finais (visão + firmware)
- `packages/`: contratos e configurações compartilhadas
- `infra/`: automação de ambiente e CI
- `tools/`: utilitários de calibração, flash e suporte
- `docs/`: arquitetura, decisões e operação
