# docs

Documentação do espnect. Visão geral e quick start: [README da raiz](../README.md).

## Arquitetura e decisões
| Documento | Conteúdo |
|---|---|
| [`architecture/monorepo.md`](architecture/monorepo.md) | Camadas do host e do firmware, contratos compartilhados |
| [`estrategia-branches.md`](estrategia-branches.md) | Política de branches e organização por placa (aplicada) |
| [`revisao-device-profiles.md`](revisao-device-profiles.md) | Revisão do Codex da refatoração por placa (NO-GO em `9431567`, achados corrigidos até `6cb27af`) |

## Runbooks
| Runbook | Quando usar |
|---|---|
| [`runbooks/firmware-setup.md`](runbooks/firmware-setup.md) | Instalar, compilar e gravar o firmware de qualquer placa |
| [`runbooks/camera-control-hand-drawing.md`](runbooks/camera-control-hand-drawing.md) | Operar e ajustar o app da câmera |
| [`runbooks/esp32-stream-validation.md`](runbooks/esp32-stream-validation.md) | Teste de stream serial de 10 minutos |
| [`runbooks/lessons-learned-esp-camera.md`](runbooks/lessons-learned-esp-camera.md) | Lições aprendidas e o ganho de cada correção |
| [`runbooks/mvp-task-tracker.md`](runbooks/mvp-task-tracker.md) | Status das entregas |
| [`runbooks/esp32-firmware-implementation-steps.md`](runbooks/esp32-firmware-implementation-steps.md) | Passo a passo original do MVP (histórico) |

## Contratos
- [Protocolo serial v1](../packages/gesture-contract/serial-protocol-v1.md)
- [Perfis de dispositivo](../packages/gesture-contract/device-profiles.md)

## Pastas reservadas
- `decisions/`: registros de decisão (ADRs). Ainda vazia.
- `diagrams/`: diagramas de fluxo e integração. Ainda vazia; o diagrama principal está no README da raiz.
