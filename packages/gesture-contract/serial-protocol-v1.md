# Serial Protocol v1 (Mac -> dispositivo OLED)

Objetivo: transportar pontos de desenho com baixa latência e parsing simples no firmware.

## 1) Transporte
- Meio: USB Serial.
- Baud rate: `115200` (v1).
- Formato de frame: texto ASCII, uma linha por frame (`\n` como delimitador).
- Charset: ASCII.

## 2) Canvas lógico
- O tamanho do canvas (`W x H`) é definido pelo **perfil do dispositivo**, não pelo protocolo. Tabela: `device-profiles.md`.
- Limites válidos:
  - `x`: `0..W-1`
  - `y`: `0..H-1`
- O host (Mac) deve enviar pontos já convertidos para esse espaço; no camera-control isso vem de `--device <nome>`.
- O firmware aplica apenas o offset físico do display da placa (`boardCanvas()` em `apps/firmware/devices/<nome>/board.cpp`).
- Host e firmware precisam usar o mesmo perfil; o protocolo v1 não negocia o canvas.

## 3) Gramática dos frames
Formato geral:
`<TYPE>|<SEQ>|<PAYLOAD>|<CRC>\n`

- `TYPE`: `PING`, `CLEAR`, `DRAW`
- `SEQ`: inteiro sem sinal (`0..65535`, wrap permitido)
- `PAYLOAD`:
  - `PING`: `-`
  - `CLEAR`: `-`
  - `DRAW`: lista de pontos `x,y;x,y;...` (1 a 32 pontos)
- `CRC`: checksum hexadecimal de 2 dígitos (XOR de todos os bytes antes do último `|`)

Exemplos:
- `PING|15|-|A4`
- `CLEAR|16|-|5F`
- `DRAW|17|10,3;11,4;12,5|9C`

## 4) Semântica
- `PING`: health-check de link; não altera canvas.
- `CLEAR`: limpa toda a lousa.
- `DRAW`: desenha polilinha conectando os pontos na ordem recebida.

Regra de continuidade do traço:
- Se houver ponto anterior persistido, conectar último ponto anterior ao primeiro ponto novo.
- Conectar também todos os pontos do frame entre si.

## 5) Validação no ESP
Descartar frame se:
- `TYPE` inválido.
- `SEQ` inválido.
- `CRC` inválido.
- `DRAW` com ponto fora do canvas do dispositivo (`W x H`).
- `DRAW` sem pontos.

Comportamento em erro:
- Ignorar frame inválido.
- Registrar contador de erro local (telemetria serial opcional).
- Não bloquear renderização por erro de parse.

## 6) Regras de performance (v1)
- Taxa alvo de envio: `20-30` frames/s.
- Máximo de pontos por `DRAW`: `32`.
- Fila de entrada no ESP: curta (`2-4` frames).
- Se fila lotar: descartar frame mais antigo (priorizar estado atual).

## 7) Comando de limpeza de frame
- `CLEAR` é o frame de limpeza oficial.
- Host deve enviar `CLEAR` para reiniciar a lousa ao trocar contexto de gesto/sessão.

## 8) Evolução de versão
- Mudanças incompatíveis devem criar `v2`.
- Enquanto v1 estiver ativa, manter compatibilidade de `TYPE` e sintaxe.
