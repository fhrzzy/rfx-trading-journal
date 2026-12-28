import 'package:flutter_test/flutter_test.dart';
import 'package:rfx_trading_journal/main.dart';

void main() {
  testWidgets('RFX app opens dashboard', (tester) async {
    await tester.pumpWidget(const RfxApp());
    await tester.pumpAndSettle();
    expect(find.text('RFX JOURNAL'), findsOneWidget);
  });
}
