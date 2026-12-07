#include <Arduino.h>
#include <U8g2lib.h>

#include "board.h"
#include "command_queue.h"
#include "frame_parser.h"
#include "renderer.h"
#include "serial_reader.h"

namespace {
constexpr uint32_t SERIAL_BAUD = 115200;
constexpr bool ENABLE_SERIAL_DEBUG = false;
// Debug only: toggles canvas pixels (0,0) and (1,0) on every received/valid line,
// so it erases those pixels of the drawing (even on PING or invalid frames).
// Keep false in normal use; there is no spare screen area outside the canvas on every board.
constexpr bool ENABLE_RX_VISUAL_DIAG = false;

Stream* g_serial = nullptr;
U8G2* g_display = nullptr;
BoardCanvas g_canvas{};
// False while the splash/idle screen is showing; true once a stroke is on screen.
bool g_canvasHasDrawing = false;

// Toggles a single pixel at the canvas origin (+column) to show RX activity.
void blinkDiagPixel(uint8_t column, bool& state) {
  if (!ENABLE_RX_VISUAL_DIAG) {
    return;
  }
  state = !state;
  g_display->setDrawColor(state ? 1 : 0);
  g_display->drawPixel(g_canvas.offsetX + column, g_canvas.offsetY);
  g_display->setDrawColor(1);
  g_display->sendBuffer();
}

void logFrame(const char* label, const ParsedFrame& frame) {
  if (!ENABLE_SERIAL_DEBUG) {
    return;
  }
  g_serial->printf("run: %s seq=%u points=%u queue=%u dropped=%lu\n", label, frame.seq, frame.pointCount,
                   commandQueueSize(), commandQueueDroppedOldestCount());
}

void enqueueLine(const SerialLine& line) {
  static bool rawBlink = false;
  static bool validBlink = false;
  blinkDiagPixel(0, rawBlink);

  ParsedFrame frame{};
  ParseError err = ParseError::None;
  const CanvasSize size{g_canvas.width, g_canvas.height};
  if (!parseSerialFrame(line.data, size, frame, err)) {
    if (ENABLE_SERIAL_DEBUG) {
      g_serial->printf("rx: reject line='%s' reason=%s\n", line.data, parseErrorToString(err));
    }
    return;
  }

  blinkDiagPixel(1, validBlink);
  if (!commandQueuePush(frame) && ENABLE_SERIAL_DEBUG) {
    g_serial->println("rx: queue push failed");
  }
}

void readIncomingFrames() {
  serialReaderPoll();
  SerialLine line{};
  while (serialReaderPopLine(line)) {
    enqueueLine(line);
  }
}

void executeFrame(const ParsedFrame& frame) {
  switch (frame.type) {
    case FrameType::Ping:
      logFrame("PING", frame);
      break;
    case FrameType::Clear:
      logFrame("CLEAR", frame);
      rendererApplyFrame(frame);
      g_canvasHasDrawing = false;
      break;
    case FrameType::Draw:
      logFrame("DRAW", frame);
      if (!g_canvasHasDrawing) {
        rendererClear();  // drop the splash/idle screen before the first stroke
      }
      rendererApplyFrame(frame);
      g_canvasHasDrawing = true;
      break;
  }
}

}  // namespace

void setup() {
  g_serial = &boardBeginSerial(SERIAL_BAUD);
  g_display = &boardBeginDisplay();
  g_canvas = boardCanvas();

  rendererInit(*g_display, RendererConfig{g_canvas.offsetX, g_canvas.offsetY, g_canvas.width, g_canvas.height, 1});
  serialReaderInit(*g_serial);
  commandQueueInit();

  boardShowSplash(*g_display);
  if (ENABLE_SERIAL_DEBUG) {
    g_serial->printf("boot: %s ready, canvas %ux%u\n", boardName(), g_canvas.width, g_canvas.height);
  }
}

void loop() {
  readIncomingFrames();

  ParsedFrame next{};
  if (commandQueuePop(next)) {
    executeFrame(next);
  } else if (!g_canvasHasDrawing) {
    boardTickIdle(*g_display);
  }

  delay(1);
}
