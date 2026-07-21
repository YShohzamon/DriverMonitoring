"""
config.py
─────────
Driver Monitoring System uchun barcha sozlamalar.

Bu yerda threshold qiymatlari, vaqt limitlari va boshqa
parametrlar markazlashtirilgan holda saqlanadi.
"""

# ─────────────────────────────────────────
# EAR (Eye Aspect Ratio) Sozlamalari
# ─────────────────────────────────────────

# Ko'z yopiq deb hisoblanadigan EAR qiymati.
# Tajriba asosida 0.21-0.25 oralig'i yaxshi natija beradi.
# Past qiymat = sezgir emas (ko'z chala yopilsa ham aniqlamaydi)
# Yuqori qiymat = noto'g'ri signal beradi (oddiy qaragganda ham "drowsy" deb topadi)
OPEN = 0.3 #Indiudial
CLOSED = 0.06 #Indiudial
EAR_THRESHOLD = CLOSED + (OPEN - CLOSED) * 0.4
# EAR_THRESHOLD = 0.25 #Normal

# Necha soniyadan keyin "uxlab qolyapti" deb hisoblaymiz.
# 2 soniya — xavfsiz va aniq qiymat (oddiy ko'z qisib olish 0.3-0.5s)
DROWSY_TIME_THRESHOLD = 2.0  # soniya


# ─────────────────────────────────────────
# MediaPipe Face Mesh ko'z landmark indekslari
# ─────────────────────────────────────────
# MediaPipe yuzda 468 ta nuqta beradi.
# Ko'z atrofidagi nuqtalarning aniq indekslari quyida.
# Manba: MediaPipe rasmiy hujjati va Face Mesh diagram.

# Chap ko'z (foydalanuvchi tomonidan qaraganda)
# Tartib: [tashqi_uch, yuqori_1, yuqori_2, ichki_uch, pastki_2, pastki_1]
# Bu tartib EAR formulasi uchun muhim.
LEFT_EYE_LANDMARKS = [362, 385, 387, 263, 373, 380]

# O'ng ko'z
RIGHT_EYE_LANDMARKS = [33, 160, 158, 133, 153, 144]


# ─────────────────────────────────────────
# Kamera Sozlamalari
# ─────────────────────────────────────────
CAMERA_INDEX = 0          # 0 = default webcam, 1 = ikkinchi kamera
FRAME_WIDTH = 640         # Kichikroq = tezroq, kattaroq = aniqroq
FRAME_HEIGHT = 480
FPS = 30


# ─────────────────────────────────────────
# Alarm Sozlamalari
# ─────────────────────────────────────────
ALARM_SOUND_PATH = "../sounds/alert.wav"
ALARM_VOLUME = 1.0  # 0.0 (jim) dan 1.0 (eng baland) gacha


# ─────────────────────────────────────────
# UI / Ko'rsatish
# ─────────────────────────────────────────
SHOW_LANDMARKS = True      # Ko'z nuqtalarini chizish
SHOW_EAR_VALUE = True      # Ekranda EAR qiymatini ko'rsatish
SHOW_FPS = True            # FPS ko'rsatish

# Ranglar (BGR formatida — OpenCV uchun)
# Diqqat: OpenCV BGR ishlatadi, RGB emas!
COLOR_AWAKE = (0, 255, 0)        # Yashil — sog'lom
COLOR_DROWSY = (0, 165, 255)     # To'q sariq — ogohlantirish
COLOR_SLEEPING = (0, 0, 255)     # Qizil — xavfli!
COLOR_LANDMARK = (0, 255, 255)   # Sariq — ko'z nuqtalari


# ─────────────────────────────────────────
# Holatlar (States)
# ─────────────────────────────────────────
class DriverState:
    """Haydovchi holatlari uchun konstantalar."""
    AWAKE = "AWAKE"          # Ochiq ko'z, sog'lom
    DROWSY = "DROWSY"        # Ko'z yopilyapti, lekin hali alarm emas
    SLEEPING = "SLEEPING"    # Uxlab qolyapti, ALARM!
    NO_FACE = "NO_FACE"      # Yuz topilmadi