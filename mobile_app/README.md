# Driver Monitoring — Mobil Ilova

Flutter asosidagi Android ilova. Haydovchining uxlab qolishini real-time aniqlaydi.

## Ishga tushirish

```bash
flutter pub get
flutter run
```

Telefon USB orqali ulangan bo'lishi va **USB debugging** yoqilgan bo'lishi kerak.

## APK yig'ish

```bash
# Debug
flutter build apk --debug

# Release
flutter build apk --release
```

APK joyi: `build/app/outputs/flutter-apk/`

## Foydalanish

1. Ilovani oching
2. Kamera ruxsatini bering
3. **MONITORINGNI BOSHLASH** tugmasini bosing
4. Yuzingizni old kameraga qaratib turing

## Xususiyatlar

- Real-time face detection (Google ML Kit)
- EAR asosida drowsiness aniqlash
- 4 holat: AWAKE, DROWSY, SLEEPING, NO_FACE
- Alarm tovushi + vibratsiya
- Zamonaviy dark theme UI
- EAR gauge, stat kartalar, animatsiyali overlay

## Loyiha tuzilmasi

```
lib/
├── main.dart
├── config/app_config.dart       # Threshold sozlamalari
├── models/driver_state.dart     # Holat enum
├── screens/monitoring_screen.dart
├── services/
│   ├── camera_service.dart
│   ├── face_detection_service.dart
│   ├── ear_calculator.dart
│   ├── drowsiness_detector.dart
│   └── alarm_service.dart
├── theme/app_theme.dart
└── widgets/
    ├── ear_gauge.dart
    ├── stat_card.dart
    └── wake_up_overlay.dart
```

## Sozlash

`lib/config/app_config.dart`:

```dart
static const double earThreshold = 0.15;
static const double drowsyTimeThreshold = 2.0;
static const int frameSkip = 3;  // Batareya tejash
```

## Talablar

- Flutter SDK 3.11+
- Android SDK (minSdk 21+)
- Android telefon yoki emulyator

## Ruxsatlar

Ilova quyidagi ruxsatlarni so'raydi:

- `CAMERA` — yuz aniqlash uchun
- `VIBRATE` — alarm vibratsiyasi
