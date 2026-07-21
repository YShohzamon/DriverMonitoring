"""
drowsiness_detector.py
──────────────────────
Asosiy drowsiness detection mantig'i.

Barcha komponentlarni birlashtiradi:
- Ko'zlarni topish (EyeDetector)
- EAR hisoblash
- Vaqtni kuzatish
- Holatni aniqlash (AWAKE/DROWSY/SLEEPING)
- Alarm chaqirish
"""

import time
from typing import Optional
import numpy as np

from src.eye_detection import EyeDetector
from src.ear_calculation import calculate_average_ear
from src.alarm import AlarmService
from src.config import (
    EAR_THRESHOLD,
    DROWSY_TIME_THRESHOLD,
    DriverState,
    ALARM_SOUND_PATH,
    ALARM_VOLUME,
)


class DrowsinessDetector:
    """
    Haydovchining uxlab qolish holatini aniqlaydi.

    Holatlar mantiqi:
    ─────────────────
    1. AWAKE: EAR > threshold (ko'z ochiq)
    2. DROWSY: EAR < threshold, lekin 2 soniyadan kam
    3. SLEEPING: EAR < threshold, 2+ soniya — UXLAB QOLDI!
    4. NO_FACE: Yuz topilmadi
    """

    def __init__(self,
                 ear_threshold: float = EAR_THRESHOLD,
                 drowsy_time: float = DROWSY_TIME_THRESHOLD,
                 enable_alarm: bool = True):
        """
        Args:
            ear_threshold: Ko'z yopiq EAR qiymati
            drowsy_time: Alarm chaqirilguncha soniya
            enable_alarm: Alarm tovushini yoqish/o'chirish
        """
        self.ear_threshold = ear_threshold
        self.drowsy_time = drowsy_time
        self.enable_alarm = enable_alarm

        # Komponentlar
        self.eye_detector = EyeDetector()
        self.alarm = AlarmService(ALARM_SOUND_PATH, ALARM_VOLUME) if enable_alarm else None

        # Holat o'zgaruvchilari
        self.current_state = DriverState.AWAKE
        self.eye_closed_start_time: Optional[float] = None
        self.current_ear: float = 0.0

        # Statistika
        self.total_frames = 0
        self.frames_with_face = 0
        self.alarm_count = 0

    def process_frame(self, frame: np.ndarray) -> dict:
        """
        Bitta frame'ni qayta ishlaydi.

        Args:
            frame: BGR rasm

        Returns:
            {
                'state': str (DriverState),
                'ear': float,
                'eye_data': dict yoki None,
                'closed_duration': float (soniyada)
            }
        """
        self.total_frames += 1

        # 1. Ko'zlarni topish
        eye_data = self.eye_detector.detect_eyes(frame)

        if eye_data is None:
            # Yuz topilmadi
            self.current_state = DriverState.NO_FACE
            self.eye_closed_start_time = None
            self._stop_alarm()

            return {
                'state': self.current_state,
                'ear': 0.0,
                'eye_data': None,
                'closed_duration': 0.0
            }

        self.frames_with_face += 1

        # 2. EAR hisoblash
        self.current_ear = calculate_average_ear(
            eye_data['left_eye'],
            eye_data['right_eye']
        )

        # 3. Holatni aniqlash
        closed_duration = self._update_state()

        return {
            'state': self.current_state,
            'ear': self.current_ear,
            'eye_data': eye_data,
            'closed_duration': closed_duration
        }

    def _update_state(self) -> float:
        """
        EAR va vaqt asosida holatni yangilaydi.

        Returns:
            Ko'z yopiq turgan vaqt (soniyada)
        """
        current_time = time.time()
        closed_duration = 0.0

        if self.current_ear < self.ear_threshold:
            # Ko'z YOPIQ

            if self.eye_closed_start_time is None:
                # Endigina yopildi — timerni ishga tushiramiz
                self.eye_closed_start_time = current_time
                self.current_state = DriverState.DROWSY
            else:
                # Ko'z yopilganidan beri qancha vaqt o'tgan?
                closed_duration = current_time - self.eye_closed_start_time

                if closed_duration >= self.drowsy_time:
                    # 2+ soniya — UXLAB QOLDI!
                    if self.current_state != DriverState.SLEEPING:
                        self.alarm_count += 1
                    self.current_state = DriverState.SLEEPING
                    self._start_alarm()
                else:
                    self.current_state = DriverState.DROWSY
        else:
            # Ko'z OCHIQ — reset
            self.eye_closed_start_time = None
            self.current_state = DriverState.AWAKE
            self._stop_alarm()

        return closed_duration

    def _start_alarm(self):
        """Alarmni ishga tushirish."""
        if self.enable_alarm and self.alarm:
            self.alarm.play()

    def _stop_alarm(self):
        """Alarmni to'xtatish."""
        if self.enable_alarm and self.alarm:
            self.alarm.stop()

    def get_statistics(self) -> dict:
        """Statistikani qaytaradi."""
        return {
            'total_frames': self.total_frames,
            'frames_with_face': self.frames_with_face,
            'face_detection_rate': (
                self.frames_with_face / self.total_frames
                if self.total_frames > 0 else 0
            ),
            'alarm_count': self.alarm_count,
            'current_ear': self.current_ear,
            'current_state': self.current_state,
        }

    def cleanup(self):
        """Resurslarni tozalash."""
        self._stop_alarm()
        self.eye_detector.close()
        if self.alarm:
            self.alarm.cleanup()