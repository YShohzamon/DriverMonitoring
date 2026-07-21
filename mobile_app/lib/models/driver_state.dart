/// driver_state.dart
/// ─────────────────
/// Haydovchi holatlari (Python'dagi DriverState klassi).

import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

enum DriverState {
  awake,    // Ko'z ochiq, sog'lom
  drowsy,   // Ko'z yopilyapti, hali alarm emas
  sleeping, // Uxlab qolyapti, ALARM!
  noFace,   // Yuz topilmadi
}

/// DriverState extension — har bir holat uchun ko'rsatkichlar.
extension DriverStateExtension on DriverState {
  /// Ekranda ko'rsatish uchun matn.
  String get label {
    switch (this) {
      case DriverState.awake:
        return 'AWAKE';
      case DriverState.drowsy:
        return 'DROWSY';
      case DriverState.sleeping:
        return 'SLEEPING';
      case DriverState.noFace:
        return 'NO FACE';
    }
  }

  /// Holat uchun rang.
  Color get color {
    switch (this) {
      case DriverState.awake:
        return AppTheme.awake;
      case DriverState.drowsy:
        return AppTheme.drowsy;
      case DriverState.sleeping:
        return AppTheme.sleeping;
      case DriverState.noFace:
        return AppTheme.noFace;
    }
  }

  /// Ikona.
  IconData get icon {
    switch (this) {
      case DriverState.awake:
        return Icons.visibility;
      case DriverState.drowsy:
        return Icons.warning;
      case DriverState.sleeping:
        return Icons.dangerous;
      case DriverState.noFace:
        return Icons.face_retouching_off;
    }
  }
}