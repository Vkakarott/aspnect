# Camera Control Runbook (Hand Drawing)

## Objetivo
Documentar o módulo de câmera do projeto, responsável por capturar gesto de dedo na webcam e transmitir traços para o ESP32-C3 OLED via serial.

## Escopo implementado
- Captura de vídeo em tempo real usando OpenCV.
- Detecção de mão com MediaPipe Hands.
- Modo de desenho somente com dedo indicador.
- Área de desenho limitada por uma ROI com proporção `72x32` para espelhar o canvas lógico do OLED.
- Conversão de coordenadas da ROI para espaço lógico do OLED (`x: 0..71`, `y: 0..31`).
- Gesto de limpeza viável para uso contínuo: pinça entre polegar e indicador por janela de frames.
- Emissão de frames serial no protocolo v1 (`PING`, `DRAW`, `CLEAR`) com CRC XOR.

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

## Execução local
### 1) Ambiente
```bash
cd apps/camera-control
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

### 2) Rodar sem ESP (validação visual)
```bash
cd apps/camera-control
source .venv/bin/activate
PYTHONPATH=src python -m camera_control
```

### 3) Rodar com ESP conectado
```bash
cd apps/camera-control
source .venv/bin/activate
PYTHONPATH=src python -m camera_control --serial-port /dev/tty.usbmodemXXXX --baudrate 115200
```

## Ajuste fino
- `gesture.pinch_clear_distance_norm`: sensibilidade da pinça.
- `gesture.pinch_hold_frames`: tempo mínimo de pinça para limpar.
- `overlay.roi_fill_ratio`: tamanho da caixa de desenho.
- `tracking.min_detection_confidence`: robustez da detecção inicial.
- `tracking.min_tracking_confidence`: estabilidade do tracking contínuo.

## Status para integração com ESP
- Lado da câmera pronto para integração serial contínua.
- Lado do firmware já possui parser serial robusto, fila de comandos e renderer de lousa para `DRAW/CLEAR`.
