/// face_detection_service.dart
/// ───────────────────────────
/// Google ML Kit yordamida yuz va ko'z aniqlash.
/// Python'dagi eye_detection.py ning Flutter versiyasi.
///
/// ML Kit Face Mesh yo'q, lekin FaceContour orqali
/// ko'z atrofidagi 16 ta nuqtani olamiz.
/// Biz ulardan EAR formulasi uchun 6 tasini tanlab olamiz.

import 'dart:math' show Point;
import 'dart:ui';
import 'package:google_mlkit_face_detection/google_mlkit_face_detection.dart';

class EyeData {
  final List<Offset> leftEye;
  final List<Offset> rightEye;
  final Rect faceBoundingBox;

  EyeData({
    required this.leftEye,
    required this.rightEye,
    required this.faceBoundingBox,
  });
}

class FaceDetectionService {
  late final FaceDetector _faceDetector;

  FaceDetectionService() {
    // ML Kit Face Detector sozlamalari:
    // - enableContours: TRUE — ko'z, lab, yuz konturlarini olish
    // - performanceMode: accurate — aniqroq lekin sekinroq
    //   (real-time uchun fast ham bo'ladi, lekin aniqlik pasayadi)
    final options = FaceDetectorOptions(
      enableContours: true,
      enableLandmarks: false,
      enableClassification: false,
      enableTracking: true, // video uchun tezroq
      minFaceSize: 0.15,
      performanceMode: FaceDetectorMode.accurate,
    );

    _faceDetector = FaceDetector(options: options);
  }

  /// Rasm (kamera frame) dan ko'z nuqtalarini topadi.
  ///
  /// Returns:
  ///   - EyeData (yuz topilsa)
  ///   - null (yuz yo'q)
  Future<EyeData?> detectEyes(InputImage inputImage) async {
    try {
      final faces = await _faceDetector.processImage(inputImage);

      if (faces.isEmpty) {
        return null;
      }

      // Birinchi (eng yaqin/katta) yuzni olamiz
      final face = faces.first;

      // Chap va o'ng ko'z konturlarini olish
      final leftEyeContour = face.contours[FaceContourType.leftEye];
      final rightEyeContour = face.contours[FaceContourType.rightEye];

      if (leftEyeContour == null || rightEyeContour == null) {
        return null;
      }

      // ML Kit ko'z uchun 16 nuqta beradi. Biz EAR uchun
      // 6 ta strategik nuqtani tanlab olamiz.
      final leftEyePoints = _extractEarPoints(leftEyeContour.points);
      final rightEyePoints = _extractEarPoints(rightEyeContour.points);

      return EyeData(
        leftEye: leftEyePoints,
        rightEye: rightEyePoints,
        faceBoundingBox: face.boundingBox,
      );
    } catch (e) {
      print('Yuz aniqlashda xato: $e');
      return null;
    }
  }

  /// ML Kit'ning 16 nuqtasidan EAR uchun 6 ta nuqtani tanlash.
  ///
  /// ML Kit ko'z konturi tartibi (16 nuqta, soat strelkasi bo'yicha):
  ///   0  — tashqi uchi (gorizontal)
  ///   1-7 — yuqori qovoq
  ///   8  — ichki uchi (gorizontal)
  ///   9-15 — pastki qovoq
  ///
  /// EAR uchun bizga kerak (Python'dagi tartib bilan bir xil):
  ///   p1 = ko'z tashqi uchi  (index 0)
  ///   p2 = yuqori qovoq 1    (index 3)
  ///   p3 = yuqori qovoq 2    (index 5)
  ///   p4 = ko'z ichki uchi   (index 8)
  ///   p5 = pastki qovoq 2    (index 11)
  ///   p6 = pastki qovoq 1    (index 13)
  List<Offset> _extractEarPoints(List<Point<int>> mlkitPoints) {
    if (mlkitPoints.length < 16) {
      return [];
    }

    // 6 ta indeks tanlaymiz
    const indices = [0, 3, 5, 8, 11, 13];

    return indices.map((i) {
      final point = mlkitPoints[i];
      return Offset(point.x.toDouble(), point.y.toDouble());
    }).toList();
  }

  /// Resurslarni tozalash.
  Future<void> dispose() async {
    await _faceDetector.close();
  }
}