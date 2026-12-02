import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:rooms4ums_mobile/core/theme/app_theme.dart';
import 'package:rooms4ums_mobile/ui/widgets/voice_channel_draft_dialog.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('selecciona una sala existente sin desbordarse con el teclado', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(320, 480);
    tester.view.devicePixelRatio = 1;
    tester.view.viewInsets = const FakeViewPadding(bottom: 260);
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    addTearDown(tester.view.resetViewInsets);

    (String, String)? result;
    await tester.pumpWidget(
      MaterialApp(
        theme: AppTheme.darkRetroTheme,
        home: Builder(
          builder: (context) => Scaffold(
            body: Center(
              child: ElevatedButton(
                onPressed: () async {
                  result = await showDialog<(String, String)>(
                    context: context,
                    builder: (_) => VoiceChannelDraftDialog(
                      rooms: [
                        {'name': 'General', 'slug': 'general'},
                        {'name': 'Laboratorio', 'slug': 'laboratorio'},
                      ],
                    ),
                  );
                },
                child: const Text('Abrir'),
              ),
            ),
          ),
        ),
      ),
    );

    await tester.tap(find.text('Abrir'));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);

    final roomPicker = find.byType(DropdownButtonFormField<String>);
    await tester.ensureVisible(roomPicker);
    await tester.tap(roomPicker);
    await tester.pumpAndSettle();
    await tester.tap(find.text('Laboratorio').last);
    await tester.pumpAndSettle();

    await tester.ensureVisible(find.byType(TextField));
    await tester.enterText(find.byType(TextField), 'Prueba de voz');
    await tester.ensureVisible(find.text('Crear'));
    await tester.tap(find.text('Crear'));
    await tester.pumpAndSettle();

    expect(result, ('laboratorio', 'Prueba de voz'));
    expect(tester.takeException(), isNull);
  });
}
