/// app_config.dart
/// ───────────────
/// Driver Monitoring app uchun sozlamalar.
/// Python'dagi config.py ning Flutter versiyasi.

class AppConfig {
  // ─────────────────────────────────────
  // EAR (Eye Aspect Ratio) Sozlamalari
  // ─────────────────────────────────────

  /// Ko'z yopiq deb hisoblanadigan EAR qiymati.
  /// Python prototipida kalibrovka qilingan qiymat: 0.15
  static const double earThreshold = 0.15;

  /// Necha soniyadan keyin "uxlab qolyapti" deb hisoblaymiz.
  static const double drowsyTimeThreshold = 2.0; // soniya

  // ─────────────────────────────────────
  // Kamera Sozlamalari
  // ─────────────────────────────────────

  /// Kamera oqimini qayta ishlash chastotasi.
  /// Har frame'ni qayta ishlash sekin — biz har 3-frame'dan birini olamiz.
  /// 30 FPS / 3 = 10 FPS detection (yetarli va batareya tejaydi).
  static const int frameSkip = 3;

  // ─────────────────────────────────────
  // Alarm Sozlamalari
  // ─────────────────────────────────────

  /// Alarm tovush fayli (assets/sounds/ ichida)
  static const String alarmSoundPath = 'sounds/alarm.wav';

  /// Vibratsiya naqshi (millisekund)
  /// [pauza, vibrate, pauza, vibrate, ...]
  static const List<int> vibrationPattern = [0, 500, 200, 500, 200, 500];
}