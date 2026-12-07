// ESP32-C3 with onboard 0.42" OLED (SSD1306 128x64 controller, ~72x40 visible window).
#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>
#if defined(ARDUINO_USB_MODE) && ARDUINO_USB_MODE
#include <HWCDC.h>
#endif

#include "board.h"

namespace {
constexpr uint8_t OLED_SDA_PIN = 5;
constexpr uint8_t OLED_SCL_PIN = 6;
// Calibration: tweak until center/corners match the visible OLED area.
constexpr BoardCanvas CANVAS{28, 26, 72, 32};
constexpr int CALIB_CROSS_HALF = 3;

U8G2_SSD1306_128X64_NONAME_F_HW_I2C g_display(U8G2_R0, U8X8_PIN_NONE);

#if defined(ARDUINO_USB_MODE) && ARDUINO_USB_MODE && (!defined(ARDUINO_USB_CDC_ON_BOOT) || !ARDUINO_USB_CDC_ON_BOOT)
HWCDC& g_serial = USBSerial;
#elif defined(ARDUINO_USB_CDC_ON_BOOT) && ARDUINO_USB_CDC_ON_BOOT
HardwareSerial& g_serial = Serial0;
#else
HardwareSerial& g_serial = Serial;
#endif
}  // namespace

const char* boardName() {
  return "esp32c3-042";
}

BoardCanvas boardCanvas() {
  return CANVAS;
}

Stream& boardBeginSerial(uint32_t baud) {
  g_serial.begin(baud);
  delay(150);
  return g_serial;
}

U8G2& boardBeginDisplay() {
  Wire.begin(OLED_SDA_PIN, OLED_SCL_PIN);
  g_display.begin();
  return g_display;
}

// Calibration frame: canvas border, corner pixels and a center cross.
void boardShowSplash(U8G2& display) {
  const int right = CANVAS.offsetX + CANVAS.width - 1;
  const int bottom = CANVAS.offsetY + CANVAS.height - 1;
  const int centerX = CANVAS.offsetX + (CANVAS.width / 2);
  const int centerY = CANVAS.offsetY + (CANVAS.height / 2);

  display.clearBuffer();
  display.drawFrame(CANVAS.offsetX, CANVAS.offsetY, CANVAS.width, CANVAS.height);
  display.drawPixel(CANVAS.offsetX, CANVAS.offsetY);
  display.drawPixel(right, CANVAS.offsetY);
  display.drawPixel(CANVAS.offsetX, bottom);
  display.drawPixel(right, bottom);
  display.drawLine(centerX - CALIB_CROSS_HALF, centerY, centerX + CALIB_CROSS_HALF, centerY);
  display.drawLine(centerX, centerY - CALIB_CROSS_HALF, centerX, centerY + CALIB_CROSS_HALF);
  display.sendBuffer();
}

// The calibration frame stays on screen; no idle animation on this board.
void boardTickIdle(U8G2& display) {
  (void)display;
}
