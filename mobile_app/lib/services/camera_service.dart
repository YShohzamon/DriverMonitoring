/// camera_service.dart
/// ───────────────────
/// Kamera bilan ishlash va frame'larni ML Kit uchun tayyorlash.
///
/// Bu eng murakkab service, chunki:
/// 1. Kamera YUV420 formatda beradi (Android)
/// 2. ML Kit InputImage formatini kutadi
/// 3. Telefon yo'nalishini hisobga olish kerak

import 'dart:async';

import 'package:camera/camera.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:google_mlkit_face_detection/google_mlkit_face_detection.dart';

class CameraService {
  CameraController? _controller;
  List<CameraDescription>? _cameras;
  bool _isStreaming = false;

  /// Kamerani ishga tushirish.
  ///
  /// [useFrontCamera] = true bo'lsa — old kamera (driver monitoring uchun)
  Future<bool> initialize({bool useFrontCamera = true}) async {
    try {
      // Mavjud kameralar ro'yxatini olish
      _cameras = await availableCameras();

      if (_cameras == null || _cameras!.isEmpty) {
        print('❌ Hech qanday kamera topilmadi');
        return false;
      }

      // Old yoki orqa kamerani tanlash
      final cameraDirection = useFrontCamera
          ? CameraLensDirection.front
          : CameraLensDirection.back;

      final selectedCamera = _cameras!.firstWhere(
        (cam) => cam.lensDirection == cameraDirection,
        orElse: () => _cameras!.first,
      );

      // Controller yaratish
      _controller = CameraController(
        selectedCamera,
        ResolutionPreset.medium, // 480p — tezroq, batareya tejaydi
        enableAudio: false,
        imageFormatGroup: ImageFormatGroup.nv21, // Android uchun
      );

      await _controller!.initialize();
      return true;
    } catch (e) {
      print('❌ Kamera ishga tushirilmadi: $e');
      return false;
    }
  }

  /// Frame oqimini boshlash.
  ///
  /// [onImage] — har bir frame uchun chaqiriladigan funksiya.
  Future<void> startImageStream(Function(InputImage) onImage) async {
    if (_controller == null || !_controller!.value.isInitialized) {
      print('❌ Kamera ishga tushirilmagan');
      return;
    }

    if (_isStreaming) return;

    _isStreaming = true;

    await _controller!.startImageStream((CameraImage image) {
      try {
        final inputImage = _convertCameraImage(image);
        if (inputImage != null) {
          onImage(inputImage);
        }
      } catch (e) {
        print('Frame qayta ishlash xatosi: $e');
      }
    });
  }

  /// Frame oqimini to'xtatish.
  Future<void> stopImageStream() async {
    if (!_isStreaming) return;
    _isStreaming = false;

    if (_controller != null && _controller!.value.isStreamingImages) {
      await _controller!.stopImageStream();
    }
  }

  /// CameraImage'ni ML Kit InputImage formatiga o'tkazish.
  ///
  /// Bu eng nozik qism — format va rotation to'g'ri bo'lishi kerak.
  InputImage? _convertCameraImage(CameraImage image) {
    if (_controller == null) return null;

    final camera = _controller!.description;
    final sensorOrientation = camera.sensorOrientation;

    InputImageRotation? rotation;

    if (defaultTargetPlatform == TargetPlatform.android) {
      // Android: sensor orientation asosida hisoblash
      rotation = InputImageRotationValue.fromRawValue(sensorOrientation);
    }

    if (rotation == null) return null;

    // Format tekshirish
    final format = InputImageFormatValue.fromRawValue(image.format.raw);
    if (format == null ||
        (defaultTargetPlatform == TargetPlatform.android &&
            format != InputImageFormat.nv21)) {
      return null;
    }

    // Tek plane (NV21)
    if (image.planes.length != 1) return null;
    final plane = image.planes.first;

    return InputImage.fromBytes(
      bytes: plane.bytes,
      metadata: InputImageMetadata(
        size: Size(image.width.toDouble(), image.height.toDouble()),
        rotation: rotation,
        format: format,
        bytesPerRow: plane.bytesPerRow,
      ),
    );
  }

  /// Getters
  CameraController? get controller => _controller;
  bool get isInitialized => _controller?.value.isInitialized ?? false;
  bool get isStreaming => _isStreaming;

  /// Resurslarni tozalash.
  Future<void> dispose() async {
    await stopImageStream();
    await _controller?.dispose();
    _controller = null;
  }
}