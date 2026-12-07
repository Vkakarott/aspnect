# docs

Documentação do espnect. Apresentação do projeto: [README da raiz](../README.md).

## Comece por aqui
| Documento | Conteúdo |
|---|---|
| [`instalacao.md`](instalacao.md) | Pré-requisitos e preparo do camera-control |
| [`build-e-gravacao.md`](build-e-gravacao.md) | Quick start por placa, gravação do firmware, testes e builds |
| [`dispositivos.md`](dispositivos.md) | Placas suportadas, envs, canvas e serial |
| [`arquitetura.md`](arquitetura.md) | Diagrama do fluxo, tecnologias e estrutura de pastas |
| [`contribuindo.md`](contribuindo.md) | Política de branches e como adicionar uma placa |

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

## Apps e contratos
| Documento | Conteúdo |
|---|---|
| [`apps/firmware/README.md`](../apps/firmware/README.md) | Estrutura do firmware e build |
| [`apps/camera-control/README.md`](../apps/camera-control/README.md) | Setup, execução, gestos e ajustes do app Python |
| [Protocolo serial v1](../packages/gesture-contract/serial-protocol-v1.md) | Formato dos frames `PING`, `DRAW` e `CLEAR` |
| [Perfis de dispositivo](../packages/gesture-contract/device-profiles.md) | Canvas de cada placa no firmware e no host |

## Pastas reservadas
- `decisions/`: registros de decisão (ADRs). Ainda vazia.
- `diagrams/`: diagramas de fluxo e integração. Ainda vazia; o diagrama principal está em [`arquitetura.md`](arquitetura.md).
