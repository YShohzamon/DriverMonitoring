import 'package:flutter_test/flutter_test.dart';

import 'package:driver_monitoring/main.dart';

void main() {
  testWidgets('App ochiladi', (WidgetTester tester) async {
    await tester.pumpWidget(const DriverMonitoringApp());
    expect(find.text('Driver Monitoring'), findsOneWidget);
  });
}
