# espnect monorepo

Monorepo para dois blocos principais:
- `apps/camera-control`: captura da câmera do Mac, visão computacional e interpretação de gestos/movimentos.
- `apps/esp32-c3-oled`: firmware da primeira aplicação embarcada, agora estendido para também suportar a placa `Heltec WiFi LoRa 32 V2` baseada em ESP32.

## Objetivo da arquitetura
Separar claramente:
- aquisição e processamento de movimento (Mac)
- renderização e controle embarcado (família ESP32, começando no ESP32-C3 e evoluindo para Heltec)
- contrato de comunicação entre os dois lados

## Evolução do projeto
A base inicial do projeto foi validada com um firmware para `ESP32-C3` com OLED.
A branch atual expande essa primeira aplicação para manter o mesmo fluxo de desenho por serial, mas com suporte à `Heltec WiFi LoRa 32 V2`.
Essa extensão preserva o protocolo e a integração com `camera-control`, reduzindo o custo de migração entre placas.

## Hardware atual de referência
- Placa alvo: `Heltec WiFi LoRa 32 V2`
- MCU: `ESP32`
- USB-serial onboard: `CP2102`
- Rádio LoRa na ficha técnica: `SX1276/SX1278`
- Display onboard: OLED `0.96"` com resolução `128x64`

Observação:
- A Heltec informa que o código da `V2` não é compatível com a `V3`, pois o MCU é diferente.

## Organização de ambientes (`venv`)
- Python principal em `apps/camera-control/.venv`.
- Ferramentas globais de desenvolvimento no nível do monorepo (sem `venv` compartilhado para runtime).
- Pastas de ambiente virtual não versionadas.

## Pastas-chave
- `apps/`: aplicações finais (visão + firmware)
- `packages/`: contratos e configurações compartilhadas
- `infra/`: automação de ambiente e CI
- `tools/`: utilitários de calibração, flash e suporte
- `docs/`: arquitetura, decisões e operação
