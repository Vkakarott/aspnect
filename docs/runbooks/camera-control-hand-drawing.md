# Camera Control Runbook (Hand Drawing)

## Objetivo
Documentar o módulo de câmera do projeto, responsável por capturar gesto de dedo na webcam e transmitir traços para o ESP32-C3 OLED via serial.

## Escopo implementado
- Captura de vídeo em tempo real usando OpenCV.
- Detecção de mão com MediaPipe (Tasks API com modelo `.task` local).
- Modo de desenho somente com dedo indicador.
- Área de desenho limitada por uma ROI com a proporção do canvas do dispositivo (`--device`), espelhando o canvas lógico do OLED.
- Conversão de coordenadas da ROI para espaço lógico do OLED (`x: 0..W-1`, `y: 0..H-1`; ex.: 72x32 no `esp32c3-042`, 128x64 no `heltec-v2`).
- Gesto de limpeza viável para uso contínuo: pinça entre polegar e indicador por janela de frames.
- Emissão de frames serial no protocolo v1 (`PING`, `DRAW`, `CLEAR`) com CRC XOR.
- Controle de throughput para reduzir backlog serial:
  - deadzone espacial (`min_oled_step_px`)
  - limite de taxa de desenho (`max_draw_fps`)
  - envio de ponto único por frame de desenho (o firmware conecta os traços).

## Arquitetura local
- `apps/camera-control/src/camera_control/app.py`: orquestra câmera, gestos, ROI, overlay e serial.
- `apps/camera-control/src/camera_control/tracking.py`: abstrai extração de landmarks e regras de gesto base.
- `apps/camera-control/src/camera_control/protocol.py`: monta frames do contrato serial v1.
- `apps/camera-control/src/camera_control/serial_client.py`: gerencia conexão e envio para o ESP.
- `apps/camera-control/src/camera_control/config.py`: carrega parâmetros de runtime via YAML.
- `apps/camera-control/configs/default.yaml`: defaults de câmera, tracking, gestos e overlay.

## Contrato com firmware
Referência principal:
- `packages/gesture-contract/serial-protocol-v1.md`

Comandos emitidos pelo host:
- `PING`: valida link no início da sessão.
- `DRAW`: envia segmento de traço em coordenadas do OLED.
- `CLEAR`: limpa a lousa lógica.

## Regras de interação
- Desenho ocorre apenas quando o indicador está estendido e os demais dedos estão recolhidos.
- O ponto só é válido quando está dentro da ROI.
- Limpeza ocorre por pinça sustentada por `pinch_hold_frames`.
- Cooldown de limpeza evita múltiplos `CLEAR` consecutivos por ruído.
- Frames redundantes (movimento muito pequeno) são descartados no host para preservar latência.

## Execução local
### 1) Ambiente
```bash
cd apps/camera-control
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

Observações:
- Use Python `3.11.x` para evitar incompatibilidades de pacote no MediaPipe.
- O modelo de tracking deve existir em `apps/camera-control/assets/models/hand_landmarker.task`.

### 2) Rodar sem ESP (validação visual)
```bash
cd apps/camera-control
source .venv/bin/activate
PYTHONPATH=src python -m camera_control --device heltec-v2
```

### 3) Rodar com ESP conectado
```bash
cd apps/camera-control
source .venv/bin/activate
PYTHONPATH=src python -m camera_control --device esp32c3-042 --serial-port /dev/tty.usbmodemXXXX --baudrate 115200
```

`--device` deve ser a placa gravada no firmware (perfis em `configs/devices/`).

## Ajuste fino
- `gesture.pinch_clear_distance_norm`: sensibilidade da pinça.
- `gesture.pinch_hold_frames`: tempo mínimo de pinça para limpar.
- `overlay.roi_fill_ratio`: tamanho da caixa de desenho.
- `tracking.min_detection_confidence`: robustez da detecção inicial.
- `tracking.min_tracking_confidence`: estabilidade do tracking contínuo.
- `gesture.min_oled_step_px`: menor deslocamento (em px OLED) para enviar novo ponto.
- `gesture.max_draw_fps`: frequência máxima de envio de `DRAW`.

Defaults de desempenho (atual):
- `min_oled_step_px: 3`
- `max_draw_fps: 10.0`

## Status para integração com ESP
- Lado da câmera pronto para integração serial contínua.
- Lado do firmware já possui parser serial robusto, fila de comandos e renderer de lousa para `DRAW/CLEAR`.

## Troubleshooting
- `ModuleNotFoundError` para libs instaladas:
  - confirmar ativação de `.venv` no diretório `apps/camera-control`.
- `mediapipe has no attribute solutions` ou erro de API:
  - usar stack baseada em Tasks + `hand_landmarker.task`;
  - manter Python `3.11.x`.
- `Serial write timeout: dropping frame`:
  - esperado em picos de envio;
  - cliente tenta fallback automático entre `/dev/cu.*` e `/dev/tty.*`;
  - reduzir `max_draw_fps` e/ou aumentar `min_oled_step_px`.
