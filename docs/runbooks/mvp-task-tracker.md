# Acompanhamento do MVP (câmera + placa OLED)

Histórico:
- O MVP foi validado primeiro no ESP32-C3 + OLED 0.42".
- Depois veio a Heltec WiFi LoRa 32 V2, com o mesmo protocolo e o mesmo fluxo de câmera.
- Hoje as duas placas convivem na `main`, em `apps/firmware/devices/esp32c3-042` e `apps/firmware/devices/heltec-v2`.

## Status
### Base
- [x] Estruturar o monorepo (`apps/camera-control` + firmware, que começou como `apps/esp32-c3-oled` e hoje é `apps/firmware`)
- [x] Definir arquitetura inicial e documentação base
- [x] Configurar dependências Python (OpenCV, MediaPipe etc.)

### Firmware (MVP no ESP32-C3)
- [x] Iniciar o projeto no VS Code com PlatformIO
- [x] Definir a board inicial (`esp32-c3-devkitm-1`)
- [x] Confirmar a conexão serial da placa (`/dev/cu.usbmodem101`)
- [x] Adicionar a biblioteca `U8g2`
- [x] Gravar o primeiro firmware e validar build e upload
- [x] Validar o OLED integrado (I2C `0x3C`, pinos `GPIO5/GPIO6`)
- [x] Validar desenho local no display (sem dados externos)
- [x] Definir o contrato serial (`PING/CLEAR/DRAW`)
- [x] Implementar parser serial robusto
- [x] Implementar o desenho do traço (`DRAW` com continuidade entre frames)
- [ ] Validar stream contínuo por USB por 10 minutos ([runbook](esp32-stream-validation.md))

### Câmera
- [x] Implementar o pipeline da câmera (detecção do dedo)
- [x] Mapear a caixa de desenho da câmera para o canvas da placa (perfil por `--device`)
- [x] Enviar pontos do Python para a placa pela serial
- [x] Ajustar a precisão base (deslocamento mínimo + limite de taxa)
- [x] Teste de ponta a ponta: gesto na câmera desenha no OLED

### Várias placas
- [x] Suportar a Heltec WiFi LoRa 32 V2
- [x] Separar o firmware em núcleo comum + pasta por placa, com perfis de canvas no camera-control
- [ ] Validar na placa real o comportamento novo das telas (splash, espera, primeiro `DRAW`, `CLEAR`) nas duas placas

## Regras de uso
- Ao concluir uma tarefa, troque `[ ]` por `[x]`.
- Sempre que possível, cada commit fecha uma tarefa específica.
