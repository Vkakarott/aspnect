#ifndef FRAME_PARSER_H
#define FRAME_PARSER_H

#include <Arduino.h>
#include <stdint.h>

enum class FrameType : uint8_t {
  Ping = 0,
  Clear = 1,
  Draw = 2,
};

enum class ParseError : uint8_t {
  None = 0,
  InvalidFormat,
  InvalidType,
  InvalidSeq,
  InvalidPayload,
  InvalidCrc,
  PointOutOfRange,
  TooManyPoints,
  EmptyDraw,
};

struct DrawPoint {
  uint8_t x;
  uint8_t y;
};

// Logical drawing area of the active device; points outside it are rejected.
struct CanvasSize {
  uint8_t width;
  uint8_t height;
};

struct ParsedFrame {
  FrameType type;
  uint16_t seq;
  uint8_t pointCount;
  DrawPoint points[32];
};

bool parseSerialFrame(const char* line, const CanvasSize& canvas, ParsedFrame& out, ParseError& error);
const char* parseErrorToString(ParseError error);

#endif
