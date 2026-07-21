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
    EAR_THRESHOLD,
    OPEN,
    CLOSED,
    DROWSY_TIME_THRESHOLD,
)

WINDOW_NAME = "Driver Monitoring"

# HUD o'lchamlari
SIDEBAR_W = 168
HUD_MARGIN = 10
HUD_LINE = 22


def get_state_color(state: str) -> tuple:
    if state == DriverState.AWAKE:
        return COLOR_AWAKE
    if state == DriverState.DROWSY:
        return COLOR_DROWSY
    if state == DriverState.SLEEPING:
        return COLOR_SLEEPING
    return (140, 140, 140)


def _blend_rect(frame, x1, y1, x2, y2, color, alpha=0.72):
    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
    cv2.addWeighted(overlay, alpha, frame, 1.0 - alpha, 0, frame)


def _txt(frame, text, x, y, scale=0.45, color=(220, 220, 220), thick=1, bold=False):
    if bold:
        cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale,
                    (0, 0, 0), thick + 1, cv2.LINE_AA)
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale,
                color, thick, cv2.LINE_AA)


def _bar(frame, x, y, w, h, progress, fill, bg=(45, 45, 45)):
    progress = max(0.0, min(1.0, progress))
    cv2.rectangle(frame, (x, y), (x + w, y + h), bg, -1)
    if progress > 0:
        cv2.rectangle(frame, (x, y), (x + int(w * progress), y + h), fill, -1)
    cv2.rectangle(frame, (x, y), (x + w, y + h), (80, 80, 80), 1)


def _divider(frame, x1, x2, y, color=(60, 60, 60)):
    cv2.line(frame, (x1, y), (x2, y), color, 1)


def draw_hud(frame, result: dict, fps: float, stats: dict, alarm_on: bool):
    """Ixcham HUD — o'ng sidebar + yuqori badge + pastki yordam."""
    h, w = frame.shape[:2]
    state = result["state"]
    ear = result["ear"]
    closed = result["closed_duration"]
    color = get_state_color(state)

    # ── O'ng sidebar ──
    sx = w - SIDEBAR_W - HUD_MARGIN
    sy = HUD_MARGIN
    sh = h - HUD_MARGIN * 2 - 28  # pastki help uchun joy

    _blend_rect(frame, sx, sy, w - HUD_MARGIN, sy + sh, (18, 22, 32))
    # Holat rangi bilan chap chekka
    cv2.rectangle(frame, (sx, sy), (sx + 3, sy + sh), color, -1)

    cx = sx + 14
    cy = sy + 20
    inner_r = w - HUD_MARGIN - 10

    # Sarlavha
    _txt(frame, "DRIVER MON", cx, cy, 0.38, (120, 130, 150))
    cy += 6
    _divider(frame, cx, inner_r, cy)
    cy += 16

    # Holat badge
    cv2.circle(frame, (cx + 6, cy - 5), 6, color, -1)
    _txt(frame, state, cx + 18, cy, 0.55, color, 2, bold=True)
    cy += HUD_LINE

    # EAR
    _txt(frame, "EAR", cx, cy, 0.38, (130, 140, 160))
    _txt(frame, f"{ear:.3f}", inner_r - 55, cy, 0.48, (255, 255, 255), 1, bold=True)
    cy += 8

    ear_range = float(OPEN - CLOSED) if OPEN != CLOSED else 1.0
    ear_norm = max(0.0, min(1.0, (ear - CLOSED) / ear_range))
    _bar(frame, cx, cy, inner_r - cx, 7, ear_norm, color)
    # Threshold chizig'i
    thr_x = cx + int((inner_r - cx) * (EAR_THRESHOLD - CLOSED) / ear_range)
    thr_x = max(cx, min(inner_r, thr_x))
    cv2.line(frame, (thr_x, cy - 1), (thr_x, cy + 8), (255, 255, 255), 1)
    cy += 14
    _txt(frame, f"thr {EAR_THRESHOLD:.3f}", cx, cy, 0.35, (100, 110, 130))
    cy += HUD_LINE

    # Ko'z yopiq (faqat kerak bo'lsa)
    if state in (DriverState.DROWSY, DriverState.SLEEPING):
        _divider(frame, cx, inner_r, cy - 6)
        cy += 10
        _txt(frame, "Yopiq", cx, cy, 0.38, (130, 140, 160))
        _txt(frame, f"{closed:.1f}s", inner_r - 40, cy, 0.48, color, 1, bold=True)
        cy += 8
        closed_norm = closed / DROWSY_TIME_THRESHOLD if DROWSY_TIME_THRESHOLD else 0
        _bar(frame, cx, cy, inner_r - cx, 7, closed_norm, color)
        cy += 18

    _divider(frame, cx, inner_r, cy)
    cy += 14

    # Statistika (ixcham 2 ustun)
    _txt(frame, "FPS", cx, cy, 0.36, (110, 120, 140))
    _txt(frame, f"{fps:.0f}", cx + 42, cy, 0.42, (200, 210, 230))
    _txt(frame, "Yuz", cx + 80, cy, 0.36, (110, 120, 140))
    face_pct = stats["face_detection_rate"] * 100
    _txt(frame, f"{face_pct:.0f}%", cx + 112, cy, 0.42, (200, 210, 230))
    cy += HUD_LINE

    _txt(frame, "Frame", cx, cy, 0.36, (110, 120, 140))
    _txt(frame, str(stats["total_frames"]), cx + 50, cy, 0.42, (200, 210, 230))
    cy += HUD_LINE

    _txt(frame, "Alarm", cx, cy, 0.36, (110, 120, 140))
    _txt(frame, str(stats["alarm_count"]), cx + 50, cy, 0.42, (200, 210, 230))
    cy += HUD_LINE

    alarm_label = "ON" if alarm_on else "OFF"
    alarm_clr = (0, 200, 100) if alarm_on else (100, 100, 100)
    _txt(frame, "Ovoz", cx, cy, 0.36, (110, 120, 140))
    _txt(frame, alarm_label, cx + 50, cy, 0.42, alarm_clr)

    # ── Yuqori chap: kichik holat ──
    badge_w = 120
    _blend_rect(frame, HUD_MARGIN, HUD_MARGIN,
                HUD_MARGIN + badge_w, HUD_MARGIN + 32, (18, 22, 32), 0.65)
    cv2.circle(frame, (HUD_MARGIN + 14, HUD_MARGIN + 16), 5, color, -1)
    _txt(frame, state, HUD_MARGIN + 26, HUD_MARGIN + 22, 0.48, color, 1, bold=True)

    # ── SLEEPING ogohlantirish ──
    if state == DriverState.SLEEPING and int(time.time() * 2) % 2 == 0:
        msg = "WAKE UP!"
        (tw, _), _ = cv2.getTextSize(msg, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 2)
        bx = (w - SIDEBAR_W) // 2 - tw // 2
        by = h // 2
        _blend_rect(frame, bx - 16, by - 28, bx + tw + 16, by + 10, (0, 0, 180), 0.85)
        _txt(frame, msg, bx, by, 0.9, (255, 255, 255), 2, bold=True)

    # ── Pastki yordam (ingichka) ──
    _blend_rect(frame, 0, h - 24, w, h, (12, 14, 20), 0.75)
    _txt(frame, "Q chiqish   R reset   S ovoz", HUD_MARGIN + 4, h - 7, 0.38, (150, 160, 180))


def main():
    print("=" * 50)
    print("  Driver Monitoring System")
    print("=" * 50)

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print(f"Xato: Kamera #{CAMERA_INDEX} ochilmadi!")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, FPS)

    detector = DrowsinessDetector(enable_alarm=True)

    print("Tayyor!  q=chiqish  r=reset  s=ovoz\n")

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, FRAME_WIDTH, FRAME_HEIGHT)

    fps_counter = 0
    fps_start = time.time()
    current_fps = 0.0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            result = detector.process_frame(frame)

            if SHOW_LANDMARKS and result["eye_data"]:
                frame = detector.eye_detector.draw_eyes(
                    frame, result["eye_data"],
                    color=get_state_color(result["state"]),
                )

            fps_counter += 1
            if fps_counter >= 20:
                current_fps = fps_counter / (time.time() - fps_start)
                fps_counter = 0
                fps_start = time.time()

            draw_hud(frame, result, current_fps,
                     detector.get_statistics(), detector.enable_alarm)

            cv2.imshow(WINDOW_NAME, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("r"):
                alarm = detector.enable_alarm
                detector.cleanup()
                detector = DrowsinessDetector(enable_alarm=alarm)
                print("Reset")
            if key == ord("s"):
                detector.enable_alarm = not detector.enable_alarm
                if not detector.enable_alarm:
                    detector._stop_alarm()
                print(f"Ovoz: {'ON' if detector.enable_alarm else 'OFF'}")

    except KeyboardInterrupt:
        pass
    finally:
        stats = detector.get_statistics()
        print(f"\nFrame: {stats['total_frames']}  "
              f"Yuz: {stats['face_detection_rate']*100:.0f}%  "
              f"Alarm: {stats['alarm_count']}")
        detector.cleanup()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
