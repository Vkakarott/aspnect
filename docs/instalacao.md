# Instalação

O que instalar antes de gravar uma placa e desenhar.

## Pré-requisitos

- [PlatformIO Core](https://docs.platformio.org/en/latest/core/installation/index.html) (comando `pio`), para compilar e gravar o firmware.
- Python 3.11, para o app da câmera.
- Uma webcam (a câmera do Mac serve).
- Uma das [placas suportadas](dispositivos.md) e um cabo USB.

## Preparar o camera-control (uma vez)

```bash
cd apps/camera-control
python3.11 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
```

O modelo `assets/models/hand_landmarker.task` já vem no repositório.

Mais detalhes (atualizar o pip, baixar o modelo de novo, opções da CLI): [README do camera-control](../apps/camera-control/README.md).
Setup do firmware no VS Code e problemas comuns: [runbook de setup do firmware](runbooks/firmware-setup.md).

## Próximo passo

[Build e gravação](build-e-gravacao.md): gravar o firmware e começar a desenhar.
