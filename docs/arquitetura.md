# Arquitetura

Visão geral do fluxo e das pastas. Detalhes das camadas: [arquitetura do monorepo](architecture/monorepo.md).

## Como funciona

```mermaid
flowchart LR
    CAM["Câmera do Mac"] --> HOST["camera-control<br/>rastreia a mão e reconhece gestos"]
    HOST -->|"USB serial<br/>PING · DRAW · CLEAR"| CORE["firmware/core<br/>leitura · validação · fila · desenho"]
    CORE --> BOARD["firmware/devices/&lt;placa&gt;<br/>pinos · display · canvas"]
    BOARD --> OLED["Display OLED"]
```

1. **camera-control** (Python) captura a câmera, detecta a mão com MediaPipe e converte a ponta do indicador para coordenadas do canvas da placa.
2. **Protocolo serial v1** leva os pontos em linhas de texto com checksum (`DRAW|17|10,3;11,4|..`). Especificação: [protocolo serial v1](../packages/gesture-contract/serial-protocol-v1.md).
3. **firmware** (C++) valida cada linha, enfileira e desenha o traço no OLED. O núcleo é comum; o que muda de uma placa para outra fica na pasta dela.

Gestos: indicador esticado desenha, pinça (polegar + indicador) apaga.

## Tecnologias

`ESP32-C3` `ESP32` · `C++ / Arduino / PlatformIO` · `Python 3.11` · `OpenCV + MediaPipe` · `Protocolo serial v1`

## Estrutura do repositório

```text
apps/
  camera-control/          app Python: câmera, gestos e envio serial
    configs/default.yaml   parâmetros de câmera, tracking, gestos e overlay
    configs/devices/       um perfil (canvas) por placa
  firmware/                projeto PlatformIO, um env por placa
    core/                  código comum: serial, parser, fila, renderer, loop
    devices/<placa>/       board.cpp, assets e README da placa
    test/                  teste de stream a partir do host
packages/
  gesture-contract/        protocolo serial v1 e perfis de dispositivo
docs/
  architecture/            visão técnica
  runbooks/                setup, validação e lições aprendidas
infra/, tools/             reservados para CI, ambientes e utilitários
```
