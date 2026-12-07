# Setup do firmware (VS Code + PlatformIO)

Setup reproduzível do firmware ([`apps/firmware`](../../apps/firmware/README.md)) para todas as placas, com foco no stream serial USB para desenho em tempo real.
Particularidades de cada placa ficam no README dela: [ESP32-C3 + OLED 0.42"](../../apps/firmware/devices/esp32c3-042/README.md) e [Heltec WiFi LoRa 32 V2](../../apps/firmware/devices/heltec-v2/README.md).

## 1. Ferramentas
- VS Code com a extensão PlatformIO, ou só o PlatformIO Core (`pio`) no terminal.
- Framework Arduino para ESP32 (instalado pelo PlatformIO no primeiro build).
- Biblioteca gráfica `U8g2` (declarada em `lib_deps`, também instalada sozinha).

Se o `pio` não estiver no `PATH`, ele fica em `~/.platformio/penv/bin/pio`.

## 2. `platformio.ini`
Arquivo: [`apps/firmware/platformio.ini`](../../apps/firmware/platformio.ini) — um projeto, um env por placa.

- `[env]` comum: `platform = espressif32`, `framework = arduino`, `lib_deps = olikraus/U8g2`, `monitor_speed = 115200` e `build_src_filter = -<*> +<core/src/>`.
- Cada placa acrescenta só a própria pasta: `build_src_filter = ${env.build_src_filter} +<devices/<placa>/>`.
- `[env:esp32c3_042]`: `board = esp32-c3-devkitm-1`, flags `-D ARDUINO_USB_MODE=1` e `-D ARDUINO_USB_CDC_ON_BOOT=0`, porta fixa `/dev/cu.usbmodem101`.
- `[env:heltec_v2]`: `board = heltec_wifi_lora_32_V2`, sem flags USB (a serial passa pelo CP2102) e sem porta fixa.

No ESP32-C3, as flags USB decidem qual objeto serial existe (`Serial`, `Serial0` ou `USBSerial`) e afetam a estabilidade da comunicação.

## 3. Porta serial no macOS

```bash
pio device list
```

| Placa | Porta típica |
|---|---|
| ESP32-C3 + OLED 0.42" | `/dev/cu.usbmodem101` (`USB JTAG/serial debug unit`, VID:PID `303A:1001`) |
| Heltec WiFi LoRa 32 V2 | `/dev/cu.usbserial-*` ou `/dev/cu.SLAB_USBtoUART`, conforme o driver do CP2102 |

Se a detecção automática falhar, passe a porta com `--upload-port`.

## 4. Build e gravação
No diretório `apps/firmware`:

```bash
pio run                              # compila todas as placas
pio run -e esp32c3_042 -t upload     # grava o ESP32-C3 + OLED 0.42"
pio run -e heltec_v2 -t upload       # grava a Heltec WiFi LoRa 32 V2
pio device monitor -b 115200         # monitor serial
```

## 5. Protocolo
Referência: [`serial-protocol-v1.md`](../../packages/gesture-contract/serial-protocol-v1.md).

- Comandos: `PING`, `CLEAR`, `DRAW`.
- Formato: `<TIPO>|<SEQ>|<PAYLOAD>|<CRC>\n`.
- O contrato antigo `DOWN/MOVE/UP` foi substituído por `DRAW` com lista de pontos.

## 6. Calibração do canvas
O canvas é de cada placa: constante `CANVAS` (deslocamento x, deslocamento y, largura, altura) em `apps/firmware/devices/<placa>/board.cpp`.

| Placa | Deslocamento | Canvas lógico |
|---|---|---|
| `esp32c3-042` | (28, 26) | 72x32 (janela visível do OLED 0.42") |
| `heltec-v2` | (0, 0) | 128x64 (tela inteira) |

- O host envia coordenadas no canvas da placa (`--device <placa>` no camera-control).
- O firmware só soma o deslocamento físico do display.
- Mudou o canvas? Atualize também `apps/camera-control/configs/devices/<placa>.yaml` e o [`device-profiles.md`](../../packages/gesture-contract/device-profiles.md).

## 7. Problemas comuns
- **Build falha com `Serial` não declarado (ESP32-C3):**
  - revise a combinação de `ARDUINO_USB_MODE` e `ARDUINO_USB_CDC_ON_BOOT`;
  - confira a escolha do objeto serial em `apps/firmware/devices/esp32c3-042/board.cpp`.
- **O host envia, mas o OLED não muda:**
  - confirme que gravou o firmware mais recente na placa certa;
  - confirme a porta usada no host (`/dev/cu.*` ou `/dev/tty.*`);
  - confirme que o `--device` do camera-control é a placa gravada (pontos fora do canvas são descartados);
  - para ver se as linhas chegam, ligue `ENABLE_RX_VISUAL_DIAG` em `apps/firmware/core/src/main.cpp` e recompile. Vem desligado porque pisca e apaga os pixels (0,0) e (1,0) do desenho.
- **Atraso ou perda sob carga:**
  - é esperado em picos; o firmware usa fila curta e descarta o frame mais antigo;
  - reduza a taxa no host (`gesture.max_draw_fps`) ou aumente `gesture.min_oled_step_px`.
- **Heltec V3 em vez de V2:** o código da V2 não serve na V3 (MCU diferente).
