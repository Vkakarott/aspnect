# Heltec WiFi LoRa 32 V2

| Item | Valor |
|---|---|
| Env PlatformIO | `heltec_v2` (`board = heltec_wifi_lora_32_V2`) |
| Perfil camera-control | `--device heltec-v2` |
| MCU | ESP32 |
| USB-serial | CP2102 (`Serial`) |
| Rádio | LoRa SX1276/SX1278 (não usado pelo firmware) |
| Display | OLED 0.96" SSD1306 128x64 |
| I2C | SDA `GPIO4`, SCL `GPIO15`, reset do OLED `GPIO16`, clock 400 kHz |
| Canvas lógico | 128x64, sem offset (tela inteira) |

## Telas
- Splash: bitmap `assets/triunfo_logo.h` (128x64) no boot.
- Espera: o mesmo bitmap com três pontos animados (a cada 600 ms). Roda só enquanto não há desenho na tela: o primeiro `DRAW` limpa a tela e um `CLEAR` volta para a espera.

## Notas
- O reset do OLED (`GPIO16`) precisa de um pulso LOW→HIGH antes de `display.begin()`.
- A porta no macOS aparece como `/dev/cu.usbserial-*` ou `/dev/cu.SLAB_USBtoUART` (driver do CP2102), diferente do ESP32-C3.
- Segundo a Heltec, o código da V2 não é compatível com a V3 (MCU diferente). Uma V3 seria um dispositivo novo em `devices/`.
- Setup detalhado: `docs/runbooks/esp32-c3-arduino-setup.md`.
