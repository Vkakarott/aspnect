# Heltec WiFi LoRa 32 V2

| Item | Valor |
|---|---|
| Env PlatformIO | `heltec_v2` (`board = heltec_wifi_lora_32_V2`) |
| Perfil no camera-control | `--device heltec-v2` |
| MCU | ESP32 |
| USB-serial | CP2102 (`Serial`) |
| Rádio | LoRa SX1276/SX1278 (não usado pelo firmware) |
| Display | OLED 0.96" SSD1306 128x64 |
| I2C | SDA `GPIO4`, SCL `GPIO15`, reset do OLED `GPIO16`, clock 400 kHz |
| Canvas lógico | 128x64, sem deslocamento (tela inteira) |

## Gravar e usar

```bash
cd apps/firmware
pio run -e heltec_v2 -t upload

cd ../camera-control
PYTHONPATH=src .venv/bin/python -m camera_control --device heltec-v2 --serial-port /dev/cu.usbserial-XXXX
```

No macOS a porta costuma aparecer como `/dev/cu.usbserial-*` ou `/dev/cu.SLAB_USBtoUART`, conforme o driver do CP2102; confira com `pio device list`. O env não fixa porta: use `--upload-port` se a detecção automática falhar.

## Telas
- Splash: bitmap [`assets/triunfo_logo.h`](assets/triunfo_logo.h) (128x64) no boot.
- Espera: o mesmo bitmap com três pontos animados, trocando a cada 600 ms. Só roda enquanto não há desenho: o primeiro `DRAW` limpa a tela e um `CLEAR` volta para a espera.

## Notas
- O reset do OLED (`GPIO16`) precisa de um pulso LOW → HIGH antes de `display.begin()`; isso já é feito em [`board.cpp`](board.cpp).
- Segundo a Heltec, o código da V2 não serve na V3 (o MCU é outro). Uma V3 seria uma placa nova em `devices/`.
- Setup detalhado: [`firmware-setup.md`](../../../../docs/runbooks/firmware-setup.md).
