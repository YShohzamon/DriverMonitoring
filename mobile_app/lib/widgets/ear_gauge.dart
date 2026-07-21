/// ear_gauge.dart
/// ────────────
/// EAR qiymatini aylana progress sifatida ko'rsatadi.

import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../config/app_config.dart';
import '../models/driver_state.dart';
import '../theme/app_theme.dart';

class EarGauge extends StatelessWidget {
  final double ear;
  final DriverState state;

  const EarGauge({
    super.key,
    required this.ear,
    required this.state,
  });

  @override
  Widget build(BuildContext context) {
    const openEar = 0.30;
    const closedEar = 0.06;
    final range = openEar - closedEar;
    final progress = range > 0
        ? ((ear - closedEar) / range).clamp(0.0, 1.0)
        : 0.0;

    return SizedBox(
      width: 120,
      height: 120,
      child: Stack(
        alignment: Alignment.center,
        children: [
          CustomPaint(
            size: const Size(120, 120),
            painter: _GaugePainter(
              progress: progress,
              color: state.color,
              trackColor: AppTheme.surfaceLight,
            ),
          ),
          Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                ear.toStringAsFixed(3),
                style: const TextStyle(
                  fontSize: 22,
                  fontWeight: FontWeight.w800,
                  color: Colors.white,
                ),
              ),
              const Text(
                'EAR',
                style: TextStyle(
                  fontSize: 11,
                  color: Colors.white54,
                  letterSpacing: 1.2,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _GaugePainter extends CustomPainter {
  final double progress;
  final Color color;
  final Color trackColor;

  _GaugePainter({
    required this.progress,
    required this.color,
    required this.trackColor,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2 - 8;
    const strokeWidth = 10.0;

    final trackPaint = Paint()
      ..color = trackColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = strokeWidth
      ..strokeCap = StrokeCap.round;

    final progressPaint = Paint()
      ..shader = SweepGradient(
        colors: [color.withOpacity(0.5), color],
        startAngle: -math.pi / 2,
        endAngle: 3 * math.pi / 2,
      ).createShader(Rect.fromCircle(center: center, radius: radius))
      ..style = PaintingStyle.stroke
      ..strokeWidth = strokeWidth
      ..strokeCap = StrokeCap.round;

    canvas.drawCircle(center, radius, trackPaint);

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      -math.pi / 2,
      2 * math.pi * progress,
      false,
      progressPaint,
    );

    // Threshold chizig'i
    final threshold = AppConfig.earThreshold;
    const openEar = 0.30;
    const closedEar = 0.06;
    final thrProgress = ((threshold - closedEar) / (openEar - closedEar)).clamp(0.0, 1.0);
    final thrAngle = -math.pi / 2 + 2 * math.pi * thrProgress;
    final thrX = center.dx + radius * math.cos(thrAngle);
    final thrY = center.dy + radius * math.sin(thrAngle);

    canvas.drawCircle(
      Offset(thrX, thrY),
      4,
      Paint()..color = Colors.white70,
    );
  }

  @override
  bool shouldRepaint(covariant _GaugePainter oldDelegate) {
    return oldDelegate.progress != progress || oldDelegate.color != color;
  }
}
