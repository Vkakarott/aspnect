#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>
#include "command_queue.h"
#include "frame_parser.h"
#include "renderer.h"
#include "serial_reader.h"

static constexpr uint8_t OLED_SDA_PIN = 4;
static constexpr uint8_t OLED_SCL_PIN = 15;
static constexpr uint8_t OLED_RST_PIN = 16;
// Heltec V2 uses a 128x64 controller, but we keep the logical canvas aligned
// with the existing host protocol until the full pipeline is migrated.
static int CALIB_X_OFFSET = 28;
static int CALIB_Y_OFFSET = 16;
static int CALIB_W = 72;
static int CALIB_H = 32;
static int CALIB_CROSS_HALF = 3;
static constexpr bool ENABLE_SERIAL_DEBUG = false;
static constexpr bool ENABLE_RX_VISUAL_DIAG = true;

U8G2_SSD1306_128X64_NONAME_F_HW_I2C display(U8G2_R0, OLED_RST_PIN);
HardwareSerial& portSerial = Serial;

void drawStartupFrame() {
  const int left = CALIB_X_OFFSET;
  const int top = CALIB_Y_OFFSET;
  const int right = CALIB_X_OFFSET + CALIB_W - 1;
  const int bottom = CALIB_Y_OFFSET + CALIB_H - 1;
  const int centerX = CALIB_X_OFFSET + (CALIB_W / 2);
  const int centerY = CALIB_Y_OFFSET + (CALIB_H / 2);

  display.clearBuffer();
  display.drawFrame(CALIB_X_OFFSET, CALIB_Y_OFFSET, CALIB_W, CALIB_H);

  display.drawPixel(left, top);
  display.drawPixel(right, top);
  display.drawPixel(left, bottom);
  display.drawPixel(right, bottom);

  // Center marker.
  display.drawLine(centerX - CALIB_CROSS_HALF, centerY, centerX + CALIB_CROSS_HALF, centerY);
  display.drawLine(centerX, centerY - CALIB_CROSS_HALF, centerX, centerY + CALIB_CROSS_HALF);

  display.sendBuffer();

  if (ENABLE_SERIAL_DEBUG) {
    portSerial.printf(
        "calib: offset=(%d,%d) size=(%d,%d) center=(%d,%d) corners=[(%d,%d),(%d,%d),(%d,%d),(%d,%d)]\n",
        CALIB_X_OFFSET, CALIB_Y_OFFSET, CALIB_W, CALIB_H, centerX, centerY, left, top, right, top, left,
        bottom, right, bottom);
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

  drawStartupFrame();

  rendererInit(display, RendererConfig{
    static_cast<uint8_t>(CALIB_X_OFFSET),
    static_cast<uint8_t>(CALIB_Y_OFFSET),
    static_cast<uint8_t>(CALIB_W),
    static_cast<uint8_t>(CALIB_H),
    1,
  });

  serialReaderInit(portSerial);
  commandQueueInit();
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
  if (commandQueuePop(next)) {
    switch (next.type) {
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
