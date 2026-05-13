"""
eye_detection.py
────────────────
MediaPipe Face Mesh yordamida yuzdan ko'z landmark'larini topish.

MediaPipe Face Mesh:
- 468 ta 3D landmark beradi
- Real-time ishlaydi (CPU'da ham)
- Yuzning har bir qismini aniq topadi
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, Tuple

from src.config import LEFT_EYE_LANDMARKS, RIGHT_EYE_LANDMARKS


class EyeDetector:
    """
    MediaPipe Face Mesh yordamida ko'zlarni topadigan klass.
    """

    def __init__(self,
                 min_detection_confidence: float = 0.5,
                 min_tracking_confidence: float = 0.5):
        """
        Args:
            min_detection_confidence: Yuz topishda minimal ishonch (0-1)
            min_tracking_confidence: Yuzni kuzatishda minimal ishonch (0-1)
        """
        self.mp_face_mesh = mp.solutions.face_mesh

        # Face Mesh modeli sozlamalari:
        # - static_image_mode=False: video uchun (kuzatish ishlaydi, tezroq)
        # - max_num_faces=1: faqat bitta yuz (haydovchi)
        # - refine_landmarks=True: ko'z va lab atrofini aniqroq topadi
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )

    def detect_eyes(self, frame: np.ndarray) -> Optional[dict]:
        """
        Frame'dan yuz va ko'zlarni topadi.

        Args:
            frame: BGR formatdagi rasm (OpenCV'dan)

        Returns:
            Yuz topilsa:
                {
                    'left_eye': [(x, y), ...] - 6 ta nuqta,
                    'right_eye': [(x, y), ...] - 6 ta nuqta,
                    'all_landmarks': barcha 468 nuqta
                }
            Yuz topilmasa: None
        """
        # MediaPipe RGB kutadi, OpenCV BGR beradi — konvertatsiya
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Performance uchun: faqat o'qish rejimi
        rgb_frame.flags.writeable = False

        # Yuzni topish
        results = self.face_mesh.process(rgb_frame)

        rgb_frame.flags.writeable = True

        # Yuz topilmagan bo'lsa
        if not results.multi_face_landmarks:
            return None

        # Birinchi (va yagona) yuz
        face_landmarks = results.multi_face_landmarks[0]

        # Frame o'lchamlari (piksel koordinatalariga o'tkazish uchun)
        h, w = frame.shape[:2]

        # MediaPipe normalized koordinatalar beradi (0.0 - 1.0)
        # Ularni piksel koordinatalariga aylantiramiz
        all_landmarks = []
        for landmark in face_landmarks.landmark:
            x = int(landmark.x * w)
            y = int(landmark.y * h)
            all_landmarks.append((x, y))

        # Ko'z landmark'larini ajratib olish
        left_eye = [all_landmarks[i] for i in LEFT_EYE_LANDMARKS]
        right_eye = [all_landmarks[i] for i in RIGHT_EYE_LANDMARKS]

        return {
            'left_eye': left_eye,
            'right_eye': right_eye,
            'all_landmarks': all_landmarks
        }

    def draw_eyes(self,
                  frame: np.ndarray,
                  eye_data: dict,
                  color: Tuple[int, int, int] = (0, 255, 255)) -> np.ndarray:
        """
        Frame'da ko'zlarni chizadi (vizualizatsiya uchun).

        Args:
            frame: BGR rasm
            eye_data: detect_eyes() natijasi
            color: BGR rangi

        Returns:
            Ko'zlar chizilgan frame
        """
        if eye_data is None:
            return frame

        # Nuqtalarni chizish
        for point in eye_data['left_eye']:
            cv2.circle(frame, point, 2, color, -1)

        for point in eye_data['right_eye']:
            cv2.circle(frame, point, 2, color, -1)

        # Ko'z konturi (nuqtalarni birlashtiradigan chiziq)
        left_points = np.array(eye_data['left_eye'], dtype=np.int32)
        right_points = np.array(eye_data['right_eye'], dtype=np.int32)

        cv2.polylines(frame, [left_points], True, color, 1)
        cv2.polylines(frame, [right_points], True, color, 1)

        return frame

    def close(self):
        """Resurslarni tozalash."""
        self.face_mesh.close()