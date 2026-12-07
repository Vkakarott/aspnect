# Perfis de dispositivo

O [protocolo serial v1](serial-protocol-v1.md) é o mesmo para todas as placas; o que muda por placa é o canvas lógico.
Cada perfil existe em dois lugares, que precisam coincidir:

- firmware: `CANVAS` em `apps/firmware/devices/<placa>/board.cpp` (devolvido por `boardCanvas()`);
- host: `oled.width` e `oled.height` em `apps/camera-control/configs/devices/<placa>.yaml`.

O teste [`test_config.py`](../../apps/camera-control/tests/test_config.py) confere os valores do lado do host.

| Perfil (`--device`) | Env PlatformIO | Canvas (W x H) | Deslocamento físico (x, y) | Display físico | Serial |
|---|---|---|---|---|---|
| [`esp32c3-042`](../../apps/firmware/devices/esp32c3-042/README.md) | `esp32c3_042` | 72 x 32 | (28, 26) | SSD1306 128x64, janela visível ~72x40 | USB nativo, 115200 |
| [`heltec-v2`](../../apps/firmware/devices/heltec-v2/README.md) | `heltec_v2` | 128 x 64 | (0, 0) | SSD1306 0.96" 128x64 | CP2102, 115200 |

Ao adicionar uma placa, acrescente uma linha aqui (veja [como adicionar uma placa](../../docs/contribuindo.md#como-adicionar-uma-placa)).
