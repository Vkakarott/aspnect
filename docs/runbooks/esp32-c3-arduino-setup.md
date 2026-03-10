# ESP32-C3 + OLED Setup (VS Code + PlatformIO)

Objetivo: manter um setup reproduzível para o firmware ESP32-C3 OLED com foco em stream serial USB para desenho em tempo real.

## 1) Stack usada no projeto
- VS Code + extensão PlatformIO.
- Framework Arduino no PlatformIO.
- Board inicial: `esp32-c3-devkitm-1` (perfil compatível para o supermini usado no MVP).
- Display: OLED onboard via I2C (pinos `GPIO5` SDA e `GPIO6` SCL).
- Biblioteca gráfica: `U8g2`.

## 2) `platformio.ini` de referência
Arquivo: `apps/esp32-c3-oled/platformio.ini`

Pontos importantes:
- `src_dir = firmware/src`
- `board = esp32-c3-devkitm-1`
- `framework = arduino`
- `monitor_speed = 115200`
- `lib_deps = olikraus/U8g2`
- Flags USB atuais:
  - `-D ARDUINO_USB_MODE=1`
  - `-D ARDUINO_USB_CDC_ON_BOOT=0`

Observação:
- As flags USB afetam diretamente disponibilidade de `Serial`/`USBSerial` e estabilidade de comunicação com o host.

## 3) Porta serial no macOS
Descobrir portas:
```bash
pio device list
```

Porta típica encontrada no projeto:
- `/dev/cu.usbmodem101` (`USB JTAG/serial debug unit`, VID:PID `303A:1001`).

## 4) Build e upload
No diretório `apps/esp32-c3-oled`:
```bash
pio run -e esp32c3
pio run -e esp32c3 -t upload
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
Padrão registrado no firmware:
- `CALIB_X_OFFSET = 28`
- `CALIB_Y_OFFSET = 26`
- `CALIB_W = 72`
- `CALIB_H = 32`

Efeito:
- Host envia coordenadas lógicas `72x32`.
- Firmware aplica apenas offset físico para o OLED real.

## 7) Troubleshooting rápido
- Build falha com erro de `Serial` não declarado:
  - revisar combinação de `ARDUINO_USB_MODE`/`ARDUINO_USB_CDC_ON_BOOT`;
  - validar alias serial em `main.cpp` para o backend ativo.
- Host envia mas OLED não muda:
  - confirmar upload no firmware mais recente;
  - confirmar porta usada no host (`/dev/cu.*` ou `/dev/tty.*`);
  - habilitar diagnóstico visual de RX no OLED (`ENABLE_RX_VISUAL_DIAG`).
- Delay/perda sob carga:
  - esperado em picos; firmware usa fila curta com descarte do mais antigo;
  - reduzir taxa efetiva no host (`max_draw_fps`, `min_oled_step_px`).
