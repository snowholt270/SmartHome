import 'package:meta/meta.dart';

import 'chat_message.dart';
import 'chat_session.dart';

/// Result payload returned after sending a message.
@immutable
class ChatSendResult {
  const ChatSendResult({
    required this.userMessage,
    required this.assistantMessage,
    required this.session,
  });

  factory ChatSendResult.fromJson(Map<String, dynamic> json) {
    return ChatSendResult(
      userMessage: ChatMessageModel.fromJson(
        (json['user_message'] as Map<String, dynamic>? ??
            const <String, dynamic>{}),
      ),
      assistantMessage: ChatMessageModel.fromJson(
        (json['assistant_message'] as Map<String, dynamic>? ??
            const <String, dynamic>{}),
      ),
      session: ChatSessionInfo.fromJson(
        (json['session'] as Map<String, dynamic>? ??
            const <String, dynamic>{}),
      ),
    );
  }

  final ChatMessageModel userMessage;
  final ChatMessageModel assistantMessage;
  final ChatSessionInfo session;
}
