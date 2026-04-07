import cv2
import numpy as np
import math
import time
import threading
import urllib.request
import os



import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.vision import FaceLandmarker, FaceLandmarkerOptions, RunningMode
from mediapipe.tasks.python.vision import FaceLandmarker, FaceLandmarkerOptions
# ──────────────────────────────────────────────────────────────────────────────
# SOZLAMALAR
# ──────────────────────────────────────────────────────────────────────────────
EAR_THRESHOLD      = 0.22
EAR_CONSEC_FRAMES  = 40
MAR_THRESHOLD      = 0.55
MAR_CONSEC_FRAMES  = 25
HEAD_ANGLE_THRESH  = 15
HEAD_CONSEC_FRAMES = 50

MODEL_PATH = "face_landmarker.task"
MODEL_URL  = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"

# ──────────────────────────────────────────────────────────────────────────────
# Landmark indekslari (468 nuqta modeli)
# ──────────────────────────────────────────────────────────────────────────────
LEFT_EYE  = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33,  160, 158, 133, 153, 144]
MOUTH_TOP    = 13
MOUTH_BOTTOM = 14
MOUTH_LEFT   = 61
MOUTH_RIGHT  = 291

FACE_3D = np.array([
    [0.0,    0.0,    0.0   ],
    [0.0,  -330.0,  -65.0  ],
    [-225.0, 170.0, -135.0 ],
    [225.0,  170.0, -135.0 ],
    [-150.0,-150.0, -125.0 ],
    [150.0, -150.0, -125.0 ],
], dtype=np.float64)
FACE_LM_IDS = [1, 152, 33, 263, 61, 291]


# ──────────────────────────────────────────────────────────────────────────────
# Model yuklab olish
# ──────────────────────────────────────────────────────────────────────────────
def download_model():
    if os.path.exists(MODEL_PATH):
        print(f"✅ Model mavjud: {MODEL_PATH}")
        return True
    print("⬇️  face_landmarker.task modeli yuklanmoqda (~30MB, bir marta)...")
    try:
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("✅ Model yuklandi.")
        return True
    except Exception as e:
        print(f"❌ Modelni yuklab bo'lmadi: {e}")
        print("   Qo'lda yuklab oling:")
        print(f"   {MODEL_URL}")
        return False


# ──────────────────────────────────────────────────────────────────────────────
# Ovozli signal
# ──────────────────────────────────────────────────────────────────────────────
def _beep(freq, duration, repeat):
    try:
        import pygame
        pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
        t = np.linspace(0, duration, int(44100 * duration), False)
        wave = (np.sin(2 * np.pi * freq * t) * 32767).astype(np.int16)
        sound = pygame.sndarray.make_sound(wave)
        for _ in range(repeat):
            sound.play()
            time.sleep(duration + 0.05)
    except Exception:
        print("\a" * repeat)

def alarm(freq=880, repeat=3):
    threading.Thread(target=_beep, args=(freq, 0.3, repeat), daemon=True).start()


# ──────────────────────────────────────────────────────────────────────────────
# Hisob funksiyalari
# ──────────────────────────────────────────────────────────────────────────────
def d(p1, p2):
    return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

def calc_ear(lm, ids, w, h):
    pts = [(lm[i].x * w, lm[i].y * h) for i in ids]
    A = d(pts[1], pts[5])
    B = d(pts[2], pts[4])
    C = d(pts[0], pts[3])
    return (A + B) / (2.0 * C + 1e-6)

def calc_mar(lm, w, h):
    top    = (lm[MOUTH_TOP].x*w,    lm[MOUTH_TOP].y*h)
    bottom = (lm[MOUTH_BOTTOM].x*w, lm[MOUTH_BOTTOM].y*h)
    left   = (lm[MOUTH_LEFT].x*w,   lm[MOUTH_LEFT].y*h)
    right  = (lm[MOUTH_RIGHT].x*w,  lm[MOUTH_RIGHT].y*h)
    return d(top, bottom) / (d(left, right) + 1e-6)

def calc_head(lm, w, h):
    pts2d = np.array([(lm[i].x*w, lm[i].y*h) for i in FACE_LM_IDS], dtype=np.float64)
    fl = float(w)
    cam = np.array([[fl,0,w/2],[0,fl,h/2],[0,0,1]], dtype=np.float64)
    ok, rvec, _ = cv2.solvePnP(FACE_3D, pts2d, cam, np.zeros((4,1)))
    if not ok:
        return 0.0, 0.0
    rmat, _ = cv2.Rodrigues(rvec)
    angles, *_ = cv2.RQDecomp3x3(rmat)
    return angles[0]*360, angles[1]*360


# ──────────────────────────────────────────────────────────────────────────────
# UI yordamchilari
# ──────────────────────────────────────────────────────────────────────────────
def draw_bar(frame, label, val, max_val, color, y):
    bw = min(int(val / max_val * 200), 200)
    cv2.rectangle(frame, (10, y), (210, y+16), (50,50,50), -1)
    cv2.rectangle(frame, (10, y), (10+bw, y+16), color, -1)
    cv2.putText(frame, f"{label}: {val:.2f}", (215, y+13),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, (210,210,210), 1)

def draw_alert(frame, text, color):
    h, w = frame.shape[:2]
    ov = frame.copy()
    cv2.rectangle(ov, (0, h//2-55), (w, h//2+55), color, -1)
    cv2.addWeighted(ov, 0.5, frame, 0.5, 0, frame)
    cv2.putText(frame, text, (w//2 - len(text)*10, h//2+12),
                cv2.FONT_HERSHEY_DUPLEX, 1.0, (255,255,255), 2)

def draw_eye_outline(frame, lm, ids, w, h, color=(0,255,100)):
    pts = [(int(lm[i].x*w), int(lm[i].y*h)) for i in ids]
    for j in range(len(pts)):
        cv2.line(frame, pts[j], pts[(j+1)%len(pts)], color, 1)
    for p in pts:
        cv2.circle(frame, p, 2, color, -1)

def draw_mouth_outline(frame, lm, w, h):
    pts = [(int(lm[i].x*w), int(lm[i].y*h))
           for i in [MOUTH_TOP, MOUTH_BOTTOM, MOUTH_LEFT, MOUTH_RIGHT]]
    cv2.line(frame, pts[0], pts[1], (100,200,255), 1)
    cv2.line(frame, pts[2], pts[3], (100,200,255), 1)
    for p in pts:
        cv2.circle(frame, p, 2, (100,200,255), -1)


# ──────────────────────────────────────────────────────────────────────────────
# ASOSIY TSIKL
# ──────────────────────────────────────────────────────────────────────────────
def main():
    if not download_model():
        return

    base_opts = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
    opts = FaceLandmarkerOptions(
        base_options=base_opts,
        running_mode=RunningMode.VIDEO,
        num_faces=1,
        min_face_detection_confidence=0.6,
        min_face_presence_confidence=0.6,
        min_tracking_confidence=0.6,
    )

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        print("❌ Kamera topilmadi!")
        return

    print("✅ Kamera ulandi. Chiqish: Q  |  Screenshot: S\n")

    ear_cnt = mar_cnt = head_cnt = 0
    alarm_ear = alarm_mar = alarm_head = False
    fps_t = time.time()
    fps = 0.0
    fc  = 0

    with FaceLandmarker.create_from_options(opts) as detector:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            h, w  = frame.shape[:2]

            # Yangi Mediapipe API uchun mp.Image obyekti
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            ts_ms  = int(cap.get(cv2.CAP_PROP_POS_MSEC))
            result = detector.detect_for_video(mp_img, ts_ms)

            # FPS hisob
            fc += 1
            if fc % 15 == 0:
                fps = 15 / (time.time() - fps_t + 1e-6)
                fps_t = time.time()

            # Fon paneli
            cv2.rectangle(frame, (0,0), (395,175), (20,20,20), -1)
            cv2.putText(frame, "HAYDOVCHI MONITORING", (10,22),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0,200,255), 1)
            cv2.putText(frame, f"FPS: {fps:.1f}", (310,22),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.44, (140,140,140), 1)

            if result.face_landmarks:
                lm = result.face_landmarks[0]

                draw_eye_outline(frame, lm, LEFT_EYE,  w, h)
                draw_eye_outline(frame, lm, RIGHT_EYE, w, h)
                draw_mouth_outline(frame, lm, w, h)

                # EAR
                ear_val = (calc_ear(lm, LEFT_EYE, w, h) + calc_ear(lm, RIGHT_EYE, w, h)) / 2
                ec = (0,255,0) if ear_val >= EAR_THRESHOLD else (0,60,255)
                draw_bar(frame, "Ko'z (EAR)", ear_val, 0.45, ec, 35)

                if ear_val < EAR_THRESHOLD:
                    ear_cnt += 1
                    if ear_cnt >= EAR_CONSEC_FRAMES and not alarm_ear:
                        alarm_ear = True
                        alarm(880, 4)
                else:
                    ear_cnt = max(0, ear_cnt - 2)
                    if ear_cnt == 0:
                        alarm_ear = False

                # MAR
                mar_val = calc_mar(lm, w, h)
                mc = (0,255,0) if mar_val < MAR_THRESHOLD else (0,140,255)
                draw_bar(frame, "Og'iz (MAR)", mar_val, 1.2, mc, 60)

                if mar_val > MAR_THRESHOLD:
                    mar_cnt += 1
                    if mar_cnt >= MAR_CONSEC_FRAMES and not alarm_mar:
                        alarm_mar = True
                        alarm(660, 2)
                else:
                    mar_cnt = max(0, mar_cnt - 1)
                    if mar_cnt == 0:
                        alarm_mar = False

                # Head Pose
                try:
                    pitch, yaw = calc_head(lm, w, h)
                    head_off = abs(pitch) > HEAD_ANGLE_THRESH or abs(yaw) > HEAD_ANGLE_THRESH
                    hc = (0,255,0) if not head_off else (0,60,255)
                    draw_bar(frame, "Bosh burish", abs(pitch)+abs(yaw), 60, hc, 85)
                    cv2.putText(frame, f"P={pitch:+.0f}  Y={yaw:+.0f}", (220, 100),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.42, hc, 1)

                    if head_off:
                        head_cnt += 1
                        if head_cnt >= HEAD_CONSEC_FRAMES and not alarm_head:
                            alarm_head = True
                            alarm(550, 3)
                    else:
                        head_cnt = max(0, head_cnt - 2)
                        if head_cnt == 0:
                            alarm_head = False
                except Exception:
                    pass

                # Hisoblagichlar
                cv2.putText(frame,
                    f"Ko'z:{ear_cnt}/{EAR_CONSEC_FRAMES}  "
                    f"Esnash:{mar_cnt}/{MAR_CONSEC_FRAMES}  "
                    f"Bosh:{head_cnt}/{HEAD_CONSEC_FRAMES}",
                    (10,155), cv2.FONT_HERSHEY_SIMPLEX, 0.37, (120,120,120), 1)

                # Ogohlantirishlar
                if ear_cnt >= EAR_CONSEC_FRAMES:
                    draw_alert(frame, "UYQUCHANLIK ANIQLANDI!", (0,0,200))
                elif ear_cnt > EAR_CONSEC_FRAMES // 2:
                    draw_alert(frame, "Ko'z yumilmoqda...", (0,100,200))

                if mar_cnt >= MAR_CONSEC_FRAMES:
                    draw_alert(frame, "ESNASH — Charchagan!", (0,80,180))

                if head_cnt >= HEAD_CONSEC_FRAMES:
                    draw_alert(frame, "DIQQAT CHALG'IDI!", (150,0,170))

            else:
                cv2.putText(frame, "Yuz aniqlanmadi...", (10,60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,120,255), 2)
                ear_cnt = mar_cnt = head_cnt = 0
                alarm_ear = alarm_mar = alarm_head = False

            cv2.putText(frame, "Q - chiqish  |  S - screenshot",
                        (10, h-10), cv2.FONT_HERSHEY_SIMPLEX, 0.37, (80,80,80), 1)
            cv2.imshow("Haydovchi Monitoring Tizimi", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                fn = f"screenshot_{int(time.time())}.jpg"
                cv2.imwrite(fn, frame)
                print(f"📸 {fn}")

    cap.release()
    cv2.destroyAllWindows()
    print("✅ Dastur to'xtatildi.")


if __name__ == "__main__":
    main()
