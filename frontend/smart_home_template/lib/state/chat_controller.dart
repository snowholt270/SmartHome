import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:meta/meta.dart';

import '../models/chat/chat_message.dart';
import '../services/chat_service.dart';
import 'auth_controller.dart';

/// Immutable snapshot of chat-related UI state.
@immutable
class ChatState {
  const ChatState({
    required this.initialized,
    required this.isLoading,
    required this.isHistoryLoading,
    required this.isSending,
    required this.isRateLimited,
    required this.messages,
    this.sessionToken,
    this.error,
  });

  factory ChatState.initial() => const ChatState(
        initialized: false,
        isLoading: false,
        isHistoryLoading: false,
        isSending: false,
        isRateLimited: false,
        messages: <ChatMessageModel>[],
        sessionToken: null,
        error: null,
      );

  final bool initialized;
  final bool isLoading;
  final bool isHistoryLoading;
  final bool isSending;
  final bool isRateLimited;
  final List<ChatMessageModel> messages;
  final String? sessionToken;
  final String? error;

  bool get hasSession => sessionToken != null && sessionToken!.isNotEmpty;

  ChatState copyWith({
    bool? initialized,
    bool? isLoading,
    bool? isHistoryLoading,
    bool? isSending,
    bool? isRateLimited,
    List<ChatMessageModel>? messages,
    String? sessionToken,
    String? error,
    bool clearError = false,
  }) {
    return ChatState(
      initialized: initialized ?? this.initialized,
      isLoading: isLoading ?? this.isLoading,
      isHistoryLoading: isHistoryLoading ?? this.isHistoryLoading,
      isSending: isSending ?? this.isSending,
      isRateLimited: isRateLimited ?? this.isRateLimited,
      messages: messages != null
          ? List<ChatMessageModel>.unmodifiable(messages)
          : this.messages,
      sessionToken: sessionToken ?? this.sessionToken,
      error: clearError ? null : error ?? this.error,
    );
  }
}

/// Coordinates chat session lifecycle, message flow, and error handling.
class ChatController extends StateNotifier<ChatState> {
  ChatController({
    required ChatService chatService,
    required AuthState initialAuthState,
  })  : _chatService = chatService,
        _authState = initialAuthState,
        super(ChatState.initial()) {
    _initialize();
  }

  final ChatService _chatService;
  AuthState _authState;

  Future<void> _initialize() async {
    final token = _authState.isLoggedIn
        ? _chatService.getStoredSessionToken(
            authenticated: true,
            userIdentifier: _userIdentifier(_authState),
          )
        : null;

    state = state.copyWith(
      initialized: true,
      sessionToken: token,
      clearError: true,
      isRateLimited: false,
    );
  }

  /// Ensures an active session token and returns it.
  Future<String> ensureSession({bool forceRefresh = false}) async {
    final currentToken = state.sessionToken;
    if (!forceRefresh && currentToken != null && currentToken.isNotEmpty) {
      return currentToken;
    }

    if (forceRefresh) {
      final identifier = _userIdentifier(_authState);
      if (_authState.isLoggedIn && identifier != null) {
        await _chatService.clearStoredSessionToken(
          authenticated: true,
          userIdentifier: identifier,
        );
      }
      state = state.copyWith(sessionToken: null);
    }

    state = state.copyWith(
      isLoading: true,
      clearError: true,
      isRateLimited: false,
    );

    try {
      final session = await _chatService.createSession();
      final token = session.sessionToken;

      if (token.isEmpty) {
        throw const ChatServiceException('Session token missing from response');
      }

      if (_authState.isLoggedIn) {
        final identifier = _userIdentifier(_authState);
        if (identifier != null) {
          await _chatService.storeSessionToken(
            token,
            authenticated: true,
            userIdentifier: identifier,
          );
        }
      }

      state = state.copyWith(
        isLoading: false,
        sessionToken: token,
        clearError: true,
      );
      return token;
    } on ChatRateLimitException catch (error) {
      state = state.copyWith(
        isLoading: false,
        isRateLimited: true,
        error: error.message,
      );
      rethrow;
    } on ChatServiceException catch (error) {
      state = state.copyWith(
        isLoading: false,
        error: error.message,
      );
      rethrow;
    } catch (error) {
      state = state.copyWith(
        isLoading: false,
        error: 'Unable to create session: $error',
      );
      rethrow;
    }
  }

  /// Sends a message to the assistant and appends responses to state.
  Future<void> sendMessage(String content) async {
    final trimmed = content.trim();
    if (trimmed.isEmpty) {
      return;
    }

    final token = await ensureSession();

    state = state.copyWith(
      isSending: true,
      clearError: true,
      isRateLimited: false,
    );

    try {
      final result = await _chatService.sendMessage(
        sessionToken: token,
        message: trimmed,
      );

      final updatedMessages = List<ChatMessageModel>.from(state.messages)
        ..add(result.userMessage)
        ..add(result.assistantMessage);

      final resolvedToken = result.session.sessionToken.isNotEmpty
          ? result.session.sessionToken
          : token;

      if (_authState.isLoggedIn) {
        final identifier = _userIdentifier(_authState);
        if (identifier != null) {
          await _chatService.storeSessionToken(
            resolvedToken,
            authenticated: true,
            userIdentifier: identifier,
          );
        }
      }

      state = state.copyWith(
        isSending: false,
        messages: updatedMessages,
        sessionToken: resolvedToken,
      );
    } on ChatRateLimitException catch (error) {
      state = state.copyWith(
        isSending: false,
        isRateLimited: true,
        error: error.message,
      );
    } on ChatSessionExpiredException catch (error) {
      await _handleSessionExpiration(error.message);
    } on ChatServiceException catch (error) {
      state = state.copyWith(
        isSending: false,
        error: error.message,
      );
    } catch (error) {
      state = state.copyWith(
        isSending: false,
        error: 'Unable to send message: $error',
      );
    }
  }

  /// Loads the latest conversation history for the active session.
  Future<void> loadHistory({int limit = 20}) async {
    final token = state.sessionToken;
    if (token == null || token.isEmpty) {
      return;
    }

    state = state.copyWith(
      isHistoryLoading: true,
      clearError: true,
    );

    try {
      final messages = await _chatService.fetchHistory(
        sessionToken: token,
        limit: limit,
      );

      state = state.copyWith(
        isHistoryLoading: false,
        messages: messages,
      );
    } on ChatSessionExpiredException catch (error) {
      await _handleSessionExpiration(error.message);
    } on ChatServiceException catch (error) {
      state = state.copyWith(
        isHistoryLoading: false,
        error: error.message,
      );
    } catch (error) {
      state = state.copyWith(
        isHistoryLoading: false,
        error: 'Unable to load history: $error',
      );
    }
  }

  /// Clears current messages without affecting the active session.
  void clearMessages() {
    state = state.copyWith(messages: const <ChatMessageModel>[]);
  }

  /// Reacts to authentication changes provided by the app-level listener.
  void onAuthStateChanged(AuthState? previous, AuthState next) {
    final wasLoggedIn = previous?.isLoggedIn ?? false;
    final isLoggedIn = next.isLoggedIn;
    final previousId = _userIdentifier(previous);

    _authState = next;

    if (wasLoggedIn && !isLoggedIn) {
      if (previousId != null) {
        unawaited(
          _chatService.clearStoredSessionToken(
            authenticated: true,
            userIdentifier: previousId,
          ),
        );
      }
      _resetForAnonymous();
      return;
    }

    if (!wasLoggedIn && isLoggedIn) {
      _prepareForAuthenticatedUser();
      return;
    }

    if (isLoggedIn && previous?.user?.id != next.user?.id) {
      _prepareForAuthenticatedUser();
    }
  }

  Future<void> _handleSessionExpiration(String message) async {
    final identifier = _userIdentifier(_authState);
    if (_authState.isLoggedIn && identifier != null) {
      await _chatService.clearStoredSessionToken(
        authenticated: true,
        userIdentifier: identifier,
      );
    }

    state = state.copyWith(
      isSending: false,
      isHistoryLoading: false,
      isLoading: false,
      sessionToken: null,
      error: message.isNotEmpty ? message : 'Session expired',
    );
  }

  void _resetForAnonymous() {
    state = ChatState.initial().copyWith(
      initialized: true,
      clearError: true,
    );
  }

  void _prepareForAuthenticatedUser() {
    final token = _chatService.getStoredSessionToken(
      authenticated: true,
      userIdentifier: _userIdentifier(_authState),
    );

    state = ChatState.initial().copyWith(
      initialized: true,
      sessionToken: token,
      clearError: true,
    );
  }

  static String? _userIdentifier(AuthState? authState) {
    final user = authState?.user;
    if (user == null) {
      return null;
    }
    if (user.id != null) {
      return user.id!.toString();
    }
    if (user.email.isNotEmpty) {
      return user.email;
    }
    if (user.username.isNotEmpty) {
      return user.username;
    }
    return null;
  }
}
