<div align="center">

# 🚗 Driver Monitoring System

### Haydovchining uxlab qolishini real-time aniqlash

*EAR (Eye Aspect Ratio) algoritmi · OpenCV · MediaPipe · Flutter*

<br>

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-3.11+-02569B?style=for-the-badge&logo=flutter&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.9-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Face_Mesh-FF6F00?style=for-the-badge)
![ML Kit](https://img.shields.io/badge/ML_Kit-Face-4285F4?style=for-the-badge&logo=google&logoColor=white)

<br>

[Tez boshlash](#-tez-boshlash) ·
[Loyiha tuzilmasi](#-loyiha-tuzilmasi) ·
[Algoritm](#-algoritm-ear) ·
[Sozlash](#%EF%B8%8F-sozlash) ·
[Muammolar](#-muammolar)

</div>

---

## 📌 Loyiha haqida

> **Driver Monitoring** — kamera orqali haydovchining ko'z holatini kuzatib, charchoq va uxlab qolish belgilarini aniqlaydigan tizim.

<table>
<tr>
<td width="50%" valign="top">

### 🖥️ `ai_model`
**Python Desktop Prototip**

- Web-kamera bilan ishlaydi
- MediaPipe Face Mesh (468 landmark)
- Ixcham HUD interfeys
- Algoritm sinovi va kalibrovka

</td>
<td width="50%" valign="top">

### 📱 `mobile_app`
**Flutter Android Ilova**

- Real-time front kamera
- Google ML Kit Face Detection
- Alarm tovushi + vibratsiya
- Zamonaviy dark theme UI

</td>
</tr>
</table>

---

## ⚙️ Qanday ishlaydi?

```mermaid
flowchart LR
    A[📷 Kamera] --> B[👤 Yuz aniqlash]
    B --> C[👁️ Ko'z landmark]
    C --> D[📐 EAR hisoblash]
    D --> E{EAR < threshold?}
    E -->|Yo'q| F[✅ AWAKE]
    E -->|Ha| G[⏱️ Vaqt kuzatish]
    G -->|2s+| H[🚨 SLEEPING + Alarm]
    G -->|< 2s| I[⚠️ DROWSY]
```

| Qadam | Tavsif |
|:-----:|--------|
| **1** | Kamera oqimidan yuz va ko'zlarni aniqlash |
| **2** | **EAR** qiymatini hisoblash |
| **3** | Ko'z yopiq turgan vaqtni kuzatish |
| **4** | 2+ soniya yopiq → **alarm** chiqarish |

---

## 🚦 Holatlar

| Holat | Badge | Ma'nosi | Harakat |
|:-----:|:-----:|---------|---------|
| `AWAKE` | ![#10b981](https://img.shields.io/badge/●-AWAKE-10b981?style=flat-square) | Ko'z ochiq | ✅ Normal |
| `DROWSY` | ![#f59e0b](https://img.shields.io/badge/●-DROWSY-f59e0b?style=flat-square) | Ko'z yopilyapti | ⚠️ Kuzatish |
| `SLEEPING` | ![#ef4444](https://img.shields.io/badge/●-SLEEPING-ef4444?style=flat-square) | Uxlab qoldi | 🚨 Alarm! |
| `NO_FACE` | ![#64748b](https://img.shields.io/badge/●-NO_FACE-64748b?style=flat-square) | Yuz topilmadi | 👤 Kameraga qarang |

---

## 🚀 Tez boshlash

<table>
<tr>
<th>🖥️ Desktop (Python)</th>
<th>📱 Mobil (Flutter)</th>
</tr>
<tr>
<td valign="top">

```bash
cd ai_model
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
python main.py
```

| Tugma | Vazifa |
|:-----:|--------|
| `Q` | Chiqish |
| `R` | Reset |
| `S` | Ovoz yoq/o'ch |

</td>
<td valign="top">

```bash
cd mobile_app
flutter pub get
flutter run
```

> 📲 Telefon USB orqali ulangan bo'lishi va **USB debugging** yoqilgan bo'lishi kerak.

```bash
# APK yig'ish
flutter build apk --release
```

</td>
</tr>
</table>

---

## 📁 Loyiha tuzilmasi

```
DriverMonitoring/
│
├── 🐍 ai_model/                    # Python desktop prototip
│   ├── main.py                     # Web-kamera + HUD
│   ├── requirements.txt
│   └── src/
│       ├── config.py               # ⚙️ Sozlamalar
│       ├── eye_detection.py        # 👁️ MediaPipe
│       ├── ear_calculation.py      # 📐 EAR formula
│       ├── drowsiness_detector.py  # 🧠 Asosiy mantiq
│       └── alarm.py                # 🔊 Alarm
│
├── 📱 mobile_app/                  # Flutter ilova
│   ├── lib/
│   │   ├── screens/                # 🖼️ UI ekranlar
│   │   ├── services/               # ⚙️ Kamera, ML, alarm
│   │   ├── widgets/                # 🎨 Gauge, kartalar
│   │   └── theme/                  # 🎨 Dizayn
│   └── assets/sounds/              # 🔊 alarm.wav
│
├── 🔊 sounds/                      # Python alarm
└── 🛠️ scripts/generate_alarm.py
```

---

## 📐 Algoritm: EAR

**Eye Aspect Ratio** — ko'z ochiq yoki yopiq ekanligini aniqlash uchun ishlatiladi.

```
       ||p2 − p6|| + ||p3 − p5||
EAR = ────────────────────────────
             2 × ||p1 − p4||
```

<table>
<tr>
<th>Holat</th>
<th>EAR qiymati</th>
<th>Ko'rinish</th>
</tr>
<tr>
<td>👁️ Ko'z ochiq</td>
<td><code>0.25 – 0.35</code></td>
<td>████████░░</td>
</tr>
<tr>
<td>😑 Ko'z yopiq</td>
<td><code>0.05 – 0.15</code></td>
<td>██░░░░░░░░</td>
</tr>
</table>

| Parametr | Qiymat |
|----------|--------|
| **Threshold** | `0.156` (individual kalibrovka) |
| **Alarm vaqti** | ko'z **2+ soniya** yopiq bo'lsa |

---

## 🛠️ Texnologiyalar

<table>
<tr>
<td align="center" width="50%">

### 🐍 Python Stack

![OpenCV](https://img.shields.io/badge/OpenCV-Kamera-5C3EE8?style=flat-square)
![MediaPipe](https://img.shields.io/badge/MediaPipe-468_landmark-FF6F00?style=flat-square)
![Pygame](https://img.shields.io/badge/Pygame-Alarm-FFC107?style=flat-square)
![NumPy](https://img.shields.io/badge/NumPy-Hisoblash-013243?style=flat-square&logo=numpy)

</td>
<td align="center" width="50%">

### 📱 Flutter Stack

![ML Kit](https://img.shields.io/badge/ML_Kit-Face_Detection-4285F4?style=flat-square&logo=google)
![Camera](https://img.shields.io/badge/Camera-Real--time-34A853?style=flat-square)
![Material](https://img.shields.io/badge/Material_3-Dark_UI-6200EE?style=flat-square)

</td>
</tr>
</table>

---

## ⚙️ Sozlash

<details>
<summary><b>🐍 Python — <code>ai_model/src/config.py</code></b></summary>

```python
OPEN = 0.3          # Ko'z ochiq EAR
CLOSED = 0.06       # Ko'z yopiq EAR
EAR_THRESHOLD = CLOSED + (OPEN - CLOSED) * 0.4
DROWSY_TIME_THRESHOLD = 2.0   # soniya
CAMERA_INDEX = 0              # Web-kamera indeksi
```

</details>

<details>
<summary><b>📱 Flutter — <code>mobile_app/lib/config/app_config.dart</code></b></summary>

```dart
static const double earThreshold = 0.15;
static const double drowsyTimeThreshold = 2.0;
static const int frameSkip = 3;  // Batareya tejash
```

</details>

<details>
<summary><b>🔊 Alarm tovushini qayta yaratish</b></summary>

```bash
python scripts/generate_alarm.py
```

`alert.wav` va `alarm.wav` fayllarini yaratadi.

</details>

---

## 📋 Talablar

| | 🐍 Python | 📱 Flutter |
|---|:---:|:---:|
| **Versiya** | 3.11+ | SDK 3.11+ |
| **OS** | Win / Linux / macOS | Android 6.0+ |
| **Qo'shimcha** | Web-kamera | USB debugging |

---

## ❓ Muammolar

<details>
<summary><b>📷 Kamera ochilmaydi (Python)</b></summary>

`ai_model/src/config.py` da `CAMERA_INDEX` ni o'zgartiring:

```python
CAMERA_INDEX = 0   # 0 ishlamasa → 1 yoki 2
```

</details>

<details>
<summary><b>🔨 Gradle build xatosi (Flutter)</b></summary>

```bash
cd mobile_app/android && ./gradlew --stop
cd .. && flutter clean && flutter pub get && flutter run
```

</details>

<details>
<summary><b>🔒 MediaPipe DLL bloklangan (Windows)</b></summary>

Application Control siyosati `matplotlib` / `mediapipe` DLL ni bloklaydi.

**Yechim:** Mobil ilovadan foydalaning yoki IT admin'dan ruxsat so'rang.

</details>

---

<div align="center">

<br>

**Shohzamon** — ML loyihalari

<br>

![License](https://img.shields.io/badge/License-Open_Source-10b981?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active-3b82f6?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Android_%7C_Desktop-8b5cf6?style=flat-square)

*Erkin foydalaning va o'zgartiring*

</div>
