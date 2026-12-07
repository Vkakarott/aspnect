# Passo a passo de implementação do firmware (histórico)

> Nota: guia histórico do MVP, escrito para o ESP32-C3 + OLED 0.42" (canvas 72x32, deslocamento 28/26). Os caminhos e valores abaixo são da época.
> Hoje o firmware fica em [`apps/firmware`](../../apps/firmware/README.md) (`core/` comum + `devices/<placa>/`) e o canvas é de cada placa: veja [`device-profiles.md`](../../packages/gesture-contract/device-profiles.md).

Este guia separa a implementação real em etapas pequenas.
Você já validou boot/upload/OLED, então aqui começa o caminho de produto.

## Etapa 1: Congelar contrato serial (feito neste passo)
- Ler `packages/gesture-contract/serial-protocol-v1.md`.
- Não codar parser antes de congelar esse formato.
- Meta: Mac e ESP falam exatamente a mesma linguagem.

## Etapa 2: Estruturar firmware em módulos
No `firmware/src` (hoje `apps/firmware/core/src`), separar responsabilidades:
- `serial_reader`: acumula bytes até `\n`.
- `frame_parser`: valida gramática/CRC e vira comando interno.
- `renderer`: aplica `CLEAR` e `DRAW` no canvas.
- `runtime`: loop principal e fila curta de comandos.

Por que isso no ESP:
- Facilita debugar cada parte separadamente.
- Evita parser quebrar render e vice-versa.

## Etapa 3: Implementar leitura serial não bloqueante
Objetivo:
- Ler bytes continuamente sem travar o `loop`.
- Quando detectar `\n`, publicar uma linha completa para o parser.

Critério de pronto:
- Com dados inválidos/fragmentados, firmware não trava.
- Logs mostram linhas completas recebidas.

## Etapa 4: Implementar parser v1
Objetivo:
- Converter linha em comando interno: `PING`, `CLEAR`, `DRAW(points[])`.
- Rejeitar linha inválida sem quebrar loop.

Checklist parser:
- Split por `|` em 4 partes.
- Validar `TYPE`.
- Validar `SEQ` numérico.
- Calcular/validar `CRC`.
- Para `DRAW`, parsear pontos `x,y` e validar faixa `72x32`.

Critério de pronto:
- Parser aceita exemplos válidos e rejeita inválidos previsivelmente.

## Etapa 5: Implementar render tipo lousa
Objetivo:
- Canvas persistente no display.
- `CLEAR` limpa.
- `DRAW` conecta pontos em sequência.

Detalhes práticos:
- Trabalhar em coordenada lógica `72x32`.
- Aplicar offset físico calibrado na hora de desenhar (`+28`, `+26`).
- Guardar último ponto desenhado para continuidade entre frames.

Critério de pronto:
- Sequência de `DRAW` forma um traço contínuo.
- `CLEAR` sempre zera a lousa.

## Etapa 6: Integrar fila curta e política de atraso
Objetivo:
- Evitar backlog e latência crescente.

Regras:
- Fila pequena (2-4).
- Se lotar, descartar mais antigo.
- Renderizar sempre o frame mais atual possível.

Critério de pronto:
- Sob carga, desenho continua responsivo (mesmo com perda controlada).

## Etapa 7: Teste com host fake antes da câmera
Objetivo:
- Validar protocolo sem complexidade de visão.

Procedimento:
- Script simples no Mac envia `DRAW` e `CLEAR`.
- Verificar fluidez e estabilidade por 10 minutos.

Critério de pronto:
- Sem reset, sem lock, sem corrupção visível de frame.

## Etapa 8: Acoplar OpenCV/MediaPipe
Objetivo:
- Trocar host fake por pipeline real da câmera.

Regras no host:
- Converter ROI para `72x32`.
- Filtrar jitter (suavização + deadzone).
- Enviar `DRAW` na taxa 20-30 FPS.

Critério de pronto:
- Movimento do dedo reflete na lousa com latência baixa e estável.

## Ordem recomendada de commits
1. `feat(esp): add serial line reader`
2. `feat(esp): add protocol v1 parser with crc validation`
3. `feat(esp): add whiteboard renderer for draw/clear frames`
4. `feat(esp): add bounded command queue and drop-oldest policy`
5. `test(esp): add host serial smoke test script`
