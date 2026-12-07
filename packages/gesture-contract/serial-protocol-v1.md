# Protocolo serial v1 (host → placa)

Leva pontos de desenho do camera-control (host) para o firmware da placa, com baixa latência e parsing simples.
O protocolo é o mesmo para todas as placas; o que muda por placa é o canvas ([`device-profiles.md`](device-profiles.md)).

Implementações de referência:
- host: [`apps/camera-control/src/camera_control/protocol.py`](../../apps/camera-control/src/camera_control/protocol.py)
- firmware: [`apps/firmware/core/src/frame_parser.cpp`](../../apps/firmware/core/src/frame_parser.cpp)

## 1. Transporte
- Meio: serial por USB (USB nativo no ESP32-C3, CP2102 na Heltec V2).
- Velocidade: `115200` baud.
- Formato: texto ASCII, um frame por linha, terminado em `\n` (`\r` é ignorado).
- Tamanho máximo da linha: 255 caracteres sem o `\n`; linhas maiores são descartadas.

## 2. Canvas lógico
- O tamanho do canvas (`W x H`) vem do **perfil da placa**, não do protocolo.
- Pontos válidos: `x` em `0..W-1`, `y` em `0..H-1`.
- O host envia pontos já convertidos para esse espaço; no camera-control isso vem de `--device <placa>`.
- O firmware só soma o deslocamento físico do display da placa (`boardCanvas()` em `apps/firmware/devices/<placa>/board.cpp`).
- O v1 não negocia o canvas: host e firmware precisam usar o mesmo perfil.

## 3. Formato do frame

```text
<TIPO>|<SEQ>|<PAYLOAD>|<CRC>\n
```

| Campo | Regra |
|---|---|
| `TIPO` | `PING`, `CLEAR` ou `DRAW` |
| `SEQ` | inteiro sem sinal `0..65535`, volta a 0 depois de 65535 |
| `PAYLOAD` | `-` para `PING` e `CLEAR`; para `DRAW`, de 1 a 32 pontos `x,y` separados por `;` (sem campos vazios) |
| `CRC` | 2 dígitos hexadecimais: XOR de todos os bytes antes do último `\|` |

Exemplos (CRC conferido com o encoder do host):

```text
PING|15|-|39
CLEAR|16|-|73
DRAW|17|10,3;11,4;12,5|1A
```

## 4. Semântica
- `PING`: teste de link; não altera o canvas.
- `CLEAR`: limpa o canvas e encerra o traço atual.
- `DRAW`: desenha uma linha ligando os pontos na ordem recebida. Se já houver um traço, o último ponto anterior é ligado ao primeiro ponto novo.

## 5. Validação no firmware
O frame é descartado se:
- o formato não tiver exatamente 4 campos;
- `TIPO`, `SEQ` ou `CRC` forem inválidos;
- `PING`/`CLEAR` vierem com payload diferente de `-`;
- `DRAW` vier sem pontos, com mais de 32, com ponto mal formado ou vazio (ex.: `1,1;;2,2`) ou com ponto fora do canvas da placa.

Frame inválido é ignorado sem travar o loop nem mexer no desenho. Com `ENABLE_SERIAL_DEBUG = true` (em `apps/firmware/core/src/main.cpp`), o motivo é escrito na serial.

## 6. Desempenho
- Filas no firmware: até 4 linhas recebidas e até 4 frames válidos. Se a fila de frames lotar, o mais antigo é descartado (vale o estado mais recente).
- O host atual envia no máximo `max_draw_fps` frames `DRAW` por segundo (padrão `10`, em `apps/camera-control/configs/default.yaml`) e um ponto por frame; o firmware liga os pontos.
- O teste de stream ([`docs/runbooks/esp32-stream-validation.md`](../../docs/runbooks/esp32-stream-validation.md)) usa 20 frames/s.

## 7. Limpeza
- `CLEAR` é o único comando de limpeza.
- O host envia `CLEAR` no gesto de pinça ou na tecla `c`.

## 8. Versões
- Mudança incompatível cria um `v2`.
- Enquanto o v1 estiver ativo, os tipos e a sintaxe acima não mudam.
