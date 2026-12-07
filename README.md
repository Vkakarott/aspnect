# espnect

[![licença MIT](docs/assets/badges/licenca-mit.svg)](LICENSE)
![python 3.11](docs/assets/badges/python.svg)
![firmware PlatformIO](docs/assets/badges/platformio.svg)
![placas ESP32 e ESP32-C3](docs/assets/badges/placas.svg)

**Desenhe no ar e veja o traço aparecer num display OLED.**
A câmera do Mac rastreia sua mão, o movimento do dedo indicador vira comandos de desenho e uma placa ESP32 desenha em tempo real.

## Documentação

- [Instalação](docs/instalacao.md): pré-requisitos e preparo do app da câmera.
- [Build e gravação](docs/build-e-gravacao.md): quick start por placa, testes e builds.
- [Dispositivos](docs/dispositivos.md): placas suportadas.
- [Arquitetura](docs/arquitetura.md): como funciona e estrutura de pastas.
- [Contribuindo](docs/contribuindo.md): branches e como adicionar uma placa.
- [Índice completo](docs/README.md): runbooks, contratos e decisões.

## Licença

Distribuído sob a licença MIT. Veja [LICENSE](LICENSE).

Usa projetos de terceiros, cada um com a sua licença: [MediaPipe](https://github.com/google-ai-edge/mediapipe) (modelo Hand Landmarker), [OpenCV](https://opencv.org/), [U8g2](https://github.com/olikraus/u8g2) e o [Arduino core para ESP32](https://github.com/espressif/arduino-esp32).
