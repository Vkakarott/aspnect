# Build e gravação

Como gravar o firmware em cada placa, ligar o app da câmera e rodar os testes.
Antes, faça a [instalação](instalacao.md).

## Quick start por placa

### ESP32-C3 + OLED 0.42"

```bash
cd apps/firmware
pio run -e esp32c3_042 -t upload

cd ../camera-control
PYTHONPATH=src .venv/bin/python -m camera_control --device esp32c3-042 --serial-port /dev/cu.usbmodem101
```

### Heltec WiFi LoRa 32 V2

```bash
cd apps/firmware
pio run -e heltec_v2 -t upload

cd ../camera-control
PYTHONPATH=src .venv/bin/python -m camera_control --device heltec-v2 --serial-port /dev/cu.usbserial-XXXX
```

## Dicas

- Use `pio device list` para descobrir a porta.
- O `--device` precisa ser a mesma placa gravada no firmware: é ele que define o tamanho do canvas. Veja os valores em [dispositivos](dispositivos.md).
- Sem `--serial-port`, o app abre só a visualização da câmera.

## Testes e builds

A partir da raiz do repositório:

```bash
(cd apps/firmware && pio run)                                          # compila todas as placas
(cd apps/camera-control && PYTHONPATH=src .venv/bin/python -m pytest -q)
```

## Mais detalhes

- [README do firmware](../apps/firmware/README.md): comandos do PlatformIO, estrutura e flags de diagnóstico.
- [Runbook de setup do firmware](runbooks/firmware-setup.md): `platformio.ini`, portas no macOS e problemas comuns.
- [Runbook do camera-control](runbooks/camera-control-hand-drawing.md): operar e ajustar o app da câmera.
- [Teste de stream](runbooks/esp32-stream-validation.md): validação serial de 10 minutos.
