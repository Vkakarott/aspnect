# ESP32-C3 + OLED 0.42"

Placa original do MVP: ESP32-C3 "supermini" com OLED 0.42" integrado.

| Item | Valor |
|---|---|
| Env PlatformIO | `esp32c3_042` (`board = esp32-c3-devkitm-1`) |
| Perfil no camera-control | `--device esp32c3-042` |
| Display | SSD1306, controlador 128x64, janela visível ~72x40 |
| I2C | SDA `GPIO5`, SCL `GPIO6`, sem pino de reset |
| Canvas lógico | 72x32, com deslocamento físico (28, 26) |
| Serial | USB nativo (`USBSerial`/HWCDC), flags `ARDUINO_USB_MODE=1` e `ARDUINO_USB_CDC_ON_BOOT=0` |
| Porta típica no macOS | `/dev/cu.usbmodem101` (fixada em `upload_port` e `monitor_port` no `platformio.ini`) |

## Gravar e usar

```bash
cd apps/firmware
pio run -e esp32c3_042 -t upload

cd ../camera-control
PYTHONPATH=src .venv/bin/python -m camera_control --device esp32c3-042 --serial-port /dev/cu.usbmodem101
```

Se a sua porta for outra, passe `--upload-port` no `pio run` ou ajuste o `platformio.ini`.

## Telas
- Splash: quadro de calibração (borda do canvas, pixels dos cantos e cruz no centro). Fica na tela até o primeiro traço.
- Espera: sem animação.

## Calibração
Ajuste `CANVAS` em [`board.cpp`](board.cpp) até o quadro de calibração coincidir com a área visível do OLED.
Se mudar largura ou altura, atualize também `apps/camera-control/configs/devices/esp32c3-042.yaml` e o [`device-profiles.md`](../../../../packages/gesture-contract/device-profiles.md).

## Notas
- As flags USB definem qual objeto serial existe (`Serial`, `Serial0` ou `USBSerial`). O histórico dos problemas está em [lições aprendidas](../../../../docs/runbooks/lessons-learned-esp-camera.md).
- Setup detalhado: [`firmware-setup.md`](../../../../docs/runbooks/firmware-setup.md).
