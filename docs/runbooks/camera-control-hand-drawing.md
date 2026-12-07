# Runbook do camera-control (desenho com a mão)

## Objetivo
Operar o módulo de câmera: capturar o gesto do dedo na webcam e transmitir o traço para a placa pela serial.
Setup e opções da CLI: [`apps/camera-control/README.md`](../../apps/camera-control/README.md).

## O que está implementado
- Captura de vídeo em tempo real com OpenCV.
- Detecção da mão com MediaPipe (Tasks API, modelo `.task` local).
- Desenho só com o indicador esticado.
- Caixa de desenho (ROI) com a proporção do canvas da placa (`--device`).
- Conversão da posição na caixa para o canvas da placa (`x: 0..W-1`, `y: 0..H-1`; 72x32 no `esp32c3-042`, 128x64 no `heltec-v2`).
- Gesto de limpeza: pinça entre polegar e indicador mantida por alguns frames.
- Envio de `PING`, `DRAW` e `CLEAR` no [protocolo v1](../../packages/gesture-contract/serial-protocol-v1.md), com CRC XOR.
- Controle de taxa para não acumular atraso na serial:
  - deslocamento mínimo (`gesture.min_oled_step_px`);
  - taxa máxima de desenho (`gesture.max_draw_fps`);
  - um ponto por frame `DRAW` (o firmware liga os pontos).

## Arquitetura
| Arquivo | Papel |
|---|---|
| `src/camera_control/app.py` | Orquestra câmera, gestos, caixa de desenho, overlay e serial. |
| `src/camera_control/tracking.py` | Landmarks da mão e regras básicas de gesto. |
| `src/camera_control/protocol.py` | Monta os frames do protocolo v1. |
| `src/camera_control/serial_client.py` | Conexão e envio para a placa. |
| `src/camera_control/config.py` | Carrega o YAML base e o perfil da placa. |
| `configs/default.yaml` | Padrões de câmera, tracking, gestos e overlay. |
| `configs/devices/<placa>.yaml` | Canvas de cada placa. |

## Comandos enviados
- `PING`: testa o link no início da sessão.
- `DRAW`: envia o ponto atual do traço, em coordenadas do canvas.
- `CLEAR`: limpa o desenho (pinça ou tecla `c`).

## Regras de interação
- Só desenha com o indicador esticado e os outros dedos recolhidos.
- O ponto só vale dentro da caixa de desenho.
- A limpeza exige pinça mantida por `gesture.pinch_hold_frames`.
- Um intervalo de espera (`gesture.clear_cooldown_frames`) evita vários `CLEAR` seguidos por ruído.
- Movimentos muito pequenos são descartados no host para manter a latência baixa.

## Execução
No diretório `apps/camera-control`, com o `.venv` criado:

```bash
# só visualização
PYTHONPATH=src .venv/bin/python -m camera_control --device heltec-v2

# com a placa conectada
PYTHONPATH=src .venv/bin/python -m camera_control --device esp32c3-042 --serial-port /dev/cu.usbmodem101
```

`--device` precisa ser a placa gravada no firmware.

## Ajuste fino
| Chave | Efeito | Padrão |
|---|---|---|
| `gesture.pinch_clear_distance_norm` | Sensibilidade da pinça | `0.05` |
| `gesture.pinch_hold_frames` | Frames de pinça para limpar | `8` |
| `gesture.min_oled_step_px` | Menor deslocamento (pixels do canvas) para enviar ponto | `3` |
| `gesture.max_draw_fps` | Máximo de `DRAW` por segundo | `10.0` |
| `overlay.roi_fill_ratio` | Tamanho da caixa de desenho | `0.78` |
| `tracking.min_detection_confidence` | Robustez da detecção inicial | `0.6` |
| `tracking.min_tracking_confidence` | Estabilidade do rastreamento | `0.6` |

## Problemas comuns
- **`ModuleNotFoundError: camera_control`:** rode com `PYTHONPATH=src` (ou o caminho até `apps/camera-control/src`).
- **`ModuleNotFoundError` de outras libs:** use o Python do `.venv` (`.venv/bin/python`).
- **`mediapipe has no attribute solutions` ou erro de API:** o projeto usa a Tasks API com `hand_landmarker.task`; mantenha Python 3.11.
- **Modelo não encontrado:** confira `apps/camera-control/assets/models/hand_landmarker.task` (o README do app tem o comando para baixar).
- **`Serial write timeout: dropping frame`:**
  - esperado em picos de envio;
  - o cliente tenta alternar sozinho entre `/dev/cu.*` e `/dev/tty.*`;
  - reduza `gesture.max_draw_fps` ou aumente `gesture.min_oled_step_px`.
- **O traço não aparece na placa:** confira se o `--device` é a placa gravada; pontos fora do canvas são descartados pelo firmware.
