#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>
#include "command_queue.h"
#include "frame_parser.h"
#include "renderer.h"
#include "serial_reader.h"
#include "triunfo_logo.h"

static constexpr uint8_t OLED_SDA_PIN = 4;
static constexpr uint8_t OLED_SCL_PIN = 15;
static constexpr uint8_t OLED_RST_PIN = 16;
static int CALIB_X_OFFSET = 0;
static int CALIB_Y_OFFSET = 0;
static int CALIB_W = 128;
static int CALIB_H = 64;
static constexpr bool ENABLE_SERIAL_DEBUG = false;
static constexpr bool ENABLE_RX_VISUAL_DIAG = true;

U8G2_SSD1306_128X64_NONAME_F_HW_I2C display(U8G2_R0, OLED_RST_PIN);
HardwareSerial& portSerial = Serial;

static uint32_t g_idleTickMs = 0;
static uint8_t  g_idleDot    = 0;

void tickStandby() {
  if (millis() - g_idleTickMs < 600) return;
  g_idleTickMs = millis();
  display.clearBuffer();
  display.drawXBMP(0, 0, TRIUNFO_LOGO_WIDTH, TRIUNFO_LOGO_HEIGHT, TRIUNFO_LOGO_BITS);
  for (uint8_t i = 0; i < 3; i++) {
    display.setDrawColor(i == g_idleDot ? 1 : 0);
    display.drawDisc(58 + i * 6, 59, 1);
  }
  display.setDrawColor(1);
  g_idleDot = (g_idleDot + 1) % 3;
  display.sendBuffer();
}

void drawStartupFrame() {
  display.clearBuffer();
  display.drawXBMP(0, 0, TRIUNFO_LOGO_WIDTH, TRIUNFO_LOGO_HEIGHT, TRIUNFO_LOGO_BITS);
  display.sendBuffer();

  if (ENABLE_SERIAL_DEBUG) {
    portSerial.printf("boot: splash bitmap rendered (%ux%u)\n", TRIUNFO_LOGO_WIDTH, TRIUNFO_LOGO_HEIGHT);
  }
}

void setup() {
  portSerial.begin(115200);
  delay(150);

  pinMode(OLED_RST_PIN, OUTPUT);
  digitalWrite(OLED_RST_PIN, LOW);
  delay(50);
  digitalWrite(OLED_RST_PIN, HIGH);
  delay(50);

  Wire.begin(OLED_SDA_PIN, OLED_SCL_PIN);
  Wire.setClock(400000);
  display.begin();

  rendererInit(display, RendererConfig{
    static_cast<uint8_t>(CALIB_X_OFFSET),
    static_cast<uint8_t>(CALIB_Y_OFFSET),
    static_cast<uint8_t>(CALIB_W),
    static_cast<uint8_t>(CALIB_H),
    1,
  });

  serialReaderInit(portSerial);
  commandQueueInit();

  drawStartupFrame();
}

void loop() {
  serialReaderPoll();

  SerialLine line{};
  while (serialReaderPopLine(line)) {
    if (ENABLE_RX_VISUAL_DIAG) {
      static bool rawBlink = false;
      rawBlink = !rawBlink;
      display.setDrawColor(rawBlink ? 1 : 0);
      display.drawPixel(CALIB_X_OFFSET, CALIB_Y_OFFSET);
      display.setDrawColor(1);
      display.sendBuffer();
    }

    ParsedFrame frame{};
    ParseError err = ParseError::None;

    if (!parseSerialFrame(line.data, frame, err)) {
      if (ENABLE_SERIAL_DEBUG) {
        portSerial.printf("rx: reject line='%s' reason=%s\n", line.data, parseErrorToString(err));
      }
      continue;
    }

    if (ENABLE_RX_VISUAL_DIAG) {
      static bool validBlink = false;
      validBlink = !validBlink;
      display.setDrawColor(validBlink ? 1 : 0);
      display.drawPixel(CALIB_X_OFFSET + 1, CALIB_Y_OFFSET);
      display.setDrawColor(1);
      display.sendBuffer();
    }

    if (!commandQueuePush(frame)) {
      if (ENABLE_SERIAL_DEBUG) {
        portSerial.println("rx: queue push failed");
      }
    }
  }

  ParsedFrame next{};
  if (!commandQueuePop(next)) {
    tickStandby();
  } else switch (next.type) {
      case FrameType::Ping:
        if (ENABLE_SERIAL_DEBUG) {
          portSerial.printf("run: PING seq=%u queue=%u dropped=%lu\n", next.seq, commandQueueSize(),
                            commandQueueDroppedOldestCount());
        }
        break;
      case FrameType::Clear:
        if (ENABLE_SERIAL_DEBUG) {
          portSerial.printf("run: CLEAR seq=%u queue=%u dropped=%lu\n", next.seq, commandQueueSize(),
                            commandQueueDroppedOldestCount());
        }
        rendererApplyFrame(next);
        break;
      case FrameType::Draw:
        if (ENABLE_SERIAL_DEBUG) {
          portSerial.printf("run: DRAW seq=%u points=%u queue=%u dropped=%lu\n", next.seq, next.pointCount,
                            commandQueueSize(), commandQueueDroppedOldestCount());
        }
        rendererApplyFrame(next);
        break;
    }
  }

  delay(1);
}
