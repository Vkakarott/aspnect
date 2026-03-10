#include "renderer.h"

namespace {
U8G2* g_display = nullptr;
RendererConfig g_cfg{};

bool g_hasLastPoint = false;
uint8_t g_lastX = 0;
uint8_t g_lastY = 0;

int toScreenX(uint8_t logicalX) {
  return static_cast<int>(g_cfg.offsetX) + static_cast<int>(logicalX);
}

int toScreenY(uint8_t logicalY) {
  return static_cast<int>(g_cfg.offsetY) + static_cast<int>(logicalY);
}

void drawLogicalLine(uint8_t x0, uint8_t y0, uint8_t x1, uint8_t y1) {
  g_display->drawLine(toScreenX(x0), toScreenY(y0), toScreenX(x1), toScreenY(y1));
}

bool isPointInsideCanvas(uint8_t x, uint8_t y) {
  return x < g_cfg.width && y < g_cfg.height;
}

bool shouldSkipSegment(uint8_t x0, uint8_t y0, uint8_t x1, uint8_t y1) {
  const int dx = abs(static_cast<int>(x1) - static_cast<int>(x0));
  const int dy = abs(static_cast<int>(y1) - static_cast<int>(y0));
  const int maxDelta = dx > dy ? dx : dy;
  return maxDelta < static_cast<int>(g_cfg.minStepPx);
}

}  // namespace

void rendererInit(U8G2& display, const RendererConfig& config) {
  g_display = &display;
  g_cfg = config;
  g_hasLastPoint = false;
  g_lastX = 0;
  g_lastY = 0;

  g_display->clearBuffer();
  g_display->sendBuffer();
}

void rendererClear() {
  if (g_display == nullptr) {
    return;
  }

  g_display->clearBuffer();
  g_display->sendBuffer();
  g_hasLastPoint = false;
  g_lastX = 0;
  g_lastY = 0;
}

void rendererApplyFrame(const ParsedFrame& frame) {
  if (g_display == nullptr) {
    return;
  }

  if (frame.type == FrameType::Ping) {
    return;
  }

  if (frame.type == FrameType::Clear) {
    rendererClear();
    return;
  }

  if (frame.type != FrameType::Draw || frame.pointCount == 0) {
    return;
  }

  const DrawPoint first = frame.points[0];
  if (!isPointInsideCanvas(first.x, first.y)) {
    return;
  }

  if (g_hasLastPoint) {
    if (!shouldSkipSegment(g_lastX, g_lastY, first.x, first.y)) {
      drawLogicalLine(g_lastX, g_lastY, first.x, first.y);
    }
  } else {
    g_display->drawPixel(toScreenX(first.x), toScreenY(first.y));
  }

  uint8_t prevX = first.x;
  uint8_t prevY = first.y;

  for (uint8_t i = 1; i < frame.pointCount; ++i) {
    const DrawPoint p = frame.points[i];
    if (!isPointInsideCanvas(p.x, p.y)) {
      continue;
    }

    if (shouldSkipSegment(prevX, prevY, p.x, p.y)) {
      continue;
    }

    drawLogicalLine(prevX, prevY, p.x, p.y);
    prevX = p.x;
    prevY = p.y;
  }

  g_lastX = prevX;
  g_lastY = prevY;
  g_hasLastPoint = true;
  g_display->sendBuffer();
}
