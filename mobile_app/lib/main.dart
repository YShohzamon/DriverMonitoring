/// main.dart
/// ─────────
/// Driver Monitoring App — entry point.

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'screens/monitoring_screen.dart';
import 'theme/app_theme.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  await SystemChrome.setPreferredOrientations([
    DeviceOrientation.portraitUp,
  ]);

  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: Colors.transparent,
      statusBarIconBrightness: Brightness.light,
    ),
  );

  runApp(const DriverMonitoringApp());
}

class DriverMonitoringApp extends StatelessWidget {
  const DriverMonitoringApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Driver Monitoring',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.darkTheme,
      home: const MonitoringScreen(),
    );
  }
}
