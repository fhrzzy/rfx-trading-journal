import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:rfx_trading_journal/main.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('RFX app opens dashboard', (tester) async {
    SharedPreferences.setMockInitialValues({});
    await tester.pumpWidget(const RfxApp());
    await tester.pumpAndSettle();
    expect(find.text('RFX JOURNAL'), findsOneWidget);
  });
}
