# Revisão de refactor/device-profiles

Parecer: **NO-GO no SHA `9431567d7dc2af3078a2e95036cf406cefab146f`**.

Base: `main` em `7381659`. Revisão feita em 2026-12-07 pelo Codex, somente leitura do código. Este relatório é a única alteração de arquivo solicitada; não houve commit, merge, push, upload nem acesso à placa.

O bloqueio identificado é a regressão de descoberta dos perfis no camera-control (achado 1). Não encontrei P0/P1 nem regressão no hardware configurado para as duas placas. Os problemas herdados estão identificados separadamente e não são atribuídos à refatoração como novos defeitos.

## Achados por gravidade

### 1. P2 — CLI deixa de aceitar qualquer dispositivo fora do diretório da aplicação (novo)

Local: `apps/camera-control/src/camera_control/app.py:18`, `:102` e `:112`.

`DEVICES_DIR = Path("configs/devices")` é resolvido contra o diretório de trabalho. Como os nomes encontrados viram as únicas escolhas de um argumento obrigatório, iniciar pela raiz do monorepo resulta em `--device {}` e rejeita tanto `esp32c3-042` quanto `heltec-v2`. Passar `--config` com caminho válido ou absoluto não resolve: a falha ocorre no argparse, antes de carregar esse arquivo.

Reprodução executada a partir da raiz, sem câmera nem serial:

```bash
PYTHONPATH=apps/camera-control/src apps/camera-control/.venv/bin/python \
  -m camera_control --device esp32c3-042 \
  --config apps/camera-control/configs/default.yaml
```

Resultado: saída 2, `invalid choice: 'esp32c3-042' (choose from )`.

Antes, um chamador podia fornecer configuração própria por `--config` (inclusive caminho absoluto do modelo) sem essa barreira no parser. Agora launchers, IDEs e scripts com outro diretório de trabalho precisam mudar de diretório para conseguir escolher um dispositivo. O fluxo documentado com `cd apps/camera-control` funciona, o que limita o impacto.

Correção sugerida: ancorar o diretório dos perfis distribuídos na localização da aplicação, usando a mesma referência para listar e abrir o YAML. Preservar a semântica de caminhos de configuração fornecidos pelo usuário. Verificar a CLI também a partir da raiz do monorepo.

### 2. P2 — Diagnóstico de RX modifica o desenho, inclusive em PING e frame inválido (herdado)

Local: `apps/firmware/core/src/main.cpp:13`, `:22`, `:44` e `:56`.

`ENABLE_RX_VISUAL_DIAG` continua ligado. Antes de validar cada linha, o core alterna o pixel lógico `(0,0)`; depois de validar, alterna `(1,0)`. Quando o estado alterna para zero, o pixel desenhado é apagado. Isso viola a semântica de PING não modificar o canvas e de ignorar frames inválidos sem efeito visual.

Reprodução com o core real e framebuffer simulado: desenhar `(0,0)`, enfileirar duas linhas PING válidas e observar que o pixel fica apagado. Na Heltec são os pixels físicos `(0,0)`/`(1,0)`; no C3, `(28,26)`/`(29,26)`.

O comportamento já existia na main do C3 e na branch Heltec de origem. A nova proteção contra animação de espera funciona, mas não protege esses dois pixels contra o diagnóstico. É uma pendência herdada, não uma regressão nova da extração para core.

Correção sugerida: desligar o diagnóstico no fluxo normal ou colocá-lo em um canal visual que preserve o conteúdo do canvas. Não encontrei arquivo, bitmap, pinagem ou backend serial específico de placa vazando para o core; este diagnóstico é lógica genérica herdada, embora inadequada ao framebuffer do produto.

### 3. P3 — Overlay exibe a resolução da ROI como se fosse a do OLED (novo contra main)

Local: `apps/camera-control/src/camera_control/app.py:85`.

O rótulo `ROI OLED {roi.width}x{roi.height}` usa pixels da imagem da câmera, não as dimensões do perfil. Com o frame padrão 1280x720, reproduzi `ROI OLED 998x443` para o C3 e `ROI OLED 998x499` para a Heltec, embora os canvases sejam 72x32 e 128x64. Isso dificulta conferir visualmente a escolha da placa.

O mapeamento em si está correto: os cantos da ROI foram convertidos para `(0,0)`/`(71,31)` no C3 e `(0,0)`/`(127,63)` na Heltec. O defeito é no texto do overlay, trazido da linha Heltec e agora aplicado também ao C3.

Correção sugerida: passar as dimensões do perfil ao overlay, ou identificar explicitamente que esses números representam a ROI em pixels da câmera.

### 4. P3 — Parser aceita pontos vazios entre separadores (herdado)

Local: `apps/firmware/core/src/frame_parser.cpp:89` e `:120`.

`strtok_r` ignora campos vazios. Com checksum correto, um DRAW cujo payload é `1,1;;2,2` é aceito como dois pontos, embora a gramática exija uma lista de pares `x,y` separados por ponto e vírgula. Separadores nas extremidades também são ignorados. Confirmei a aceitação no teste nativo.

O uso de `strtok_r` é idêntico ao da main; não é causado pelo canvas parametrizado. O host distribuído não emite esse formato.

Correção sugerida: se a validação estrita da gramática for desejada, rejeitar tokens vazios antes da tokenização ou usar um parser que preserve campos vazios.

### 5. P3 — Runbook exige logs que o firmware não emite por padrão (herdado)

Local: `docs/runbooks/esp32-stream-validation.md:26` e `:27`; configuração efetiva em `apps/firmware/core/src/main.cpp:12`.

O procedimento pede observar mensagens `run: DRAW/CLEAR/PING` e `dropped=`, mas `ENABLE_SERIAL_DEBUG = false` remove essas saídas do fluxo normal. Quem seguir o procedimento não terá as evidências descritas. O desencontro já existia antes e foi preservado no runbook atualizado para os dois dispositivos.

Correção sugerida: documentar explicitamente a necessidade de habilitar o debug e recompilar para observar esses campos, ou ajustar o critério de observação ao firmware padrão.

## Comparação de comportamento e isolamento

| Área | Resultado |
|---|---|
| C3 — pinos | SDA 5 e SCL 6 preservados; U8g2 sem pino de reset. |
| C3 — canvas | 72x32, offset físico (28,26), preservados no parser e renderer. |
| C3 — serial | HWCDC/USBSerial, 115200, espera inicial de 150 ms e flags USB MODE=1/CDC_ON_BOOT=0 preservados. |
| C3 — boot | O quadro de calibração agora permanece após setup. Na main, drawStartupFrame vinha antes de rendererInit, que limpava e transmitia o buffer. A nova ordem init → splash corrige esse apagamento. Primeiro DRAW remove o quadro; CLEAR limpa e o idle do C3 não o redesenha. |
| Heltec — pinos e reset | SDA 4, SCL 15, RST 16; pulso LOW 50 ms → HIGH 50 ms antes da inicialização preservado da branch de origem. Construtor U8g2 continua recebendo RST 16. |
| Heltec — canvas e serial | 128x64 sem offset; Serial via CP2102 a 115200; I2C configurado para 400 kHz, como na origem. |
| Heltec — splash | Bitmap isolado em devices/heltec-v2/assets/triunfo_logo.h e idêntico byte a byte ao da device/heltech-display. |
| Espera | g_canvasHasDrawing só permite boardTickIdle enquanto não há desenho. Primeiro DRAW limpa o splash e marca desenho presente; ausência de frames ou PING não reabilitam a animação. CLEAR volta à espera. Corrige o apagamento periódico da branch Heltec de origem. Ressalva: diagnóstico de RX do achado 2. |
| Core | Sem pinos, offsets fixos de placa, HWCDC, bitmap, animação love ou include de assets de dispositivo. Canvas e transporte chegam pelo contrato board.h. |
| Build | Os filtros selecionam core/src e apenas devices/<placa>/ para cada env; ambos os envs passam. |

Os três ramos `main`, `device/heltech` e `device/heltech-display` são ancestrais do SHA revisado. A presença das mudanças foi conferida pelo conteúdo, além dessa relação no histórico.

## Parser parametrizado

O diff do parser contra main apenas remove as constantes 72/32 e propaga CanvasSize pela assinatura e pela validação. Não encontrei regressão no novo teste `x >= canvas.width || y >= canvas.height` para as duas placas distribuídas.

Teste nativo em diretório temporário, compilando o parser real com um cabeçalho Arduino mínimo:

- `(0,0)` e o último pixel válido aceitos para cada canvas.
- `x == width` e `y == height` rejeitados como point_out_of_range.
- `(72,32)` rejeitado no C3 e aceito na Heltec.
- 32 pontos aceitos; 33 rejeitados como too_many_points.
- Coordenada 256 rejeitada, sem truncamento para uint8.
- DRAW vazio e checksum inválido rejeitados.
- Maior frame canônico da Heltec, com sequência 65535 e 32 vezes `(127,63)`, tem 237 bytes sem newline: cabe no buffer de linha de 256 bytes.

CanvasSize usa uint8, logo não representa dimensão 256 ou maior. As duas placas atuais ficam dentro dessa representação; não é um bug nesses perfis. Os testes Python novos conferem os YAMLs contra valores esperados fixos, sem ler os valores do C++; a concordância entre firmware e host foi conferida nesta revisão.

## Verificação executada

- `pio run -e esp32c3_042`: SUCCESS; RAM 17024/327680 bytes; flash 273138/1310720 bytes.
- `pio run -e heltec_v2`: SUCCESS; RAM 24672/327680 bytes; flash 297429/3342336 bytes.
- PlatformIO foi chamado pelo executável local instalado, pois `pio` não estava no PATH. Plataforma espressif32 6.13.0, framework Arduino 2.0.17, U8g2 2.36.18. Builds incrementais, sem limpeza dos artefatos existentes.
- camera-control: `PYTHONPATH=src .venv/bin/python -m pytest -q`: **7 passed**.
- Harness C++ temporário com parser, renderer, queue, serial_reader e main reais, usando display e serial simulados: limites do parser e transições splash → DRAW → espera bloqueada → CLEAR aprovados. Após DRAW, 1000 iterações de loop não chamaram idle em nenhum dos dois canvases. A simulação não valida timing elétrico nem renderização real do U8g2.
- Reprodução da falha da CLI fora da pasta da aplicação e cálculo dos cantos da ROI para os dois perfis.
- Nenhum teste de stream com porta serial, câmera, upload ou gravação em placa foi executado. Aparência física, temporização do reset e estabilidade de dez minutos permanecem sem ensaio nesta revisão.

## Documentação, caminhos e conteúdo sensível

README raiz, README do firmware, README do camera-control e comandos atuais dos runbooks apontam para a estrutura nova. Não encontrei comando ativo ainda exigindo apps/esp32-c3-oled. As referências antigas em estrategia-branches.md e no guia de implementação estão identificadas como levantamento pré-migração ou histórico. As referências entre documentos escritas como código inline são caminhos a partir da raiz, não links Markdown relativos clicáveis.

Não encontrei arquivos específicos de placa no core nem conteúdo da branch pessoal love no snapshot. O modelo hand_landmarker.task é um arquivo binário grande, mas seu contêiner contém apenas hand_detector.tflite e hand_landmarks_detector.tflite, sem nomes de arquivos pessoais.

Os 75 arquivos rastreados no SHA foram inventariados; a inspeção textual e a busca por caminhos /Users/ e /home/, cabeçalhos de chave privada e assinaturas comuns de credenciais não encontraram segredos ou caminhos pessoais. /dev/cu.usbmodem101 é uma porta serial local herdada na configuração do C3, não uma credencial nem um caminho pessoal. Essa verificação cobre o snapshot e as mudanças revisadas; não equivale a uma auditoria de todo o histórico ou a uma varredura de todas as strings dos modelos binários.
