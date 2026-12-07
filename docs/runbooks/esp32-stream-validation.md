# ESP32 Stream Validation (10 min)

Objetivo: validar estabilidade da recepção serial + render contínuo no OLED.

## Pré-requisitos
- Firmware ESP atualizado e em execução.
- Porta serial conhecida (ex.: `/dev/cu.usbmodem101`).
- Python com `pyserial` instalado no host.

Para a `Heltec WiFi LoRa 32 V2`:
- a porta pode não ser `/dev/cu.usbmodem101`, porque a placa usa USB-serial `CP2102`;
- confirme o device atual antes de rodar o smoke test.

## Comando
```bash
cd apps/firmware
# ESP32-C3 + OLED 0.42"
automation=false python3 test/host_stream_smoke.py --port /dev/cu.usbmodem101 --seconds 600 --fps 20 --width 72 --height 32
# Heltec WiFi LoRa 32 V2
automation=false python3 test/host_stream_smoke.py --port /dev/cu.usbserial-XXXX --seconds 600 --fps 20 --width 128 --height 64
```

`--width`/`--height` precisam ser o canvas da placa gravada (`packages/gesture-contract/device-profiles.md`).

## O que observar
Com o firmware padrão (logs serial desligados):
- O traço continua aparecendo no OLED durante todo o teste e é apagado a cada `CLEAR`.
- O display não congela nem volta para o splash sozinho (isso indicaria reset).
- Nenhum reset inesperado durante os 10 minutos.

Para ver contadores, recompilar com logs ligados (`ENABLE_SERIAL_DEBUG = true` em `apps/firmware/core/src/main.cpp`) e abrir o Serial Monitor (`pio device monitor -b 115200`):
- Mensagens `run: DRAW`, `run: CLEAR`, `run: PING` sem travamentos.
- `dropped=` deve ficar baixo e estável.
- Atenção: os logs disputam a mesma porta serial com o stream e logs no caminho crítico já prejudicaram a performance (`docs/runbooks/lessons-learned-esp-camera.md`); use só para diagnóstico.

## Critério de aprovado
- Sem reboot/lock do ESP.
- Display continua responsivo até o fim do teste.
- Não há degradação progressiva de latência visível.

## Ajustes rápidos se falhar
- Reduzir `--fps` (ex.: de 20 para 15).
- Aumentar `minStepPx` no renderer para `2`.
- Rever qualidade do cabo USB e energia da porta.
- Confirmar que a placa testada e mesmo a `Heltec WiFi LoRa 32 V2`, e nao a `V3`.
