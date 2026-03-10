#include "serial_reader.h"

namespace {
constexpr size_t RX_BUFFER_CAP = 256;
constexpr uint8_t LINE_QUEUE_CAP = 4;

HardwareSerial* g_serial = nullptr;

char g_rxBuffer[RX_BUFFER_CAP];
uint16_t g_rxIndex = 0;
bool g_overflowMode = false;

SerialLine g_queue[LINE_QUEUE_CAP];
uint8_t g_head = 0;
uint8_t g_tail = 0;
uint8_t g_count = 0;

uint32_t g_overflowCount = 0;
uint32_t g_droppedLineCount = 0;

void resetRxState() {
    g_rxIndex = 0;
}

void pushReadyLine() {
    if (g_rxIndex == 0) {
        return;
    }

    SerialLine line{};
    line.len = g_rxIndex;

    for (uint16_t i = 0; i < g_rxIndex; ++i) {
        line.data[i] = g_rxBuffer[i];
    }
    line.data[g_rxIndex] = '\0';

    if (g_count >= LINE_QUEUE_CAP) {
        g_droppedLineCount++;
        resetRxState();
        return;
    }

    g_queue[g_tail] = line;
    g_tail = static_cast<uint8_t>((g_tail + 1) % LINE_QUEUE_CAP);
    g_count++;
    resetRxState();
}

} 

void serialReaderInit(HardwareSerial& port) {
    g_serial = &port;
    g_rxIndex = 0;
    g_overflowMode = false;
    g_head = 0;
    g_tail = 0;
    g_count = 0;
    g_overflowCount = 0;
    g_droppedLineCount = 0;
}

void serialReaderPoll() {
    if (g_serial == nullptr) {
        return;
    }

    while (g_serial->available() > 0) {
        const char c = static_cast<char>(g_serial->read());

        if (c == '\r') {
            continue;
        }

        if (c == '\n') {
            if (g_overflowMode) {
                g_overflowMode = false;
                resetRxState();
                continue;
            }

            pushReadyLine();
            continue;
        }

        if (g_overflowMode) {
            continue;
        }

        if (g_rxIndex < (RX_BUFFER_CAP - 1)) {
            g_rxBuffer[g_rxIndex++] = c;
            continue;
        }

        g_overflowMode = true;
        g_overflowCount++;
        resetRxState();
    }
}

bool serialReaderHasLine() {
    return g_count > 0;
}

bool serialReaderPopLine(SerialLine& out) {
    if (g_count == 0) {
        return false;
    }

    out = g_queue[g_head];
    g_head = static_cast<uint8_t>((g_head + 1) % LINE_QUEUE_CAP);
    g_count--;
    return true;
}

uint32_t serialReaderOverflowCount() {
    return g_overflowCount;
}

uint32_t serialReaderDroppedLineCount() {
    return g_droppedLineCount;
}
