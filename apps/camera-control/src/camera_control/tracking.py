from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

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
        hand_landmarker_task_path: str,
    ) -> None:
        self._backend = "unknown"
        self._hands = None
        self._drawer = None
        self._mp_hands = None
        self._task_landmarker = None
        self._task_connections = None

        solutions = getattr(mp, "solutions", None)
        if solutions is not None and hasattr(solutions, "hands"):
            self._backend = "solutions"
            self._mp_hands = solutions.hands
            self._hands = self._mp_hands.Hands(
                static_image_mode=False,
                model_complexity=1,
                max_num_hands=max_num_hands,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence,
            )
            self._drawer = solutions.drawing_utils
            return

        task_path = Path(hand_landmarker_task_path)
        if not task_path.exists():
            raise RuntimeError(
                "MediaPipe sem backend solutions e modelo task ausente. "
                "Baixe hand_landmarker.task para "
                f"'{task_path}'."
            )

        self._backend = "tasks"
        vision = mp.tasks.vision
        options = vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(task_path)),
            running_mode=vision.RunningMode.IMAGE,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_tracking_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._task_landmarker = vision.HandLandmarker.create_from_options(options)
        self._task_connections = vision.HandLandmarksConnections.HAND_CONNECTIONS

    def close(self) -> None:
        if self._backend == "solutions" and self._hands is not None:
            self._hands.close()
        if self._backend == "tasks" and self._task_landmarker is not None:
            self._task_landmarker.close()

    def detect(self, frame_bgr) -> tuple[HandState | None, object | None]:
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

        if self._backend == "solutions":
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

        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        result = self._task_landmarker.detect(mp_image)
        if not result.hand_landmarks:
            return None, None

        landmarks = result.hand_landmarks[0]
        state = HandState(
            index_tip=Landmark(landmarks[8].x, landmarks[8].y),
            thumb_tip=Landmark(landmarks[4].x, landmarks[4].y),
            middle_tip=Landmark(landmarks[12].x, landmarks[12].y),
            ring_tip=Landmark(landmarks[16].x, landmarks[16].y),
            pinky_tip=Landmark(landmarks[20].x, landmarks[20].y),
            index_pip=Landmark(landmarks[6].x, landmarks[6].y),
            middle_pip=Landmark(landmarks[10].x, landmarks[10].y),
            ring_pip=Landmark(landmarks[14].x, landmarks[14].y),
            pinky_pip=Landmark(landmarks[18].x, landmarks[18].y),
        )
        return state, landmarks

    def draw_landmarks(self, frame_bgr, hand_landmarks: object | None) -> None:
        if hand_landmarks is None:
            return

        if self._backend == "solutions":
            self._drawer.draw_landmarks(
                frame_bgr,
                hand_landmarks,
                self._mp_hands.HAND_CONNECTIONS,
            )
            return

        h, w = frame_bgr.shape[:2]
        landmarks = hand_landmarks

        for conn in self._task_connections:
            start = landmarks[conn.start]
            end = landmarks[conn.end]
            sx = int(start.x * w)
            sy = int(start.y * h)
            ex = int(end.x * w)
            ey = int(end.y * h)
            cv2.line(frame_bgr, (sx, sy), (ex, ey), (0, 255, 0), 1, cv2.LINE_AA)

        for lm in landmarks:
            x = int(lm.x * w)
            y = int(lm.y * h)
            cv2.circle(frame_bgr, (x, y), 2, (0, 255, 255), -1)
