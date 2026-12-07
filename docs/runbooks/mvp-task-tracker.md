# MVP Task Tracker (ESP32-C3 OLED + Camera)

Nota:
- O MVP foi validado primeiro em `ESP32-C3`.
- Depois veio a `Heltec WiFi LoRa 32 V2`, preservando protocolo e fluxo de câmera.
- Hoje as duas placas convivem na `main`: `apps/firmware/devices/esp32c3-042` e `apps/firmware/devices/heltec-v2`.

## Status atual
- [x] Estruturar monorepo (`apps/camera-control` + `apps/esp32-c3-oled`, hoje `apps/firmware`)
- [x] Separar firmware em núcleo comum + pasta por dispositivo, com perfis de canvas no camera-control
- [x] Definir arquitetura inicial e documentação base
- [x] Configurar dependências Python (OpenCV/MediaPipe/etc.)
- [x] Inicializar projeto ESP no VS Code com PlatformIO
- [x] Definir board inicial (`esp32-c3-devkitm-1`)
- [x] Confirmar conexão serial da placa (`/dev/cu.usbmodem101`)
- [x] Criar `platformio.ini` com paths `firmware/*`
- [x] Adicionar biblioteca `U8g2` no ambiente PlatformIO
- [x] Criar firmware mínimo manual para validação de boot/serial/OLED
- [x] Subir primeiro firmware e validar build/upload
- [x] Validar OLED onboard (I2C `0x3C`, pinos `GPIO5/GPIO6`)
- [x] Validar desenho local no display (sem dados externos)
- [x] Definir contrato serial MVP (`PING/CLEAR/DRAW`)
- [x] Implementar parser serial robusto no ESP
- [x] Implementar render de traço (`DRAW` com continuidade entre frames)
- [ ] Validar stream contínuo por USB por 10 minutos (sem perdas perceptíveis)
- [x] Implementar pipeline da câmera (detecção de dedo)
- [x] Mapear ROI da câmera para área OLED (`128x64`)
- [x] Enviar pontos do Python para ESP via serial
- [x] Ajustar precisão baseline (deadzone + throttle de envio)
- [x] Teste fim-a-fim: gesto na câmera desenha no OLED
- [x] Registrar suporte em andamento para `Heltec WiFi LoRa 32 V2`

## Regras de uso
- Ao concluir uma task, trocar `[ ]` por `[x]`.
- Commits devem fechar tarefas específicas sempre que possível.
