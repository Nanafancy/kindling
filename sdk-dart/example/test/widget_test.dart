import 'package:flutter_test/flutter_test.dart';
import 'package:kindling_flutter_example/main.dart';

void main() {
  testWidgets('shows the sponsorship quote form', (tester) async {
    await tester.pumpWidget(const KindlingExampleApp());

    expect(find.text('Kindling sponsorship demo'), findsOneWidget);
    expect(find.text('Check sponsorship'), findsOneWidget);
    expect(find.text('Submit sponsored transaction'), findsNothing);
  });
}
