import 'package:flutter_test/flutter_test.dart';
import 'package:coldchain_vial_monitor/main.dart';

void main() {
  testWidgets('ColdChainApp renders and audits default readings', (WidgetTester tester) async {
    await tester.pumpWidget(const ColdChainApp());
    expect(find.text('Cold-Chain Lab Storage Monitor'), findsOneWidget);
    expect(find.text('MINOR EXCURSION'), findsOneWidget);
  });
}
