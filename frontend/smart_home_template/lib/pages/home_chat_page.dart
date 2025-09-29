import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/page_template.dart';
import '../models/chat/chat_message.dart';
import '../providers/app_providers.dart';
import '../state/chat_controller.dart';
import '../widgets/chat_message_bubble.dart';
import '../widgets/chat_message_composer.dart';

class HomeChatPage extends ConsumerStatefulWidget {
  const HomeChatPage({super.key});

  @override
  ConsumerState<HomeChatPage> createState() => _HomeChatPageState();
}

class _HomeChatPageState extends ConsumerState<HomeChatPage> {
  static const List<String> _suggestedPrompts = <String>[
    'Show me 3-bedroom houses in downtown Toronto.',
    'What smart home upgrades increase resale value?',
    'Find condos with EV charging and a gym.',
    'Give me tips to prepare my home for sale.',
  ];

  final TextEditingController _messageController = TextEditingController();
  final FocusNode _messageFocusNode = FocusNode();
  final ScrollController _scrollController = ScrollController();
  ProviderSubscription<ChatState>? _chatListener;

  @override
  void initState() {
    super.initState();
    _chatListener = ref.listenManual<ChatState>(
      chatControllerProvider,
      (previous, next) {
        final previousLength = previous?.messages.length ?? 0;
        if (next.messages.length != previousLength) {
          _scheduleScrollToBottom();
        }
      },
    );
  }

  @override
  void dispose() {
    _chatListener?.close();
    _messageController.dispose();
    _messageFocusNode.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final chatState = ref.watch(chatControllerProvider);

    return PageTemplate(
      sidebar: const AppSidebar(),
      footer: const AppFooter(),
      content: LayoutBuilder(
        builder: (context, constraints) {
          final availableHeight = constraints.maxHeight.isFinite
              ? constraints.maxHeight
              : MediaQuery.of(context).size.height * 0.75;

          return SizedBox(
            height: availableHeight,
            child: Column(
              children: [
                Expanded(child: _buildConversationPanel(context, chatState)),
                const SizedBox(height: 16),
                ChatMessageComposer(
                  controller: _messageController,
                  focusNode: _messageFocusNode,
                  isSending: chatState.isSending,
                  isRateLimited: chatState.isRateLimited,
                  onSend: _handleSend,
                ),
              ],
            ),
          );
        },
      ),
    );
  }

  Widget _buildConversationPanel(BuildContext context, ChatState state) {
    final theme = Theme.of(context);
    final messages = state.messages;

    return Card(
      elevation: 3,
      margin: EdgeInsets.zero,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _buildConversationHeader(context, state),
          if (state.error != null)
            _InfoBanner(
              message: state.error!,
              background: theme.colorScheme.errorContainer,
              foreground: theme.colorScheme.onErrorContainer,
              icon: Icons.warning_amber_rounded,
            ),
          if (state.isRateLimited && state.error == null)
            _InfoBanner(
              message:
                  'You are sending messages too quickly. Please wait a moment.',
              background: theme.colorScheme.tertiaryContainer,
              foreground: theme.colorScheme.onTertiaryContainer,
              icon: Icons.timer_outlined,
            ),
          Expanded(
            child: messages.isEmpty
                ? _buildEmptyState(context, state)
                : _buildMessageList(context, messages, state.isHistoryLoading),
          ),
          if (state.isSending || state.isLoading) const LinearProgressIndicator(),
        ],
      ),
    );
  }

  Widget _buildConversationHeader(BuildContext context, ChatState state) {
    final theme = Theme.of(context);
    final subtitle = state.hasSession
        ? 'Session active, let\'s talk smart homes.'
        : 'Start a conversation to get personalised guidance.';

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 16),
      child: Row(
        children: [
          CircleAvatar(
            radius: 20,
            backgroundColor: theme.colorScheme.primary.withOpacity(0.15),
            child: Icon(
              Icons.home_work_outlined,
              color: theme.colorScheme.primary,
            ),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'SmartHome Assistant',
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  subtitle,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: theme.colorScheme.onSurfaceVariant,
                  ),
                ),
              ],
            ),
          ),
          Tooltip(
            message: 'Start a new conversation',
            child: IconButton.outlined(
              onPressed: state.isLoading
                  ? null
                  : () {
                      unawaited(_startNewConversation());
                    },
              icon: const Icon(Icons.refresh_outlined),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMessageList(
    BuildContext context,
    List<ChatMessageModel> messages,
    bool isHistoryLoading,
  ) {
    return Stack(
      children: [
        ListView.separated(
          controller: _scrollController,
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 24),
          itemCount: messages.length,
          separatorBuilder: (_, __) => const SizedBox(height: 12),
          itemBuilder: (context, index) {
            return ChatMessageBubble(message: messages[index]);
          },
        ),
        if (isHistoryLoading)
          const Positioned(
            top: 12,
            left: 0,
            right: 0,
            child: Center(
              child: SizedBox(
                width: 20,
                height: 20,
                child: CircularProgressIndicator(strokeWidth: 2.4),
              ),
            ),
          ),
      ],
    );
  }

  Widget _buildEmptyState(BuildContext context, ChatState state) {
    final theme = Theme.of(context);

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 32),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              Icons.chat_bubble_outline,
              size: 64,
              color: theme.colorScheme.primary.withOpacity(0.45),
            ),
            const SizedBox(height: 16),
            Text(
              'Start the conversation',
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Ask about listings, smart upgrades, or get tailored buying advice. Your chat history will appear here after your first message.',
              textAlign: TextAlign.center,
              style: theme.textTheme.bodyMedium?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
                height: 1.4,
              ),
            ),
            const SizedBox(height: 24),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              alignment: WrapAlignment.center,
              children: _suggestedPrompts
                  .map(
                    (prompt) => ActionChip(
                      label: Text(prompt),
                      onPressed: state.isSending || state.isRateLimited
                          ? null
                          : () => _applySuggestion(prompt),
                    ),
                  )
                  .toList(growable: false),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _handleSend() async {
    final text = _messageController.text.trim();
    if (text.isEmpty) {
      return;
    }

    final chatState = ref.read(chatControllerProvider);
    if (chatState.isSending || chatState.isLoading || chatState.isRateLimited) {
      return;
    }

    _messageController.clear();
    final notifier = ref.read(chatControllerProvider.notifier);
    await notifier.sendMessage(text);

    if (mounted) {
      _messageFocusNode.requestFocus();
    }
  }

  Future<void> _startNewConversation() async {
    final notifier = ref.read(chatControllerProvider.notifier);
    notifier.clearMessages();
    _messageController.clear();
    try {
      await notifier.ensureSession(forceRefresh: true);
    } finally {
      if (mounted) {
        _messageFocusNode.requestFocus();
      }
    }
  }

  void _applySuggestion(String prompt) {
    _messageController
      ..text = prompt
      ..selection = TextSelection.fromPosition(
        TextPosition(offset: prompt.length),
      );
    _messageFocusNode.requestFocus();
  }

  void _scheduleScrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_scrollController.hasClients) {
        return;
      }
      final scrollExtent = _scrollController.position.maxScrollExtent;
      _scrollController.animateTo(
        scrollExtent,
        duration: const Duration(milliseconds: 320),
        curve: Curves.easeOut,
      );
    });
  }
}

class _InfoBanner extends StatelessWidget {
  const _InfoBanner({
    required this.message,
    required this.background,
    required this.foreground,
    required this.icon,
  });

  final String message;
  final Color background;
  final Color foreground;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      color: background,
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
      child: Row(
        children: [
          Icon(icon, color: foreground, size: 18),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              message,
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: foreground,
                    height: 1.4,
                  ) ??
                  TextStyle(color: foreground),
            ),
          ),
        ],
      ),
    );
  }
}
