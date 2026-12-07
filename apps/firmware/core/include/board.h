#ifndef BOARD_H
#define BOARD_H

#include <Arduino.h>
#include <U8g2lib.h>

// Contract every device in devices/<name>/ must implement.
// The core firmware only talks to hardware through these functions.

// Where the logical drawing canvas sits on the physical display.
struct BoardCanvas {
  uint8_t offsetX;
  uint8_t offsetY;
  uint8_t width;
  uint8_t height;
};

const char* boardName();
BoardCanvas boardCanvas();

// Opens the serial transport used by the host protocol and returns it.
Stream& boardBeginSerial(uint32_t baud);

// Powers up and initializes the display, ready for drawing.
U8G2& boardBeginDisplay();

// Drawn once after boot, before any frame arrives.
void boardShowSplash(U8G2& display);

// Called repeatedly while the canvas has no drawing; may animate.
void boardTickIdle(U8G2& display);

#endif
