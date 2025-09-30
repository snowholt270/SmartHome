import 'package:meta/meta.dart';

/// Semantic role of a chat message.
@immutable
class ChatMessageRole {
  const ChatMessageRole._(this.name);

  /// Raw role string returned by the backend.
  final String name;

  static const ChatMessageRole user = ChatMessageRole._('user');
  static const ChatMessageRole assistant = ChatMessageRole._('assistant');
  static const ChatMessageRole system = ChatMessageRole._('system');
  static const ChatMessageRole error = ChatMessageRole._('error');
  static const ChatMessageRole unknown = ChatMessageRole._('unknown');

  static ChatMessageRole fromBackend(String? value) {
    switch (value?.toLowerCase()) {
      case 'user':
        return user;
      case 'ai':
      case 'assistant':
        return assistant;
      case 'system':
        return system;
      case 'error':
        return error;
      default:
        return unknown;
    }
  }

  @override
  String toString() => name;

  @override
  bool operator ==(Object other) =>
      other is ChatMessageRole && other.name == name;

  @override
  int get hashCode => name.hashCode;
}

/// Immutable representation of a chat message.
@immutable
class ChatMessageModel {
  const ChatMessageModel({
    required this.id,
    required this.content,
    required this.role,
    required this.createdAt,
    this.intent,
    this.confidenceScore,
    this.metadata,
    this.propertyResults,
  });

  factory ChatMessageModel.fromJson(Map<String, dynamic> json) {
    final metadata = <String, dynamic>{};
    if (json['metadata'] is Map<String, dynamic>) {
      metadata.addAll(json['metadata'] as Map<String, dynamic>);
    }

    // Parse property results
    List<Map<String, dynamic>>? propertyResults;
    if (json['property_results'] is List) {
      propertyResults = (json['property_results'] as List)
          .cast<Map<String, dynamic>>()
          .toList();
    }

    return ChatMessageModel(
      id: (json['id'] as num?)?.toInt() ?? 0,
      content: (json['content'] as String?) ?? '',
      role: ChatMessageRole.fromBackend(json['message_type'] as String?),
      createdAt: _parseDate(json['created_at'] as String?),
      intent: json['intent'] as String?,
      confidenceScore: (json['confidence'] ?? json['confidence_score'])
          as num?,
      metadata: metadata.isEmpty ? null : metadata,
      propertyResults: propertyResults,
    );
  }

  final int id;
  final String content;
  final ChatMessageRole role;
  final DateTime createdAt;
  final String? intent;
  final num? confidenceScore;
  final Map<String, dynamic>? metadata;
  final List<Map<String, dynamic>>? propertyResults;

  static DateTime _parseDate(String? raw) {
    if (raw == null || raw.isEmpty) {
      return DateTime.now().toUtc();
    }
    return DateTime.tryParse(raw)?.toUtc() ?? DateTime.now().toUtc();
  }
}
