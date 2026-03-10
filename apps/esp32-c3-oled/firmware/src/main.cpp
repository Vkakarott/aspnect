#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>

// 128x64 controller; drawing is focused on the 72x40 visible window of this board.
U8G2_SSD1306_128X64_NONAME_F_HW_I2C display(U8G2_R0, U8X8_PIN_NONE);

static constexpr uint8_t OLED_SDA_PIN = 5;
static constexpr uint8_t OLED_SCL_PIN = 6;
static constexpr int VISIBLE_X_OFFSET = 30;
static constexpr int VISIBLE_Y_OFFSET = 12;
static constexpr int VISIBLE_W = 72;
static constexpr int VISIBLE_H = 40;

void drawStartupFrame() {
  display.clearBuffer();
  display.drawFrame(VISIBLE_X_OFFSET, VISIBLE_Y_OFFSET, VISIBLE_W, VISIBLE_H);
  display.setFont(u8g2_font_5x7_tf);
  display.drawStr(VISIBLE_X_OFFSET + 6, VISIBLE_Y_OFFSET + 16, "ESP32-C3 OLED");
  display.drawStr(VISIBLE_X_OFFSET + 6, VISIBLE_Y_OFFSET + 27, "Serial Ready");
  display.sendBuffer();
}

void setup() {
  Serial.begin(115200);
  delay(150);
  Serial.println("boot: starting display init");

  Wire.begin(OLED_SDA_PIN, OLED_SCL_PIN);
  display.begin();
  drawStartupFrame();

  Serial.println("boot: display test rendered");
}

void loop() {
  // Keep loop non-blocking for next step (serial command parser).
  delay(10);
}
