"""
main.py
───────
Driver Monitoring System — Webcam bilan ishga tushirish.

Foydalanish:
    python main.py

Tugmalar:
    q - chiqish
    r - statistikani reset qilish
    s - alarmni yoqish/o'chirish
"""

import cv2
import time
import sys

from src.drowsiness_detector import DrowsinessDetector
from src.config import (
    CAMERA_INDEX,
    FRAME_WIDTH,
    FRAME_HEIGHT,
    FPS,
    DriverState,
    COLOR_AWAKE,
    COLOR_DROWSY,
    COLOR_SLEEPING,
    SHOW_LANDMARKS,
    SHOW_EAR_VALUE,
    SHOW_FPS,
    EAR_THRESHOLD,
)


def get_state_color(state: str) -> tuple:
    """Holatga mos rangni qaytaradi."""
    if state == DriverState.AWAKE:
        return COLOR_AWAKE
    elif state == DriverState.DROWSY:
        return COLOR_DROWSY
    elif state == DriverState.SLEEPING:
        return COLOR_SLEEPING
    else:  # NO_FACE
        return (128, 128, 128)


def draw_info_panel(frame, result: dict, fps: float):
    """Frame ustiga ma'lumotlarni chizadi."""
    h, w = frame.shape[:2]
    state = result['state']
    ear = result['ear']
    closed_duration = result['closed_duration']

    color = get_state_color(state)

    # Yuqori qora panel
    cv2.rectangle(frame, (0, 0), (w, 80), (0, 0, 0), -1)

    # Holat (katta matn)
    cv2.putText(frame, f"STATUS: {state}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    # EAR qiymati
    if SHOW_EAR_VALUE:
        cv2.putText(frame, f"EAR: {ear:.3f} (threshold: {EAR_THRESHOLD})",
                    (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    # FPS
    if SHOW_FPS:
        cv2.putText(frame, f"FPS: {fps:.1f}", (w - 120, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    # Ko'z yopiq turgan vaqt
    if state in [DriverState.DROWSY, DriverState.SLEEPING]:
        cv2.putText(frame, f"Eyes closed: {closed_duration:.1f}s",
                    (w - 220, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    # Pastki katta ogohlantirish
    if state == DriverState.SLEEPING:
        warning = "!!! WAKE UP !!!"
        (tw, th), _ = cv2.getTextSize(warning, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)
        x = (w - tw) // 2
        y = h - 30

        cv2.rectangle(frame, (x - 20, y - th - 10),
                      (x + tw + 20, y + 10), (0, 0, 255), -1)
        cv2.putText(frame, warning, (x, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)


def main():
    print("=" * 60)
    print("  Driver Monitoring System")
    print("=" * 60)
    print("\nIshga tushirilmoqda...")

    # Kamerani ochish
    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():
        print(f"❌ Xato: Kamera #{CAMERA_INDEX} ochilmadi!")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, FPS)

    # Detector
    detector = DrowsinessDetector(enable_alarm=True)

    print("✅ Tayyor!\n")
    print("Tugmalar:")
    print("  q - chiqish")
    print("  r - reset")
    print("  s - alarm on/off\n")

    # FPS hisoblash
    fps_counter = 0
    fps_start_time = time.time()
    current_fps = 0.0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Selfie effekt
            frame = cv2.flip(frame, 1)

            # Detection
            result = detector.process_frame(frame)

            # Ko'zlarni chizish
            if SHOW_LANDMARKS and result['eye_data']:
                frame = detector.eye_detector.draw_eyes(
                    frame, result['eye_data'],
                    color=get_state_color(result['state'])
                )

            # FPS
            fps_counter += 1
            if fps_counter >= 30:
                elapsed = time.time() - fps_start_time
                current_fps = fps_counter / elapsed
                fps_counter = 0
                fps_start_time = time.time()

            # UI
            draw_info_panel(frame, result, current_fps)

            cv2.imshow("Driver Monitoring System", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                detector = DrowsinessDetector(enable_alarm=True)
                print("🔄 Reset")
            elif key == ord('s'):
                detector.enable_alarm = not detector.enable_alarm
                if not detector.enable_alarm:
                    detector._stop_alarm()
                print(f"🔊 Alarm: {'ON' if detector.enable_alarm else 'OFF'}")

    except KeyboardInterrupt:
        print("\nCtrl+C")

    finally:
        stats = detector.get_statistics()
        print("\n" + "=" * 60)
        print(f"Frames: {stats['total_frames']}")
        print(f"Face rate: {stats['face_detection_rate'] * 100:.1f}%")
        print(f"Alarms: {stats['alarm_count']}")
        print("=" * 60)

        detector.cleanup()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()