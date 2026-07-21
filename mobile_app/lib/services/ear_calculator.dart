/// ear_calculator.dart
/// ───────────────────
/// Eye Aspect Ratio (EAR) hisoblash.
/// Python'dagi ear_calculation.py ning Flutter versiyasi.
///
/// Formula:
///       ||p2 - p6|| + ||p3 - p5||
/// EAR = ─────────────────────────
///             2 * ||p1 - p4||

import 'dart:math';
import 'dart:ui';

class EarCalculator {
  /// Ikki nuqta orasidagi Evklid masofasi.
  static double euclideanDistance(Offset p1, Offset p2) {
    return sqrt(pow(p1.dx - p2.dx, 2) + pow(p1.dy - p2.dy, 2));
  }

  /// Bitta ko'z uchun EAR hisoblash.
  ///
  /// [eyeLandmarks] — 6 ta nuqta (Offset).
  /// Tartib: [p1, p2, p3, p4, p5, p6]
  static double calculateEar(List<Offset> eyeLandmarks) {
    if (eyeLandmarks.length != 6) {
      throw ArgumentError('EAR uchun 6 ta nuqta kerak');
    }

    final p1 = eyeLandmarks[0];
    final p2 = eyeLandmarks[1];
    final p3 = eyeLandmarks[2];
    final p4 = eyeLandmarks[3];
    final p5 = eyeLandmarks[4];
    final p6 = eyeLandmarks[5];

    // Vertikal masofalar (qovoqlar)
    final vertical1 = euclideanDistance(p2, p6);
    final vertical2 = euclideanDistance(p3, p5);

    // Gorizontal masofa (ko'z uchlari)
    final horizontal = euclideanDistance(p1, p4);

    if (horizontal == 0) return 0.0;

    return (vertical1 + vertical2) / (2.0 * horizontal);
  }

  /// Ikki ko'zning o'rtacha EAR qiymati.
  static double calculateAverageEar(
    List<Offset> leftEye,
    List<Offset> rightEye,
  ) {
    final leftEar = calculateEar(leftEye);
    final rightEar = calculateEar(rightEye);
    return (leftEar + rightEar) / 2.0;
  }
}