import 'package:meta/meta.dart';

/// Basic session information returned by the chat backend.
@immutable
class ChatSessionInfo {
  const ChatSessionInfo({
    required this.sessionToken,
    this.status,
    this.messageCount,
    this.expiresAt,
  });

  factory ChatSessionInfo.fromJson(Map<String, dynamic> json) {
    final rawExpiresAt = json['expires_at'] as String?;
    return ChatSessionInfo(
      sessionToken: (json['session_token'] as String?) ?? '',
      status: json['status'] as String?,
      messageCount: (json['message_count'] as num?)?.toInt(),
      expiresAt: rawExpiresAt == null || rawExpiresAt.isEmpty
          ? null
          : DateTime.tryParse(rawExpiresAt)?.toUtc(),
    );
  }

  final String sessionToken;
  final String? status;
  final int? messageCount;
  final DateTime? expiresAt;

  bool get isActive => status == null || status == 'active';
}
