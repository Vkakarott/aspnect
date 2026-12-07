# ESP32-C3 + OLED Setup (VS Code + PlatformIO)

Objetivo: manter um setup reproduzível para o firmware (`apps/firmware`, todas as placas) com foco em stream serial USB para desenho em tempo real.
Particularidades de cada placa: `apps/firmware/devices/<nome>/README.md`.

## Nota de evolução de hardware
Este runbook documenta a aplicação embarcada original no `ESP32-C3` e serve como base para a extensão atual com `Heltec WiFi LoRa 32 V2`.

Para a Heltec V2, considerar:
- MCU: `ESP32`
- USB-serial onboard: `CP2102`
- Rádio LoRa: `SX1276/SX1278`
- Display onboard: OLED `128x64`
- Frameworks suportados oficialmente: `Arduino`, `MicroPython`, `PlatformIO` e `Espressif IDE`

Importante:
- A `Heltec WiFi LoRa 32 V2` não é compatível em código com a `V3`, porque o MCU é diferente.

## 1) Stack usada no projeto
- VS Code + extensão PlatformIO.
- Framework Arduino no PlatformIO.
- Board inicial: `esp32-c3-devkitm-1` (perfil compatível para o supermini usado no MVP).
- Display: OLED onboard via I2C (pinos `GPIO5` SDA e `GPIO6` SCL).
- Biblioteca gráfica: `U8g2`.

## 2) `platformio.ini` de referência
Arquivo: `apps/firmware/platformio.ini` (um projeto, um env por placa).

Pontos importantes:
- `[env]` comum: `framework = arduino`, `monitor_speed = 115200`, `lib_deps = olikraus/U8g2`, `build_src_filter = -<*> +<core/src/>`.
- Cada placa acrescenta a própria pasta: `build_src_filter = ${env.build_src_filter} +<devices/<nome>/>`.
- `[env:esp32c3_042]`: `board = esp32-c3-devkitm-1`, flags USB:
  - `-D ARDUINO_USB_MODE=1`
  - `-D ARDUINO_USB_CDC_ON_BOOT=0`
- `[env:heltec_v2]`: `board = heltec_wifi_lora_32_V2`, sem flags USB (usa o CP2102).

Observação:
- As flags USB afetam diretamente disponibilidade de `Serial`/`USBSerial` e estabilidade de comunicação com o host.

## 3) Porta serial no macOS
Descobrir portas:
```bash
pio device list
```

Porta típica encontrada no projeto:
- `/dev/cu.usbmodem101` (`USB JTAG/serial debug unit`, VID:PID `303A:1001`).

Para a Heltec V2:
- como a placa usa `CP2102`, a porta pode aparecer com outro nome no macOS;
- por isso o env `heltec_v2` não fixa `upload_port`; usar `--upload-port` se a detecção automática falhar.

## 4) Build e upload
No diretório `apps/firmware`:
```bash
pio run                              # compila todas as placas
pio run -e esp32c3_042 -t upload     # ESP32-C3 + OLED 0.42"
pio run -e heltec_v2 -t upload       # Heltec WiFi LoRa 32 V2
pio device monitor -b 115200
```

## 5) Contrato serial realmente usado (v1)
Referência: `packages/gesture-contract/serial-protocol-v1.md`

Comandos válidos:
- `PING`
- `CLEAR`
- `DRAW`

Formato:
- `<TYPE>|<SEQ>|<PAYLOAD>|<CRC>\n`

Obs:
- O contrato antigo `DOWN/MOVE/UP` foi substituído por `DRAW` com lista de pontos.

## 6) Calibração de canvas no firmware
O canvas é de cada placa: constante `CANVAS` (offset x, offset y, largura, altura) em `apps/firmware/devices/<nome>/board.cpp`.

| Placa | Offset | Canvas lógico |
|---|---|---|
| `esp32c3-042` | (28, 26) | 72x32 (janela visível do OLED 0.42") |
| `heltec-v2` | (0, 0) | 128x64 (tela inteira) |

Efeito:
- Host envia coordenadas lógicas no canvas da placa (`--device <nome>` no camera-control).
- Firmware aplica apenas offset físico para o OLED real.
- Mudou o canvas? Atualizar também `apps/camera-control/configs/devices/<nome>.yaml` e `packages/gesture-contract/device-profiles.md`.

## 7) Troubleshooting rápido
- Build falha com erro de `Serial` não declarado:
  - revisar combinação de `ARDUINO_USB_MODE`/`ARDUINO_USB_CDC_ON_BOOT`;
  - validar alias serial em `devices/esp32c3-042/board.cpp` para o backend ativo.
- Host envia mas OLED não muda:
  - confirmar upload no firmware mais recente;
  - confirmar porta usada no host (`/dev/cu.*` ou `/dev/tty.*`);
  - habilitar diagnóstico visual de RX no OLED (`ENABLE_RX_VISUAL_DIAG = true` em `apps/firmware/core/src/main.cpp` e recompilar); vem desligado porque pisca/apaga os pixels (0,0) e (1,0) do desenho a cada linha recebida.
- Delay/perda sob carga:
  - esperado em picos; firmware usa fila curta com descarte do mais antigo;
  - reduzir taxa efetiva no host (`max_draw_fps`, `min_oled_step_px`).
