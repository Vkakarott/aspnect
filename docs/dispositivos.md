# Dispositivos suportados

| Dispositivo | Pasta | Env PlatformIO | `--device` | MCU | Display | Canvas | Serial |
|---|---|---|---|---|---|---|---|
| ESP32-C3 + OLED 0.42" | [`devices/esp32c3-042`](../apps/firmware/devices/esp32c3-042/README.md) | `esp32c3_042` | `esp32c3-042` | ESP32-C3 | SSD1306, janela visível ~72x40 | 72x32 | USB nativo |
| Heltec WiFi LoRa 32 V2 | [`devices/heltec-v2`](../apps/firmware/devices/heltec-v2/README.md) | `heltec_v2` | `heltec-v2` | ESP32 | SSD1306 0.96" 128x64 | 128x64 | CP2102 |

As duas placas estão validadas. O canvas de cada uma está em [`device-profiles.md`](../packages/gesture-contract/device-profiles.md).

Pinos, calibração e particularidades ficam no README de cada placa (links na tabela).
Para incluir uma placa nova, veja [como adicionar uma placa](contribuindo.md#como-adicionar-uma-placa).
