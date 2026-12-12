import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mobile/main.dart';

void main() {
  testWidgets('이름 입력 화면을 표시한다', (tester) async {
    await tester.pumpWidget(const MaterialApp(home: HealthyDay()));
    expect(find.text('healthy-day'), findsOneWidget);
    expect(find.text('이름'), findsOneWidget);
    expect(find.text('시작'), findsOneWidget);
  });
}
