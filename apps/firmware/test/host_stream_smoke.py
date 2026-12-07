#!/usr/bin/env python3
"""Host-side smoke test for serial protocol v1, for any supported device.

Sends DRAW/CLEAR/PING frames for a fixed duration to validate stability.
The canvas size must match the device profile, e.g.:
  esp32c3-042: --width 72 --height 32
  heltec-v2:   --width 128 --height 64
"""

from __future__ import annotations

import argparse
import random
import time

import serial


def frame_crc(prefix: str) -> str:
    crc = 0
    for b in prefix.encode("ascii"):
        crc ^= b
    return f"{crc:02X}"


def make_frame(frame_type: str, seq: int, payload: str) -> str:
    prefix = f"{frame_type}|{seq}|{payload}|"
    return f"{prefix}{frame_crc(prefix[:-1])}\n"


def make_draw_payload(
    last_xy: tuple[int, int], width: int, height: int
) -> tuple[str, tuple[int, int]]:
    points: list[str] = []
    x, y = last_xy

    for _ in range(random.randint(2, 8)):
        x = max(0, min(width - 1, x + random.randint(-2, 2)))
        y = max(0, min(height - 1, y + random.randint(-2, 2)))
        points.append(f"{x},{y}")

    return ";".join(points), (x, y)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", required=True)
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--seconds", type=int, default=600)
    parser.add_argument("--fps", type=float, default=20.0)
    parser.add_argument(
        "--width", type=int, required=True, help="Canvas width of the device"
    )
    parser.add_argument(
        "--height", type=int, required=True, help="Canvas height of the device"
    )
    args = parser.parse_args()

    period = 1.0 / args.fps
    end_ts = time.time() + args.seconds
    seq = 1
    last_xy = (args.width // 2, args.height // 2)

    with serial.Serial(args.port, args.baud, timeout=0.05) as ser:
        ser.reset_input_buffer()
        ser.reset_output_buffer()

        print(
            f"Streaming to {args.port} at {args.baud} for {args.seconds}s ({args.fps:.1f} fps)"
        )
        print("Press Ctrl+C to stop")

        while time.time() < end_ts:
            started = time.time()

            if seq % 200 == 0:
                frame = make_frame("CLEAR", seq, "-")
            elif seq % 50 == 0:
                frame = make_frame("PING", seq, "-")
            else:
                payload, last_xy = make_draw_payload(last_xy, args.width, args.height)
                frame = make_frame("DRAW", seq, payload)

            ser.write(frame.encode("ascii"))
            seq = (seq + 1) % 65536

            elapsed = time.time() - started
            sleep_for = period - elapsed
            if sleep_for > 0:
                time.sleep(sleep_for)

        print("Smoke stream finished")


if __name__ == "__main__":
    main()
