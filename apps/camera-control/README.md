# camera-control

Responsabilidades:
- Captura da câmera do Mac
- Processamento de imagem e rastreamento de movimento
- Mapeamento de gestos para comandos de desenho
- Envio dos comandos para o ESP32-C3

Estrutura interna:
- `src/`: módulos da aplicação
- `tests/`: testes automatizados
- `configs/`: parâmetros de câmera, thresholds e tuning
- `assets/calibration/`: artefatos de calibração
- `assets/gestures/`: referência de movimentos/gestos
- `data/raw/`: gravações brutas de captura
- `data/processed/`: dados transformados para análise
- `logs/`: logs locais de execução
- `notebooks/`: experimentos e validações visuais

Ambiente Python:
- `apps/camera-control/.venv`

Setup do ambiente:
```bash
cd apps/camera-control
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```
