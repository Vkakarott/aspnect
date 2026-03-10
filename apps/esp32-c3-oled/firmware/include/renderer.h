#ifndef RENDERER_H
#define RENDERER_H

#include <Arduino.h>
#include <U8g2lib.h>

#include "frame_parser.h"

struct RendererConfig {
  uint8_t offsetX;
  uint8_t offsetY;
  uint8_t width;
  uint8_t height;
  uint8_t minStepPx;
};

void rendererInit(U8G2& display, const RendererConfig& config);
void rendererApplyFrame(const ParsedFrame& frame);
void rendererClear();

#endif
