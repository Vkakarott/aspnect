# Perfis de dispositivo

O protocolo serial v1 (`serial-protocol-v1.md`) é o mesmo para todas as placas; o que muda por placa é o canvas lógico.
Cada perfil existe em dois lugares, que precisam coincidir:
- firmware: `apps/firmware/devices/<nome>/board.cpp` (`boardCanvas()`);
- host: `apps/camera-control/configs/devices/<nome>.yaml` (`oled.width`, `oled.height`).

O teste `apps/camera-control/tests/test_config.py` confere os valores do lado do host.

| Perfil | Env PlatformIO | Canvas (W x H) | Offset físico (x, y) | Display físico | Transporte |
|---|---|---|---|---|---|
| `esp32c3-042` | `esp32c3_042` | 72 x 32 | (28, 26) | SSD1306 128x64, janela visível ~72x40 | USB nativo (HWCDC), 115200 |
| `heltec-v2` | `heltec_v2` | 128 x 64 | (0, 0) | SSD1306 0.96" 128x64 | CP2102 (`Serial`), 115200 |

Ao adicionar uma placa, acrescentar uma linha aqui (ver "Como adicionar um dispositivo" no `README.md` da raiz).
