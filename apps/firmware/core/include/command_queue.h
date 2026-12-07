#ifndef COMMAND_QUEUE_H
#define COMMAND_QUEUE_H

#include <Arduino.h>

#include "frame_parser.h"

void commandQueueInit();
bool commandQueuePush(const ParsedFrame& frame);
bool commandQueuePop(ParsedFrame& out);
uint8_t commandQueueSize();
uint32_t commandQueueDroppedOldestCount();

#endif
