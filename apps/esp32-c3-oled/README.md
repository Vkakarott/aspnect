# esp32-c3-oled

Este app começou como a primeira aplicação embarcada do projeto em um `ESP32-C3` com OLED.
A implementação atual está sendo estendida para suportar também a `Heltec WiFi LoRa 32 V2`, reaproveitando o mesmo pipeline de desenho e o mesmo protocolo serial.

Hardware alvo da extensão atual:
- `Heltec WiFi LoRa 32 V2`
- `ESP32` com USB-serial via `CP2102`
- LoRa onboard `SX1276/SX1278`
- OLED onboard `128x64`

Nota de compatibilidade:
- O suporte atual é para a `V2`. A documentação oficial da Heltec informa que a `V2` não é compatível em código com a `V3`, porque o MCU é diferente.

Responsabilidades:
- Receber comandos de desenho vindos do host (Mac)
- Renderizar formas no display OLED
- Garantir loop de atualização estável e de baixa latência

Estrutura interna:
- `firmware/src/`: lógica principal do firmware
- `firmware/include/`: headers e contratos internos
- `firmware/lib/`: bibliotecas locais
- `hardware/schematics/`: documentação elétrica
- `hardware/pinout/`: mapeamento de pinos e periféricos
- `configs/`: perfis de build e parâmetros do dispositivo
- `test/`: testes embarcados/hardware-in-the-loop

Setup rápido (MVP):
1. Para a versão inicial, usar `ESP32C3 Dev Module` no Arduino IDE.
2. Para a extensão atual, usar o ambiente `heltec_wifi_lora_32_V2` no PlatformIO.
3. Instalar o core ESP32 para Arduino.
4. Instalar biblioteca `U8g2`.
5. Validar OLED localmente.
6. Integrar parser serial para receber pontos do Mac.

Referência operacional:
- `docs/runbooks/esp32-c3-arduino-setup.md`
