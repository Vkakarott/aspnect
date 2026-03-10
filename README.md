# espnect monorepo

Monorepo para dois blocos principais:
- `apps/camera-control`: captura da câmera do Mac, visão computacional e interpretação de gestos/movimentos.
- `apps/esp32-c3-oled`: firmware do ESP32-C3 com display OLED para desenhar formas recebidas.

## Objetivo da arquitetura
Separar claramente:
- aquisição e processamento de movimento (Mac)
- renderização e controle embarcado (ESP32-C3)
- contrato de comunicação entre os dois lados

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
