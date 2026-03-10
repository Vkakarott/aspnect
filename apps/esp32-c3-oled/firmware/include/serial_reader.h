#ifndef SERIAL_READER_H
#define SERIAL_READER_H

#include <Arduino.h>

struct SerialLine {
    char data[256];
    uint16_t len;
};

void serialReaderInit(HardwareSerial& port);
void serialReaderPoll();
bool serialReaderHasLine();
bool serialReaderPopLine(SerialLine& out);
uint32_t serialReaderOverflowCount();
uint32_t serialReaderDroppedLineCount();

#endif
