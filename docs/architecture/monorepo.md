# Arquitetura do monorepo

## Visão de alto nível
1. `camera-control` captura movimento em tempo real.
2. Pipeline de visão estima trajetória/gesto.
3. Movimento é convertido em comandos de desenho padronizados.
4. Comandos são enviados ao firmware embarcado da placa escolhida (hoje `esp32c3-042` e `heltec-v2`; ver `README.md` da raiz).
5. Firmware desenha no OLED com feedback de estado.

## Camadas recomendadas (camera-control)
1. `capture`: aquisição de frames
2. `perception`: detecção/rastreamento
3. `interpretation`: semântica de gesto
4. `command-mapper`: gesto para primitives (linha, círculo, etc.)
5. `transport`: serial/BLE/Wi-Fi para ESP
6. `orchestration`: ciclo principal da aplicação

## Camadas recomendadas (firmware)
1. `transport`: recepção de comandos
2. `parser`: validação e parsing do protocolo
3. `render-core`: desenho em framebuffer
4. `display-driver`: envio ao OLED
5. `device-runtime`: estado, watchdog, métricas

Camadas 1–3 e 5 ficam em `apps/firmware/core/` (comum). O que depende da placa (pinos, construtor do display, transporte serial, canvas, splash e tela de espera) fica em `apps/firmware/devices/<nome>/board.cpp`, atrás do contrato `core/include/board.h`.

## Contratos compartilhados
- `packages/gesture-contract`: formato de comandos de gesto/desenho e perfis de dispositivo (`device-profiles.md`)
- `packages/telemetry-contract`: formato de telemetria e erro
- `packages/shared-config`: padrões de configuração entre apps

## Decisões de isolamento
- Processamento pesado fica no Mac.
- O firmware embarcado foca em renderização e resposta em tempo real, independentemente da placa ESP32 suportada.
- Contrato versionado para permitir evolução sem quebrar integração.
