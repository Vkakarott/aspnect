#include "frame_parser.h"

#include <ctype.h>
#include <stdlib.h>
#include <string.h>

namespace {
bool parseUint16(const char* s, uint16_t& out) {
  if (s == nullptr || *s == '\0') {
    return false;
  }

  char* end = nullptr;
  unsigned long value = strtoul(s, &end, 10);
  if (end == s || *end != '\0' || value > 65535UL) {
    return false;
  }

  out = static_cast<uint16_t>(value);
  return true;
}

bool parseUint8(const char* s, uint8_t& out) {
  if (s == nullptr || *s == '\0') {
    return false;
  }

  char* end = nullptr;
  unsigned long value = strtoul(s, &end, 10);
  if (end == s || *end != '\0' || value > 255UL) {
    return false;
  }

  out = static_cast<uint8_t>(value);
  return true;
}

bool parseHexByte(const char* s, uint8_t& out) {
  if (s == nullptr || strlen(s) != 2) {
    return false;
  }
  if (!isxdigit(static_cast<unsigned char>(s[0])) || !isxdigit(static_cast<unsigned char>(s[1]))) {
    return false;
  }

  char* end = nullptr;
  unsigned long value = strtoul(s, &end, 16);
  if (end == s || *end != '\0' || value > 0xFFUL) {
    return false;
  }

  out = static_cast<uint8_t>(value);
  return true;
}

uint8_t computeXorUntilLastPipe(const char* line) {
  const char* lastPipe = strrchr(line, '|');
  if (lastPipe == nullptr) {
    return 0;
  }

  uint8_t crc = 0;
  for (const char* p = line; p < lastPipe; ++p) {
    crc ^= static_cast<uint8_t>(*p);
  }
  return crc;
}

bool parseType(const char* typeText, FrameType& outType) {
  if (strcmp(typeText, "PING") == 0) {
    outType = FrameType::Ping;
    return true;
  }
  if (strcmp(typeText, "CLEAR") == 0) {
    outType = FrameType::Clear;
    return true;
  }
  if (strcmp(typeText, "DRAW") == 0) {
    outType = FrameType::Draw;
    return true;
  }
  return false;
}

// strtok_r silently skips empty fields, so "1,1;;2,2", ";1,1" and "1,1;" must be caught here.
bool hasEmptyPointField(const char* payload) {
  const size_t len = strlen(payload);
  if (len == 0) {
    return false;  // reported as EmptyDraw
  }
  return payload[0] == ';' || payload[len - 1] == ';' || strstr(payload, ";;") != nullptr;
}

bool parseDrawPayload(char* payload, const CanvasSize& canvas, ParsedFrame& out, ParseError& error) {
  out.pointCount = 0;

  if (hasEmptyPointField(payload)) {
    error = ParseError::InvalidPayload;
    return false;
  }

  char* save = nullptr;
  char* token = strtok_r(payload, ";", &save);

  while (token != nullptr) {
    if (out.pointCount >= 32) {
      error = ParseError::TooManyPoints;
      return false;
    }

    char* comma = strchr(token, ',');
    if (comma == nullptr) {
      error = ParseError::InvalidPayload;
      return false;
    }

    *comma = '\0';
    const char* xText = token;
    const char* yText = comma + 1;

    uint8_t x = 0;
    uint8_t y = 0;
    if (!parseUint8(xText, x) || !parseUint8(yText, y)) {
      error = ParseError::InvalidPayload;
      return false;
    }

    if (x >= canvas.width || y >= canvas.height) {
      error = ParseError::PointOutOfRange;
      return false;
    }

    out.points[out.pointCount++] = DrawPoint{x, y};
    token = strtok_r(nullptr, ";", &save);
  }

  if (out.pointCount == 0) {
    error = ParseError::EmptyDraw;
    return false;
  }

  return true;
}

}  // namespace

bool parseSerialFrame(const char* line, const CanvasSize& canvas, ParsedFrame& out, ParseError& error) {
  error = ParseError::None;

  if (line == nullptr || *line == '\0') {
    error = ParseError::InvalidFormat;
    return false;
  }

  char work[256];
  strncpy(work, line, sizeof(work) - 1);
  work[sizeof(work) - 1] = '\0';

  char* p1 = strchr(work, '|');
  if (p1 == nullptr) {
    error = ParseError::InvalidFormat;
    return false;
  }
  *p1 = '\0';

  char* p2 = strchr(p1 + 1, '|');
  if (p2 == nullptr) {
    error = ParseError::InvalidFormat;
    return false;
  }
  *p2 = '\0';

  char* p3 = strchr(p2 + 1, '|');
  if (p3 == nullptr) {
    error = ParseError::InvalidFormat;
    return false;
  }
  *p3 = '\0';

  const char* typeText = work;
  const char* seqText = p1 + 1;
  char* payloadText = p2 + 1;
  const char* crcText = p3 + 1;

  if (strchr(crcText, '|') != nullptr) {
    error = ParseError::InvalidFormat;
    return false;
  }

  if (!parseType(typeText, out.type)) {
    error = ParseError::InvalidType;
    return false;
  }

  if (!parseUint16(seqText, out.seq)) {
    error = ParseError::InvalidSeq;
    return false;
  }

  uint8_t receivedCrc = 0;
  if (!parseHexByte(crcText, receivedCrc)) {
    error = ParseError::InvalidCrc;
    return false;
  }

  const uint8_t expectedCrc = computeXorUntilLastPipe(line);
  if (receivedCrc != expectedCrc) {
    error = ParseError::InvalidCrc;
    return false;
  }

  if (out.type == FrameType::Ping || out.type == FrameType::Clear) {
    if (strcmp(payloadText, "-") != 0) {
      error = ParseError::InvalidPayload;
      return false;
    }
    out.pointCount = 0;
    return true;
  }

  return parseDrawPayload(payloadText, canvas, out, error);
}

const char* parseErrorToString(ParseError error) {
  switch (error) {
    case ParseError::None:
      return "none";
    case ParseError::InvalidFormat:
      return "invalid_format";
    case ParseError::InvalidType:
      return "invalid_type";
    case ParseError::InvalidSeq:
      return "invalid_seq";
    case ParseError::InvalidPayload:
      return "invalid_payload";
    case ParseError::InvalidCrc:
      return "invalid_crc";
    case ParseError::PointOutOfRange:
      return "point_out_of_range";
    case ParseError::TooManyPoints:
      return "too_many_points";
    case ParseError::EmptyDraw:
      return "empty_draw";
    default:
      return "unknown";
  }
}
