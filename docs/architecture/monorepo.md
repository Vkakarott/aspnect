# Arquitetura do monorepo

## Visão geral
1. O `camera-control` captura a câmera em tempo real.
2. O MediaPipe localiza a mão; o app reconhece os gestos (desenhar, apagar).
3. A ponta do indicador é convertida para o canvas da placa escolhida (`--device`).
4. Os pontos viram frames do [protocolo serial v1](../../packages/gesture-contract/serial-protocol-v1.md) e seguem pela USB.
5. O firmware da placa valida os frames e desenha o traço no OLED.

Placas suportadas hoje: `esp32c3-042` e `heltec-v2` (tabela em [dispositivos](../dispositivos.md)). Diagrama do fluxo e estrutura de pastas: [arquitetura](../arquitetura.md).

## Camadas do camera-control
| Camada | Onde está hoje |
|---|---|
| Captura de frames | `app.py` (OpenCV) |
| Percepção (detecção e rastreamento da mão) | `tracking.py` (MediaPipe) |
| Interpretação de gestos | `tracking.py` e `app.py` |
| Mapeamento para o canvas | `app.py` (caixa de desenho → canvas do perfil) |
| Transporte | `protocol.py` e `serial_client.py` (serial USB) |
| Configuração | `config.py`, `configs/default.yaml`, `configs/devices/` |

## Camadas do firmware
| Camada | Onde está hoje |
|---|---|
| Transporte (recepção de linhas) | `core/src/serial_reader.cpp` |
| Parser (formato, CRC, canvas) | `core/src/frame_parser.cpp` |
| Fila de comandos | `core/src/command_queue.cpp` |
| Desenho em framebuffer | `core/src/renderer.cpp` |
| Loop principal e estado da tela | `core/src/main.cpp` |
| Hardware da placa (pinos, display, serial, canvas, splash, espera) | `devices/<placa>/board.cpp`, atrás de `core/include/board.h` |

O núcleo (`core/`) não conhece pinos, bitmaps nem o tipo de serial: tudo isso chega pelo contrato `board.h`.

## Contratos compartilhados
- `packages/gesture-contract`: [protocolo serial v1](../../packages/gesture-contract/serial-protocol-v1.md) e [perfis de dispositivo](../../packages/gesture-contract/device-profiles.md).
- `packages/telemetry-contract` e `packages/shared-config`: reservados, ainda vazios.

## Decisões de isolamento
- O processamento pesado (visão) fica no Mac.
- O firmware só valida e desenha, com resposta em tempo real, em qualquer placa suportada.
- O protocolo é versionado: mudança incompatível cria um `v2`.
- Uma placa nova não muda o núcleo: entra como pasta em `devices/` e perfil em `configs/devices/`.
