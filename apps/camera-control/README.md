# camera-control

Aplicação Python para capturar a câmera, detectar mão com OpenCV + MediaPipe e enviar desenho para o ESP32-C3 via serial.

## O que já está implementado
- Inicialização e loop da câmera.
- Rastreamento de mão (1 mão) com MediaPipe.
- Caixa de desenho (ROI) com aspecto do OLED `72x32`.
- Desenho somente com dedo indicador (outros dedos recolhidos).
- Gesto de apagar implementável: pinça (polegar + indicador) por alguns frames.
- Envio serial no protocolo `packages/gesture-contract/serial-protocol-v1.md` (`PING`, `DRAW`, `CLEAR`).

## Estrutura interna
- `src/camera_control/app.py`: loop principal da câmera + overlay + gestos.
- `src/camera_control/tracking.py`: extração dos landmarks da mão.
- `src/camera_control/protocol.py`: encoder do protocolo serial v1 e CRC.
- `src/camera_control/serial_client.py`: cliente serial para o ESP32-C3.
- `configs/default.yaml`: parâmetros de câmera, tracking, ROI e gesto.
- `tests/test_protocol.py`: teste básico do protocolo.

## Setup
Recomendado:
- Python `3.11.x` (compatível com `mediapipe==0.10.14` e API `mp.solutions` usada neste projeto).

```bash
cd apps/camera-control
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

## Executar
Sem serial (somente visual):
```bash
cd apps/camera-control
source .venv/bin/activate
PYTHONPATH=src python -m camera_control
```

Com serial para o ESP32:
```bash
cd apps/camera-control
source .venv/bin/activate
PYTHONPATH=src python -m camera_control --serial-port /dev/tty.usbmodemXXXX --baudrate 115200
```

## Controles e gestos
- `Indicador sozinho` dentro da caixa: desenha.
- `Pinça` (polegar + indicador) por alguns frames: limpa desenho.
- Tecla `c`: limpa manualmente.
- Tecla `q` ou `Esc`: sair.

## Ajustes úteis
- Trocar sensibilidade da pinça: `gesture.pinch_clear_distance_norm`.
- Exigir mais/menos tempo para apagar: `gesture.pinch_hold_frames`.
- Aumentar/reduzir área da caixa: `overlay.roi_fill_ratio`.
- Trocar resolução da câmera: `camera.frame_width` / `camera.frame_height`.
