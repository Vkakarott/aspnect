# ESP32-C3 + OLED 0.42"

Placa original do MVP: ESP32-C3 supermini com OLED 0.42" onboard.

| Item | Valor |
|---|---|
| Env PlatformIO | `esp32c3_042` (`board = esp32-c3-devkitm-1`) |
| Perfil camera-control | `--device esp32c3-042` |
| Display | SSD1306, controlador 128x64, janela visível ~72x40 |
| I2C | SDA `GPIO5`, SCL `GPIO6`, sem pino de reset |
| Canvas lógico | 72x32, com offset físico (28, 26) |
| Serial | USB nativo (`HWCDC`/`USBSerial`), flags `ARDUINO_USB_MODE=1`, `ARDUINO_USB_CDC_ON_BOOT=0` |
| Porta típica (macOS) | `/dev/cu.usbmodem101` |

## Telas
- Splash: quadro de calibração (borda do canvas, pixels dos cantos e cruz central). Fica na tela até o primeiro traço.
- Espera: sem animação.

## Calibração
Ajustar `CANVAS` em `board.cpp` até o quadro de calibração coincidir com a área visível do OLED.
Se mudar largura/altura, atualizar também `apps/camera-control/configs/devices/esp32c3-042.yaml`.

## Notas
- As flags USB definem qual objeto serial existe (`Serial`, `Serial0`, `USBSerial`). Histórico dos problemas e da solução: `docs/runbooks/lessons-learned-esp-camera.md`.
- Setup detalhado: `docs/runbooks/esp32-c3-arduino-setup.md`.
