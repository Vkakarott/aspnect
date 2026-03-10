from __future__ import annotations

from dataclasses import dataclass

import cv2
import mediapipe as mp


@dataclass(frozen=True)
class Landmark:
    x: float
    y: float


@dataclass(frozen=True)
class HandState:
    index_tip: Landmark
    thumb_tip: Landmark
    middle_tip: Landmark
    ring_tip: Landmark
    pinky_tip: Landmark
    index_pip: Landmark
    middle_pip: Landmark
    ring_pip: Landmark
    pinky_pip: Landmark

    def is_index_only(self) -> bool:
        return (
            self.index_tip.y < self.index_pip.y
            and self.middle_tip.y > self.middle_pip.y
            and self.ring_tip.y > self.ring_pip.y
            and self.pinky_tip.y > self.pinky_pip.y
        )

    def thumb_index_distance(self) -> float:
        dx = self.thumb_tip.x - self.index_tip.x
        dy = self.thumb_tip.y - self.index_tip.y
        return (dx * dx + dy * dy) ** 0.5


class HandTracker:
    def __init__(
        self,
        *,
        min_detection_confidence: float,
        min_tracking_confidence: float,
        max_num_hands: int,
    ) -> None:
        solutions = getattr(mp, "solutions", None)
        if solutions is None:
            try:
                from mediapipe.python import solutions as mp_python_solutions
            except Exception as exc:
                raise RuntimeError(
                    "MediaPipe sem API de solutions neste ambiente. "
                    "Use Python 3.11 com mediapipe >=0.10.30,<0.11."
                ) from exc
            solutions = mp_python_solutions

        self._mp_hands = solutions.hands
        self._hands = self._mp_hands.Hands(
            static_image_mode=False,
            model_complexity=1,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._drawer = solutions.drawing_utils

    def close(self) -> None:
        self._hands.close()

    def detect(self, frame_bgr) -> tuple[HandState | None, object | None]:
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        result = self._hands.process(frame_rgb)

        if not result.multi_hand_landmarks:
            return None, None

        hand_landmarks = result.multi_hand_landmarks[0]
        lm = hand_landmarks.landmark
        state = HandState(
            index_tip=Landmark(lm[8].x, lm[8].y),
            thumb_tip=Landmark(lm[4].x, lm[4].y),
            middle_tip=Landmark(lm[12].x, lm[12].y),
            ring_tip=Landmark(lm[16].x, lm[16].y),
            pinky_tip=Landmark(lm[20].x, lm[20].y),
            index_pip=Landmark(lm[6].x, lm[6].y),
            middle_pip=Landmark(lm[10].x, lm[10].y),
            ring_pip=Landmark(lm[14].x, lm[14].y),
            pinky_pip=Landmark(lm[18].x, lm[18].y),
        )

        return state, hand_landmarks

    def draw_landmarks(self, frame_bgr, hand_landmarks: object | None) -> None:
        if hand_landmarks is None:
            return
        self._drawer.draw_landmarks(
            frame_bgr,
            hand_landmarks,
            self._mp_hands.HAND_CONNECTIONS,
        )
