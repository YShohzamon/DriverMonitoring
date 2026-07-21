# AI Model — Desktop Prototip

Python + OpenCV + MediaPipe asosidagi web-kamera monitoring tizimi.

## Ishga tushirish

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

## Tugmalar

| Tugma | Vazifa |
|-------|--------|
| `Q` | Chiqish |
| `R` | Statistikani reset |
| `S` | Alarm ovozini yoq/o'ch |

## Interfeys

Oyna ustida ixcham HUD panel:

- O'ng sidebar — holat, EAR, FPS, statistika
- Yuqori chap — holat badge
- Pastki — tugmalar yordami
- `SLEEPING` — markazda WAKE UP banner

## Modullar

| Fayl | Vazifa |
|------|--------|
| `main.py` | Kamera oqimi va HUD |
| `src/eye_detection.py` | MediaPipe Face Mesh |
| `src/ear_calculation.py` | EAR formulasi |
| `src/drowsiness_detector.py` | Holat mantiqi |
| `src/alarm.py` | Pygame alarm |
| `src/config.py` | Barcha sozlamalar |

## Sozlash

`src/config.py` faylida:

```python
CAMERA_INDEX = 0          # Web-kamera indeksi
EAR_THRESHOLD = ...       # Kalibrovka qilingan
DROWSY_TIME_THRESHOLD = 2.0
SHOW_LANDMARKS = True     # Ko'z nuqtalarini chizish
```

## Alarm tovushi

Tovush fayli: `../sounds/alert.wav`

Qayta yaratish:

```bash
python ../scripts/generate_alarm.py
```
