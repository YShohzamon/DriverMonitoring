/// drowsiness_detector.dart
/// ────────────────────────
/// Asosiy drowsiness detection mantig'i.
/// Python'dagi drowsiness_detector.py ning Flutter versiyasi.

import '../config/app_config.dart';
import '../models/driver_state.dart';
import 'ear_calculator.dart';
import 'face_detection_service.dart';
import 'alarm_service.dart';

class DetectionResult {
  final DriverState state;
  final double ear;
  final EyeData? eyeData;
  final double closedDuration; // soniya

  DetectionResult({
    required this.state,
    required this.ear,
    required this.eyeData,
    required this.closedDuration,
  });
}

class DrowsinessDetector {
  final FaceDetectionService _faceDetector;
  final AlarmService _alarmService;

  // Holat o'zgaruvchilari
  DriverState _currentState = DriverState.awake;
  DateTime? _eyeClosedStartTime;

  // Statistika
  int _totalFrames = 0;
  int _framesWithFace = 0;
  int _alarmCount = 0;

  DrowsinessDetector({
    FaceDetectionService? faceDetector,
    AlarmService? alarmService,
  })  : _faceDetector = faceDetector ?? FaceDetectionService(),
        _alarmService = alarmService ?? AlarmService();

  /// Statistika getters
  int get totalFrames => _totalFrames;
  int get framesWithFace => _framesWithFace;
  int get alarmCount => _alarmCount;
  DriverState get currentState => _currentState;

  /// Yuz va ko'zni qayta ishlash, holatni aniqlash.
  ///
  /// [eyeData] — face_detection_service'dan kelgan natija.
  ///             null bo'lsa — yuz topilmagan.
  Future<DetectionResult> processFrame(EyeData? eyeData) async {
    _totalFrames++;

    // Yuz topilmadi
    if (eyeData == null) {
      _currentState = DriverState.noFace;
      _eyeClosedStartTime = null;
      await _alarmService.stop();

      return DetectionResult(
        state: _currentState,
        ear: 0.0,
        eyeData: null,
        closedDuration: 0.0,
      );
    }

    _framesWithFace++;

    // EAR hisoblash
    final ear = EarCalculator.calculateAverageEar(
      eyeData.leftEye,
      eyeData.rightEye,
    );

    // Holatni yangilash
    final closedDuration = await _updateState(ear);

    return DetectionResult(
      state: _currentState,
      ear: ear,
      eyeData: eyeData,
      closedDuration: closedDuration,
    );
  }

  /// EAR va vaqt asosida holatni yangilash.
  Future<double> _updateState(double ear) async {
    final now = DateTime.now();
    double closedDuration = 0.0;

    if (ear < AppConfig.earThreshold) {
      // Ko'z YOPIQ

      if (_eyeClosedStartTime == null) {
        // Endigina yopildi
        _eyeClosedStartTime = now;
        _currentState = DriverState.drowsy;
      } else {
        // Yopilgandan beri qancha vaqt o'tgan
        closedDuration =
            now.difference(_eyeClosedStartTime!).inMilliseconds / 1000.0;

        if (closedDuration >= AppConfig.drowsyTimeThreshold) {
          // UXLAB QOLDI!
          if (_currentState != DriverState.sleeping) {
            _alarmCount++;
          }
          _currentState = DriverState.sleeping;
          await _alarmService.start();
        } else {
          _currentState = DriverState.drowsy;
        }
      }
    } else {
      // Ko'z OCHIQ
      _eyeClosedStartTime = null;
      _currentState = DriverState.awake;
      await _alarmService.stop();
    }

    return closedDuration;
  }

  /// Monitoring to'xtatilganda — alarmni o'chirish, holatni reset qilish.
  /// Resurslarni to'liq yopmaydi (qayta boshlash uchun).
  Future<void> stopMonitoring() async {
    _eyeClosedStartTime = null;
    _currentState = DriverState.awake;
    await _alarmService.stop();
  }

  /// Statistikani reset qilish.
  void resetStatistics() {
    _totalFrames = 0;
    _framesWithFace = 0;
    _alarmCount = 0;
    _eyeClosedStartTime = null;
    _currentState = DriverState.awake;
  }

  /// Resurslarni tozalash.
  Future<void> dispose() async {
    await _alarmService.stop();
    await _alarmService.dispose();
    await _faceDetector.dispose();
  }

  /// Face detector'ga to'g'ridan-to'g'ri kirish (camera_service uchun).
  FaceDetectionService get faceDetector => _faceDetector;
}