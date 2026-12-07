# Contribuindo

## Branches

| Branch | Uso |
|---|---|
| `main` | Código comum + todas as placas suportadas + docs. Sempre compila para todos os envs. |
| `device/<placa>` | Trabalho em andamento numa placa (portar, calibrar). Volta para a `main` quando estável. |
| `feat/…`, `fix/…`, `refactor/…`, `docs/…` | Mudanças no código comum ou na documentação. |
| branches de demonstração (ex.: `love`) | Conteúdo fora do produto; não entram na `main`. |

Se uma mudança numa `device/<placa>` mexe em `core/`, `camera-control/` ou `gesture-contract/`, ela vai numa branch própria para a `main`. Motivação, regras de integração e histórico: [estratégia de branches](estrategia-branches.md).

## Como adicionar uma placa

1. Criar `apps/firmware/devices/<placa>/board.cpp` implementando [`core/include/board.h`](../apps/firmware/core/include/board.h): canvas, serial, display, splash e tela de espera.
2. Adicionar `[env:<placa>]` em [`apps/firmware/platformio.ini`](../apps/firmware/platformio.ini) com `build_src_filter = ${env.build_src_filter} +<devices/<placa>/>`.
3. Criar `apps/camera-control/configs/devices/<placa>.yaml` com o mesmo canvas do firmware.
4. Registrar a placa em [`device-profiles.md`](../packages/gesture-contract/device-profiles.md) e na tabela de [dispositivos](dispositivos.md).
5. Escrever `apps/firmware/devices/<placa>/README.md` (pinos, calibração, particularidades).
6. Conferir com `pio run` (todas as placas) e os testes do camera-control (veja [build e gravação](build-e-gravacao.md#testes-e-builds)).
