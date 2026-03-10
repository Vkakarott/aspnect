# ESP32-C3 + OLED Setup (Arduino IDE)

Objetivo: subir rapidamente o lado ESP para receber dados do Mac e desenhar no OLED, priorizando precisão e baixa latência.

## 1) Pré-requisitos
- Arduino IDE 2.x instalado no Mac.
- Cabo USB de dados (não apenas carga).
- ESP32-C3 (placa selecionada como `ESP32C3 Dev Module`).
- OLED I2C compatível com U8g2 (ex.: SSD1306 128x64).

## 2) Instalação do core ESP32 (Arduino)
1. Abra Arduino IDE.
2. Vá em preferências e adicione a URL do Board Manager do ESP32 (Espressif).
3. Em Boards Manager, instale `esp32` (Espressif Systems).
4. Selecione a placa `ESP32C3 Dev Module`.

## 3) Instalação da biblioteca gráfica
1. Abra Library Manager.
2. Instale `U8g2` (autor: olikraus).
3. Reinicie o IDE se a biblioteca não aparecer imediatamente na lista de includes.

## 4) Configuração de porta e upload
1. Conecte o ESP32-C3 por USB.
2. Selecione a porta serial correta (`/dev/cu.*` no macOS).
3. Faça upload do firmware de teste para validar boot + display.
4. Abra Serial Monitor para validar logs de inicialização.

## 5) Ordem de implementação (sem código)
1. Inicializar OLED e testar desenho local (sem comunicação externa).
2. Definir protocolo serial mínimo para comandos de desenho.
3. Implementar parser robusto no ESP32-C3.
4. Renderizar pontos/linhas recebidos em tempo real.
5. Medir latência (recepção -> desenho) e ajustar buffer.

## 6) Protocolo inicial recomendado
Comandos necessários no MVP:
- `PING`: teste de comunicação
- `CLEAR`: limpa tela
- `DOWN`: início do traço
- `MOVE x y`: continuidade do traço
- `UP`: fim do traço

Regras operacionais:
- Ignorar pacotes inválidos.
- Não bloquear loop de renderização por leitura serial.
- Limitar fila para evitar atraso acumulado.

## 7) Ajustes para precisão
- A resolução de entrada deve ser convertida para resolução OLED no Mac.
- No ESP, desenhar linha entre ponto anterior e atual para evitar lacunas.
- Aplicar política de descarte quando taxa de entrada for maior que taxa de render.

## 8) Checklist de pronto (lado ESP)
- Boot estável e reconexão por USB funcionando.
- OLED responde a comando local e remoto.
- `CLEAR`, `DOWN/MOVE/UP` funcionando sem travar.
- Sessão contínua de 10 minutos sem reset inesperado.

## 9) Próximo passo após USB
- Manter mesma semântica de comando e trocar apenas transporte para Wi-Fi (se necessário).
- USB permanece referência de debug por ser mais previsível para tuning de latência.
