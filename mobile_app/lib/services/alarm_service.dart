/// alarm_service.dart
/// ──────────────────
/// Alarm tovushi va vibratsiyani boshqaradi.
/// Python'dagi alarm.py ning Flutter versiyasi.

import 'package:audioplayers/audioplayers.dart';
import 'package:vibration/vibration.dart';

import '../config/app_config.dart';

class AlarmService {
  final AudioPlayer _audioPlayer = AudioPlayer();
  bool _isPlaying = false;

  AlarmService() {
    // Loop rejimi — cheksiz takrorlash
    _audioPlayer.setReleaseMode(ReleaseMode.loop);
  }

  /// Alarm tovushini chalish va vibratsiyalash.
  Future<void> start() async {
    if (_isPlaying) return;

    _isPlaying = true;

    try {
      // Tovush chalish
      await _audioPlayer.play(AssetSource(AppConfig.alarmSoundPath));
    } catch (e) {
      print('Alarm tovush xatosi: $e');
    }

    // Vibratsiya (qurilmada bo'lsa)
    try {
      final hasVibrator = await Vibration.hasVibrator();
      if (hasVibrator) {
        Vibration.vibrate(
          pattern: AppConfig.vibrationPattern,
          repeat: 0, // 0 = boshidan takrorlash
        );
      }
    } catch (e) {
      print('Vibratsiya xatosi: $e');
    }
  }

  /// Alarm tovushini to'xtatish.
  Future<void> stop() async {
    if (!_isPlaying) return;

    _isPlaying = false;

    try {
      await _audioPlayer.stop();
    } catch (e) {
      print('Alarm to\'xtatish xatosi: $e');
    }

    try {
      Vibration.cancel();
    } catch (e) {
      print('Vibratsiya to\'xtatish xatosi: $e');
    }
  }

  bool get isPlaying => _isPlaying;

  /// Resurslarni tozalash.
  Future<void> dispose() async {
    await stop();
    await _audioPlayer.dispose();
  }
}