#include "command_queue.h"

namespace {
constexpr uint8_t FRAME_QUEUE_CAP = 4;

ParsedFrame g_queue[FRAME_QUEUE_CAP];
uint8_t g_head = 0;
uint8_t g_tail = 0;
uint8_t g_count = 0;
uint32_t g_droppedOldestCount = 0;

}  // namespace

void commandQueueInit() {
  g_head = 0;
  g_tail = 0;
  g_count = 0;
  g_droppedOldestCount = 0;
}

bool commandQueuePush(const ParsedFrame& frame) {
  if (g_count >= FRAME_QUEUE_CAP) {
    g_head = static_cast<uint8_t>((g_head + 1) % FRAME_QUEUE_CAP);
    g_count--;
    g_droppedOldestCount++;
  }

  g_queue[g_tail] = frame;
  g_tail = static_cast<uint8_t>((g_tail + 1) % FRAME_QUEUE_CAP);
  g_count++;
  return true;
}

bool commandQueuePop(ParsedFrame& out) {
  if (g_count == 0) {
    return false;
  }

  out = g_queue[g_head];
  g_head = static_cast<uint8_t>((g_head + 1) % FRAME_QUEUE_CAP);
  g_count--;
  return true;
}

uint8_t commandQueueSize() {
  return g_count;
}

uint32_t commandQueueDroppedOldestCount() {
  return g_droppedOldestCount;
}
