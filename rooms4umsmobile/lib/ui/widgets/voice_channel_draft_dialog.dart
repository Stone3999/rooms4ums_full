import 'package:material_ui/material_ui.dart';

class VoiceChannelDraftDialog extends StatefulWidget {
  final List<Map<String, dynamic>> rooms;

  const VoiceChannelDraftDialog({super.key, required this.rooms});

  @override
  State<VoiceChannelDraftDialog> createState() =>
      _VoiceChannelDraftDialogState();
}

class _VoiceChannelDraftDialogState extends State<VoiceChannelDraftDialog> {
  late final List<MapEntry<String, String>> _rooms;
  late String _selectedRoom;
  final TextEditingController _topicController = TextEditingController();
  String? _error;

  @override
  void initState() {
    super.initState();
    _rooms = widget.rooms
        .map((room) {
          final slug = room['slug']?.toString().trim() ?? '';
          final name = room['name']?.toString().trim() ?? '';
          if (slug.isEmpty) return null;
          return MapEntry(slug, name.isEmpty ? slug : name);
        })
        .whereType<MapEntry<String, String>>()
        .toList();
    _selectedRoom = _rooms.first.key;
  }

  @override
  void dispose() {
    _topicController.dispose();
    super.dispose();
  }

  void _submit() {
    final topic = _topicController.text.trim();
    if (topic.isEmpty) {
      setState(() => _error = 'Escribe un tema para el canal.');
      return;
    }

    Navigator.of(context).pop((_selectedRoom, topic));
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      scrollable: true,
      title: const Text('Crear canal de voz'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          DropdownButtonFormField<String>(
            initialValue: _selectedRoom,
            isExpanded: true,
            decoration: const InputDecoration(labelText: 'Sala'),
            items: [
              for (final room in _rooms)
                DropdownMenuItem(
                  value: room.key,
                  child: Text(
                    room.value,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
            ],
            onChanged: (value) {
              if (value != null) setState(() => _selectedRoom = value);
            },
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _topicController,
            maxLength: 30,
            textInputAction: TextInputAction.done,
            onSubmitted: (_) => _submit(),
            decoration: InputDecoration(labelText: 'Tema', errorText: _error),
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.of(context).pop(),
          child: const Text('Cancelar'),
        ),
        ElevatedButton(onPressed: _submit, child: const Text('Crear')),
      ],
    );
  }
}
