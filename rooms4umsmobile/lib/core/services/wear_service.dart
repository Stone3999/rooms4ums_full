import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

class WearResult {
  final bool ok;
  final String message;

  const WearResult(this.ok, this.message);
}

class WearService {
  static const MethodChannel _channel = MethodChannel('rooms4ums/wear');
  static const EventChannel _events = EventChannel('rooms4ums/wear_events');

  static Stream<Map<String, dynamic>> get commands => _events
      .receiveBroadcastStream()
      .where((event) => event is Map)
      .map((event) => Map<String, dynamic>.from(event as Map));

  static Future<WearResult> link({
    required String jwt,
    required String username,
  }) async {
    try {
      final raw = await _channel.invokeMethod<dynamic>('link', {
        'jwt': jwt,
        'username': username,
      });
      final map = raw is Map ? raw : const <String, dynamic>{};
      final ok = map['ok'] == true;
      return WearResult(
        ok,
        ok
            ? 'AVISOS ACTIVADOS EN EL RELOJ'
            : (map['error'] ?? 'NO SE PUDIERON ACTIVAR LOS AVISOS').toString(),
      );
    } on MissingPluginException {
      return const WearResult(false, 'FUNCION DISPONIBLE SOLO EN ANDROID');
    } on PlatformException catch (error) {
      return WearResult(
        false,
        error.message ?? 'NO SE PUDIERON ACTIVAR LOS AVISOS',
      );
    }
  }

  static Future<void> updateCallState({
    required bool active,
    required bool muted,
  }) async {
    try {
      final response = await _channel.invokeMethod<dynamic>('updateCallState', {
        'active': active,
        'muted': muted,
      });
      if (response is! Map || response['ok'] != true) {
        debugPrint(
          '[WEAR] Estado de llamada no entregado al reloj: '
          '${response is Map ? response['error'] : 'respuesta inválida'}',
        );
      }
    } on MissingPluginException {
      debugPrint('[WEAR] Data Layer no disponible en esta plataforma.');
    } on PlatformException catch (error) {
      debugPrint('[WEAR] No se pudo actualizar el estado de llamada: $error');
    }
  }
}
