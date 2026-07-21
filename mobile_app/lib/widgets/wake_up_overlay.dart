/// wake_up_overlay.dart
/// ────────────────────
/// SLEEPING holatida animatsiyali ogohlantirish.

import 'package:flutter/material.dart';

class WakeUpOverlay extends StatefulWidget {
  const WakeUpOverlay({super.key});

  @override
  State<WakeUpOverlay> createState() => _WakeUpOverlayState();
}

class _WakeUpOverlayState extends State<WakeUpOverlay>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 800),
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _controller,
      builder: (context, child) {
        return Container(
          color: Color.lerp(
            const Color(0xFFEF4444).withOpacity(0.15),
            const Color(0xFFEF4444).withOpacity(0.45),
            _controller.value,
          ),
          child: Center(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(
                  Icons.warning_amber_rounded,
                  size: 64 + _controller.value * 8,
                  color: Colors.white,
                ),
                const SizedBox(height: 12),
                const Text(
                  '!!! WAKE UP !!!',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 36,
                    fontWeight: FontWeight.w900,
                    letterSpacing: 2,
                    shadows: [
                      Shadow(
                        color: Colors.black54,
                        offset: Offset(0, 2),
                        blurRadius: 8,
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'Uxlab qolyapsiz!',
                  style: TextStyle(
                    color: Colors.white.withOpacity(0.9),
                    fontSize: 16,
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
