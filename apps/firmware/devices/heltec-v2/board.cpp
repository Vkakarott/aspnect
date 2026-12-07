// Heltec WiFi LoRa 32 V2: ESP32, onboard 0.96" SSD1306 128x64, CP2102 USB-serial.
#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>

#include "assets/triunfo_logo.h"
#include "board.h"

namespace {
constexpr uint8_t OLED_SDA_PIN = 4;
constexpr uint8_t OLED_SCL_PIN = 15;
constexpr uint8_t OLED_RST_PIN = 16;
constexpr uint32_t I2C_CLOCK_HZ = 400000;
constexpr BoardCanvas CANVAS{0, 0, 128, 64};
constexpr uint32_t IDLE_FRAME_MS = 600;

U8G2_SSD1306_128X64_NONAME_F_HW_I2C g_display(U8G2_R0, OLED_RST_PIN);

uint32_t g_idleTickMs = 0;
uint8_t g_idleDot = 0;

void pulseOledReset() {
  pinMode(OLED_RST_PIN, OUTPUT);
  digitalWrite(OLED_RST_PIN, LOW);
  delay(50);
  digitalWrite(OLED_RST_PIN, HIGH);
  delay(50);
}

void drawLogo(U8G2& display) {
  display.drawXBMP(0, 0, TRIUNFO_LOGO_WIDTH, TRIUNFO_LOGO_HEIGHT, TRIUNFO_LOGO_BITS);
}
}  // namespace

const char* boardName() {
  return "heltec-v2";
}

BoardCanvas boardCanvas() {
  return CANVAS;
}

Stream& boardBeginSerial(uint32_t baud) {
  Serial.begin(baud);
  delay(150);
  return Serial;
}

U8G2& boardBeginDisplay() {
  pulseOledReset();
  Wire.begin(OLED_SDA_PIN, OLED_SCL_PIN);
  Wire.setClock(I2C_CLOCK_HZ);
  g_display.begin();
  return g_display;
}

void boardShowSplash(U8G2& display) {
  display.clearBuffer();
  drawLogo(display);
  display.sendBuffer();
}

// Standby: logo with three dots cycling under it.
void boardTickIdle(U8G2& display) {
  if (millis() - g_idleTickMs < IDLE_FRAME_MS) {
    return;
  }
  g_idleTickMs = millis();

  display.clearBuffer();
  drawLogo(display);
  for (uint8_t i = 0; i < 3; i++) {
    display.setDrawColor(i == g_idleDot ? 1 : 0);
    display.drawDisc(58 + i * 6, 59, 1);
  }
  display.setDrawColor(1);
  g_idleDot = (g_idleDot + 1) % 3;
  display.sendBuffer();
}
