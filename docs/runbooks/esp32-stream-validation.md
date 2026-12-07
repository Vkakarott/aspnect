# Validação de stream serial (10 min)

Objetivo: validar a estabilidade da recepção serial e do desenho contínuo no OLED, sem câmera.
O script [`test/host_stream_smoke.py`](../../apps/firmware/test/host_stream_smoke.py) envia `DRAW`, `PING` (a cada 50 frames) e `CLEAR` (a cada 200 frames) com pontos aleatórios.

## Pré-requisitos
- Firmware atualizado e gravado na placa.
- Porta serial conhecida (`pio device list`).
- `pyserial` instalado; o `.venv` do camera-control já tem.

## Comando
No diretório `apps/firmware`:

```bash
# ESP32-C3 + OLED 0.42"
../camera-control/.venv/bin/python test/host_stream_smoke.py \
  --port /dev/cu.usbmodem101 --seconds 600 --fps 20 --width 72 --height 32

# Heltec WiFi LoRa 32 V2
../camera-control/.venv/bin/python test/host_stream_smoke.py \
  --port /dev/cu.usbserial-XXXX --seconds 600 --fps 20 --width 128 --height 64
```

`--width` e `--height` precisam ser o canvas da placa gravada ([`device-profiles.md`](../../packages/gesture-contract/device-profiles.md)).

## O que observar
Com o firmware padrão (logs desligados):
- O traço aparece no OLED durante todo o teste e é apagado a cada `CLEAR` (a cada 10 s, com 20 fps).
- Na Heltec, a tela de espera (logo) pode aparecer por um instante logo depois de cada `CLEAR`; isso é normal.
- A placa não reinicia: um reset aparece como tela apagada seguida do splash, fora do momento de um `CLEAR`.

Para ver contadores, ligue `ENABLE_SERIAL_DEBUG = true` em `apps/firmware/core/src/main.cpp`, regrave e abra o monitor (`pio device monitor -b 115200`):
- mensagens `run: DRAW`, `run: CLEAR` e `run: PING` sem travar;
- `dropped=` baixo e estável.

Atenção: os logs usam a mesma porta do stream e já prejudicaram a performance no passado ([lições aprendidas](lessons-learned-esp-camera.md)). Use só para diagnóstico e desligue depois.

## Critério de aprovação
- A placa não reinicia nem trava.
- O display responde até o fim do teste.
- A latência não piora com o tempo.

## Se falhar
- Reduza `--fps` (ex.: de 20 para 15).
- Aumente o passo mínimo do renderer (último campo de `RendererConfig` em `apps/firmware/core/src/main.cpp`, hoje `1`) para `2`.
- Troque o cabo USB ou a porta (qualidade e energia).
- Na Heltec, confirme que a placa é mesmo a V2, e não a V3.
