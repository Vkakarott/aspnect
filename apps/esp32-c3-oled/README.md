# esp32-c3-oled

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
1. Usar `ESP32C3 Dev Module` no Arduino IDE.
2. Instalar o core ESP32 para Arduino.
3. Instalar biblioteca `U8g2`.
4. Validar OLED localmente.
5. Integrar parser serial para receber pontos do Mac.

Referência operacional:
- `docs/runbooks/esp32-c3-arduino-setup.md`
