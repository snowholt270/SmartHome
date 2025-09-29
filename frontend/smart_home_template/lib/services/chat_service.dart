import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:meta/meta.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../config/environment_config.dart';
import '../models/chat/chat_exchange.dart';
import '../models/chat/chat_message.dart';
import '../models/chat/chat_session.dart';

/// Exception thrown for chat service failures.
@immutable
class ChatServiceException implements Exception {
  const ChatServiceException(
    this.message, {
    this.statusCode,
    this.details,
  });

  final String message;
  final int? statusCode;
  final Map<String, dynamic>? details;

  @override
  String toString() =>
      'ChatServiceException(statusCode: $statusCode, message: $message)';
}

/// Indicates rate limiting responses from the backend.
class ChatRateLimitException extends ChatServiceException {
  const ChatRateLimitException(String message, {int? statusCode})
      : super(message, statusCode: statusCode);
}

/// Indicates that a session token is invalid or expired.
class ChatSessionExpiredException extends ChatServiceException {
  const ChatSessionExpiredException(String message, {int? statusCode})
      : super(message, statusCode: statusCode);
}

/// REST client for interacting with the Django chat endpoints.
class ChatService {
  ChatService({
    required SharedPreferences preferences,
    required EnvironmentConfig config,
    http.Client? httpClient,
  })  : _preferences = preferences,
        _config = config,
        _client = httpClient ?? http.Client();

  static const String _anonymousTokenKey = 'chat_session_token.anonymous';
  static const String _authenticatedTokenKeyPrefix =
      'chat_session_token.user.';

  final SharedPreferences _preferences;
  final EnvironmentConfig _config;
  final http.Client _client;

  Uri get _sessionUri => _config.resolveApiPath('chat/session/');
  Uri get _messageUri => _config.resolveApiPath('chat/message/');

  /// Create a new chat session.
  Future<ChatSessionInfo> createSession({
    Map<String, dynamic>? userPreferences,
    Map<String, dynamic>? context,
  }) async {
    try {
      final payload = <String, dynamic>{};
      if (userPreferences != null && userPreferences.isNotEmpty) {
        payload['user_preferences'] = userPreferences;
      }
      if (context != null && context.isNotEmpty) {
        payload['context'] = context;
      }

      final response = await _client.post(
        _sessionUri,
        headers: _jsonHeaders(),
        body: payload.isEmpty ? null : jsonEncode(payload),
      );

      if (response.statusCode == 201) {
        final data = _decodeBody(response.body);
        final sessionJson =
            data['session'] as Map<String, dynamic>? ?? const <String, dynamic>{};
        final session = ChatSessionInfo.fromJson(sessionJson);
        if (session.sessionToken.isEmpty) {
          throw const ChatServiceException('Missing session token in response');
        }
        return session;
      }

      throw _mapError(response);
    } catch (error) {
      if (error is ChatServiceException) {
        rethrow;
      }
      throw ChatServiceException('Failed to create session: $error');
    }
  }

  /// Retrieve session info.
  Future<ChatSessionInfo> fetchSession(String sessionToken) async {
    final uri = _sessionUri.replace(queryParameters: {
      'session_token': sessionToken,
    });

    try {
      final response = await _client.get(uri, headers: _jsonHeaders());
      if (response.statusCode == 200) {
        final data = _decodeBody(response.body);
        final sessionJson =
            data['session'] as Map<String, dynamic>? ?? const <String, dynamic>{};
        return ChatSessionInfo.fromJson(sessionJson);
      }
      throw _mapError(response);
    } catch (error) {
      if (error is ChatServiceException) {
        rethrow;
      }
      throw ChatServiceException('Failed to fetch session: $error');
    }
  }

  /// Deactivate a session token.
  Future<void> deactivateSession(String sessionToken) async {
    final uri = _sessionUri.replace(queryParameters: {
      'session_token': sessionToken,
    });

    try {
      final response = await _client.delete(uri, headers: _jsonHeaders());
      if (response.statusCode == 200) {
        return;
      }
      throw _mapError(response);
    } catch (error) {
      if (error is ChatServiceException) {
        rethrow;
      }
      throw ChatServiceException('Failed to deactivate session: $error');
    }
  }

  /// Send a user message and receive the assistant response.
  Future<ChatSendResult> sendMessage({
    required String sessionToken,
    required String message,
  }) async {
    try {
      final response = await _client.post(
        _messageUri,
        headers: _jsonHeaders(),
        body: jsonEncode({
          'session_token': sessionToken,
          'message': message,
        }),
      );

      if (response.statusCode == 200) {
        final data = _decodeBody(response.body);
        return ChatSendResult.fromJson(data);
      }

      throw _mapError(response);
    } catch (error) {
      if (error is ChatServiceException) {
        rethrow;
      }
      throw ChatServiceException('Failed to send message: $error');
    }
  }

  /// Fetch recent conversation history.
  Future<List<ChatMessageModel>> fetchHistory({
    required String sessionToken,
    int limit = 20,
  }) async {
    final uri = _messageUri.replace(queryParameters: {
      'session_token': sessionToken,
      'limit': limit.toString(),
    });

    try {
      final response = await _client.get(uri, headers: _jsonHeaders());
      if (response.statusCode == 200) {
        final data = _decodeBody(response.body);
        final messagesJson =
            data['messages'] as List<dynamic>? ?? const <dynamic>[];
        return messagesJson
            .whereType<Map<String, dynamic>>()
            .map(ChatMessageModel.fromJson)
            .toList(growable: false);
      }
      throw _mapError(response);
    } catch (error) {
      if (error is ChatServiceException) {
        rethrow;
      }
      throw ChatServiceException('Failed to fetch history: $error');
    }
  }

  /// Persist a session token for reuse.
  Future<void> storeSessionToken(
    String sessionToken, {
    bool authenticated = false,
    String? userIdentifier,
  }) async {
    final key = _sessionKey(authenticated: authenticated, userId: userIdentifier);
    await _preferences.setString(key, sessionToken);
  }

  /// Retrieve a stored session token, if any.
  String? getStoredSessionToken({
    bool authenticated = false,
    String? userIdentifier,
  }) {
    final key = _sessionKey(authenticated: authenticated, userId: userIdentifier);
    return _preferences.getString(key);
  }

  /// Remove a stored session token.
  Future<void> clearStoredSessionToken({
    bool authenticated = false,
    String? userIdentifier,
  }) async {
    final key = _sessionKey(authenticated: authenticated, userId: userIdentifier);
    await _preferences.remove(key);
  }

  /// Dispose underlying HTTP client.
  void dispose() {
    _client.close();
  }

  Map<String, String> _jsonHeaders() {
    return const {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    };
  }

  String _sessionKey({required bool authenticated, String? userId}) {
    if (!authenticated) {
      return _anonymousTokenKey;
    }
    if (userId == null || userId.isEmpty) {
      return '${_authenticatedTokenKeyPrefix}default';
    }
    return '$_authenticatedTokenKeyPrefix$userId';
  }

  Map<String, dynamic> _decodeBody(String body) {
    if (body.isEmpty) {
      return const <String, dynamic>{};
    }
    try {
      final dynamic decoded = jsonDecode(body);
      if (decoded is Map<String, dynamic>) {
        return decoded;
      }
    } catch (_) {
      // Swallow JSON errors and fall back to empty map.
    }
    return const <String, dynamic>{};
  }

  ChatServiceException _mapError(http.Response response) {
    final status = response.statusCode;
    final body = _decodeBody(response.body);
    final message = (body['error'] ?? body['message'] ?? 'Chat request failed')
        .toString();

    if (status == 404) {
      return ChatSessionExpiredException(message, statusCode: status);
    }
    if (status == 429) {
      return ChatRateLimitException(message, statusCode: status);
    }
    return ChatServiceException(message, statusCode: status, details: body);
  }
}
