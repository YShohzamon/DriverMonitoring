/// monitoring_screen.dart
/// ──────────────────────
/// Asosiy monitoring ekrani — zamonaviy UI.

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:permission_handler/permission_handler.dart';

import '../config/app_config.dart';
import '../models/driver_state.dart';
import '../services/camera_service.dart';
import '../services/drowsiness_detector.dart';
import '../theme/app_theme.dart';
import '../widgets/ear_gauge.dart';
import '../widgets/stat_card.dart';
import '../widgets/wake_up_overlay.dart';

class MonitoringScreen extends StatefulWidget {
  const MonitoringScreen({super.key});

  @override
  State<MonitoringScreen> createState() => _MonitoringScreenState();
}

class _MonitoringScreenState extends State<MonitoringScreen> {
  final CameraService _cameraService = CameraService();
  final DrowsinessDetector _detector = DrowsinessDetector();

  bool _isInitialized = false;
  bool _isMonitoring = false;
  String _errorMessage = '';

  DriverState _currentState = DriverState.noFace;
  double _currentEar = 0.0;
  double _closedDuration = 0.0;

  int _frameCounter = 0;
  bool _isProcessing = false;

  @override
  void initState() {
    super.initState();
    _initialize();
  }

  Future<void> _initialize() async {
    final hasPermission = await _requestCameraPermission();
    if (!hasPermission) {
      setState(() => _errorMessage = 'Kamera ruxsati berilmadi');
      return;
    }

    final cameraInitialized =
        await _cameraService.initialize(useFrontCamera: true);
    if (!cameraInitialized) {
      setState(() => _errorMessage = 'Kamera ishga tushmadi');
      return;
    }

    setState(() => _isInitialized = true);
  }

  Future<bool> _requestCameraPermission() async {
    final status = await Permission.camera.request();
    return status.isGranted;
  }

  Future<void> _toggleMonitoring() async {
    if (_isMonitoring) {
      await _cameraService.stopImageStream();
      await _detector.stopMonitoring();
      setState(() {
        _isMonitoring = false;
        _currentState = DriverState.noFace;
        _currentEar = 0.0;
        _closedDuration = 0.0;
      });
    } else {
      await _cameraService.startImageStream(_processFrame);
      setState(() => _isMonitoring = true);
    }
  }

  Future<void> _processFrame(inputImage) async {
    _frameCounter++;
    if (_frameCounter % AppConfig.frameSkip != 0) return;
    if (_isProcessing) return;
    _isProcessing = true;

    try {
      final eyeData = await _detector.faceDetector.detectEyes(inputImage);
      final result = await _detector.processFrame(eyeData);

      if (mounted) {
        setState(() {
          _currentState = result.state;
          _currentEar = result.ear;
          _closedDuration = result.closedDuration;
        });
      }
    } catch (e) {
      debugPrint('Frame ishlov xatosi: $e');
    } finally {
      _isProcessing = false;
    }
  }

  @override
  void dispose() {
    _cameraService.dispose();
    _detector.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: AppTheme.backgroundGradient,
        ),
        child: SafeArea(
          child: Column(
            children: [
              _buildAppBar(),
              Expanded(child: _buildBody()),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildAppBar() {
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 8, 20, 0),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              gradient: AppTheme.primaryGradient,
              borderRadius: BorderRadius.circular(12),
            ),
            child: const Icon(Icons.directions_car, color: Colors.white, size: 22),
          ),
          const SizedBox(width: 12),
          const Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Driver Monitoring',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w800,
                    color: Colors.white,
                  ),
                ),
                Text(
                  'Uxlab qolishni aniqlash',
                  style: TextStyle(fontSize: 12, color: Colors.white54),
                ),
              ],
            ),
          ),
          _buildLiveBadge(),
        ],
      ),
    );
  }

  Widget _buildLiveBadge() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: _isMonitoring
            ? AppTheme.awake.withOpacity(0.2)
            : AppTheme.surfaceLight,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(
          color: _isMonitoring ? AppTheme.awake : Colors.white24,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 8,
            height: 8,
            decoration: BoxDecoration(
              color: _isMonitoring ? AppTheme.awake : Colors.white38,
              shape: BoxShape.circle,
            ),
          ),
          const SizedBox(width: 6),
          Text(
            _isMonitoring ? 'LIVE' : 'OFF',
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w700,
              color: _isMonitoring ? AppTheme.awake : Colors.white54,
              letterSpacing: 1,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBody() {
    if (_errorMessage.isNotEmpty) return _buildError();
    if (!_isInitialized) return _buildLoading();

    return Column(
      children: [
        // Kamera preview
        Expanded(
          flex: 5,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: _buildCameraCard(),
          ),
        ),

        // Pastki panel
        Expanded(
          flex: 4,
          child: _buildBottomPanel(),
        ),
      ],
    );
  }

  Widget _buildCameraCard() {
    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(24),
        border: Border.all(
          color: _currentState.color.withOpacity(0.4),
          width: 2,
        ),
        boxShadow: [
          BoxShadow(
            color: _currentState.color.withOpacity(0.15),
            blurRadius: 24,
            spreadRadius: 2,
          ),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(22),
        child: Stack(
          fit: StackFit.expand,
          children: [
            FittedBox(
              fit: BoxFit.cover,
              child: SizedBox(
                width: _cameraService.controller!.value.previewSize?.height ?? 1,
                height: _cameraService.controller!.value.previewSize?.width ?? 1,
                child: CameraPreview(_cameraService.controller!),
              ),
            ),

            // Holat badge (yuqori chap)
            Positioned(
              top: 12,
              left: 12,
              child: _buildStateBadge(),
            ),

            // SLEEPING overlay
            if (_currentState == DriverState.sleeping)
              const WakeUpOverlay(),
          ],
        ),
      ),
    );
  }

  Widget _buildStateBadge() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: Colors.black54,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: _currentState.color.withOpacity(0.6)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(_currentState.icon, color: _currentState.color, size: 18),
          const SizedBox(width: 6),
          Text(
            _currentState.label,
            style: TextStyle(
              color: _currentState.color,
              fontWeight: FontWeight.w700,
              fontSize: 13,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBottomPanel() {
    return Container(
      padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
      child: Column(
        children: [
          // EAR gauge + stat kartalar
          Row(
            children: [
              EarGauge(ear: _currentEar, state: _currentState),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  children: [
                    StatCard(
                      icon: Icons.remove_red_eye_outlined,
                      label: 'EAR Threshold',
                      value: AppConfig.earThreshold.toStringAsFixed(3),
                      accentColor: AppTheme.primary,
                    ),
                    const SizedBox(height: 8),
                    StatCard(
                      icon: Icons.timer_outlined,
                      label: 'Ko\'z yopiq',
                      value: _currentState == DriverState.drowsy ||
                              _currentState == DriverState.sleeping
                          ? '${_closedDuration.toStringAsFixed(1)}s'
                          : '—',
                      accentColor: _currentState.color,
                    ),
                  ],
                ),
              ),
            ],
          ),

          const SizedBox(height: 12),

          // Drowsy progress
          if (_currentState == DriverState.drowsy ||
              _currentState == DriverState.sleeping)
            _buildDrowsyProgress(),

          const Spacer(),

          // Start/Stop tugmasi
          _buildActionButton(),
        ],
      ),
    );
  }

  Widget _buildDrowsyProgress() {
    final progress =
        (_closedDuration / AppConfig.drowsyTimeThreshold).clamp(0.0, 1.0);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            const Text(
              'Uxlab qolish xavfi',
              style: TextStyle(color: Colors.white70, fontSize: 12),
            ),
            Text(
              '${_closedDuration.toStringAsFixed(1)}s / ${AppConfig.drowsyTimeThreshold.toStringAsFixed(0)}s',
              style: TextStyle(
                color: _currentState.color,
                fontSize: 12,
                fontWeight: FontWeight.w600,
              ),
            ),
          ],
        ),
        const SizedBox(height: 6),
        ClipRRect(
          borderRadius: BorderRadius.circular(6),
          child: LinearProgressIndicator(
            value: progress,
            minHeight: 6,
            backgroundColor: AppTheme.surfaceLight,
            valueColor: AlwaysStoppedAnimation(_currentState.color),
          ),
        ),
      ],
    );
  }

  Widget _buildActionButton() {
    final isActive = _isMonitoring;
    return SizedBox(
      width: double.infinity,
      height: 56,
      child: DecoratedBox(
        decoration: BoxDecoration(
          gradient: isActive
              ? const LinearGradient(colors: [Color(0xFFEF4444), Color(0xFFDC2626)])
              : AppTheme.primaryGradient,
          borderRadius: BorderRadius.circular(16),
          boxShadow: [
            BoxShadow(
              color: (isActive ? AppTheme.sleeping : AppTheme.primary)
                  .withOpacity(0.4),
              blurRadius: 16,
              offset: const Offset(0, 6),
            ),
          ],
        ),
        child: ElevatedButton.icon(
          onPressed: _toggleMonitoring,
          style: ElevatedButton.styleFrom(
            backgroundColor: Colors.transparent,
            shadowColor: Colors.transparent,
            foregroundColor: Colors.white,
          ),
          icon: Icon(isActive ? Icons.stop_rounded : Icons.play_arrow_rounded),
          label: Text(
            isActive ? 'TO\'XTATISH' : 'MONITORINGNI BOSHLASH',
            style: const TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.w800,
              letterSpacing: 0.5,
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildError() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: AppTheme.sleeping.withOpacity(0.15),
                shape: BoxShape.circle,
              ),
              child: const Icon(Icons.error_outline, color: AppTheme.sleeping, size: 48),
            ),
            const SizedBox(height: 20),
            Text(
              _errorMessage,
              style: const TextStyle(color: Colors.white, fontSize: 16),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 24),
            ElevatedButton.icon(
              onPressed: () {
                setState(() => _errorMessage = '');
                _initialize();
              },
              icon: const Icon(Icons.refresh),
              label: const Text('Qayta urinish'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLoading() {
    return const Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          CircularProgressIndicator(color: AppTheme.primary),
          SizedBox(height: 20),
          Text(
            'Kamera ishga tushirilmoqda...',
            style: TextStyle(color: Colors.white70, fontSize: 15),
          ),
        ],
      ),
    );
  }
}
