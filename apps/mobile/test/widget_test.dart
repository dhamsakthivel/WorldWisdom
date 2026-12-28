import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:world_wisdom/main.dart';

void main() {
  testWidgets('onboarding shows language choice', (tester) async {
    await tester.pumpWidget(const ProviderScope(child: WorldWisdomApp()));
    await tester.pump();
    expect(find.text('Ancient Wisdom. Modern Life.'), findsOneWidget);
    expect(find.text('English'), findsOneWidget);
    expect(find.text('தமிழ்'), findsOneWidget);
    expect(find.text('हिन्दी'), findsOneWidget);
  });
}
