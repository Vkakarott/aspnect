# camera-control

App Python que captura a câmera, detecta a mão com OpenCV + MediaPipe e envia o desenho para a placa pela serial, no [protocolo serial v1](../../packages/gesture-contract/serial-protocol-v1.md).

## O que faz
- Rastreia uma mão com MediaPipe (Tasks API e modelo `assets/models/hand_landmarker.task`, que já vem no repositório).
- Desenha só com o indicador esticado e os outros dedos recolhidos.
- Limita o desenho a uma caixa (ROI) com a proporção do canvas da placa escolhida em `--device`.
- Apaga com o gesto de pinça (polegar + indicador) mantido por alguns frames.
- Envia `PING`, `DRAW` e `CLEAR` pela serial, com controle de taxa para não acumular atraso.

## Setup
Use Python 3.11 (versão estável com o MediaPipe neste projeto).

```bash
cd apps/camera-control
python3.11 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements-dev.txt
```

Se o modelo sumir, baixe de novo:

```bash
curl -L -o assets/models/hand_landmarker.task \
  https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

## Executar
Só a visualização da câmera, sem placa:

```bash
cd apps/camera-control
PYTHONPATH=src .venv/bin/python -m camera_control --device heltec-v2
```

Com a placa conectada:

```bash
PYTHONPATH=src .venv/bin/python -m camera_control --device esp32c3-042 --serial-port /dev/cu.usbmodem101
```

| Opção | Uso |
|---|---|
| `--device` | Obrigatória. Placa gravada no firmware: `esp32c3-042` (canvas 72x32) ou `heltec-v2` (128x64). |
| `--serial-port` | Porta da placa (veja `pio device list`). Sem ela, o app não envia nada. |
| `--baudrate` | Padrão `115200`. |
| `--config` | YAML de configuração. Padrão: `configs/default.yaml` do app. Caminho relativo é lido a partir do diretório atual. |

Os perfis em `configs/devices/` e o modelo são encontrados a partir da pasta do app, então o comando funciona de qualquer diretório desde que `PYTHONPATH` aponte para `apps/camera-control/src`.

## Controles
- Indicador sozinho dentro da caixa: desenha.
- Pinça (polegar + indicador) por alguns frames: limpa o desenho.
- Tecla `c`: limpa manualmente.
- Tecla `q` ou `Esc`: sai.

## Ajustes (`configs/default.yaml`)
| Chave | Efeito |
|---|---|
| `gesture.pinch_clear_distance_norm` | Sensibilidade da pinça. |
| `gesture.pinch_hold_frames` | Quantos frames de pinça para limpar. |
| `gesture.min_oled_step_px` | Menor deslocamento, em pixels do canvas, para enviar um ponto novo (padrão `3`). |
| `gesture.max_draw_fps` | Máximo de `DRAW` por segundo (padrão `10`). |
| `overlay.roi_fill_ratio` | Tamanho da caixa de desenho na imagem. |
| `camera.frame_width` / `camera.frame_height` | Resolução da câmera. |
| `tracking.min_detection_confidence` / `tracking.min_tracking_confidence` | Robustez da detecção e do rastreamento. |

O tamanho do canvas não fica aqui: vem do perfil da placa em `configs/devices/<placa>.yaml`.

## Estrutura
- `src/camera_control/app.py`: loop da câmera, gestos, caixa de desenho, overlay e CLI.
- `src/camera_control/tracking.py`: landmarks da mão e regras básicas de gesto.
- `src/camera_control/protocol.py`: monta os frames do protocolo v1 e o CRC.
- `src/camera_control/serial_client.py`: conexão e envio serial para a placa.
- `src/camera_control/config.py`: carrega o YAML base e o perfil da placa.
- `configs/default.yaml`: parâmetros de câmera, tracking, gestos e overlay.
- `configs/devices/`: um perfil (canvas) por placa.

## Testes

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q
.venv/bin/ruff check src tests
```

| Arquivo | Cobre |
|---|---|
| `tests/test_protocol.py` | Frames e CRC do protocolo. |
| `tests/test_config.py` | Perfis de placa e caminhos de config e modelo. |
| `tests/test_cli.py` | CLI rodando de fora da pasta do app. |
| `tests/test_overlay.py` | Rótulo do canvas no overlay. |

Operação detalhada e problemas comuns: [`docs/runbooks/camera-control-hand-drawing.md`](../../docs/runbooks/camera-control-hand-drawing.md).
