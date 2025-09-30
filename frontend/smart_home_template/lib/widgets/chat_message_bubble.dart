import 'package:flutter/material.dart';

import '../models/chat/chat_message.dart';
import 'property_cards_grid.dart';

/// Chat bubble styled according to message role.
class ChatMessageBubble extends StatelessWidget {
  const ChatMessageBubble({
    super.key,
    required this.message,
  });

  final ChatMessageModel message;

  bool get _isUser => message.role == ChatMessageRole.user;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final alignment = _isUser ? Alignment.centerRight : Alignment.centerLeft;
    final bubbleColor = _isUser
        ? theme.colorScheme.primary
        : theme.colorScheme.surfaceVariant.withOpacity(0.8);
    final textColor = _isUser
        ? theme.colorScheme.onPrimary
        : theme.colorScheme.onSurface;

    return Align(
      alignment: alignment,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 540),
        child: DecoratedBox(
          decoration: BoxDecoration(
            color: bubbleColor,
            borderRadius: BorderRadius.only(
              topLeft: const Radius.circular(18),
              topRight: const Radius.circular(18),
              bottomLeft:
                  _isUser ? const Radius.circular(18) : const Radius.circular(6),
              bottomRight:
                  _isUser ? const Radius.circular(6) : const Radius.circular(18),
            ),
            boxShadow: [
              BoxShadow(
                color: theme.shadowColor.withOpacity(0.05),
                blurRadius: 6,
                offset: const Offset(0, 2),
              ),
            ],
          ),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
            child: Column(
              crossAxisAlignment:
                  _isUser ? CrossAxisAlignment.end : CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                SelectableText(
                  message.content,
                  style: theme.textTheme.bodyMedium?.copyWith(
                    color: textColor,
                    height: 1.4,
                  ),
                ),
                
                // Property Cards Section (only for AI messages with property results)
                if (!_isUser && message.propertyResults != null && message.propertyResults!.isNotEmpty) ...[
                  const SizedBox(height: 12),
                  _buildPropertyCardsSection(context, theme),
                ],
                
                const SizedBox(height: 8),
                _buildFooter(context, theme, textColor),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildPropertyCardsSection(BuildContext context, ThemeData theme) {
    if (message.propertyResults == null || message.propertyResults!.isEmpty) {
      return const SizedBox.shrink();
    }

    return Container(
      width: double.infinity,
      margin: const EdgeInsets.only(top: 8),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: theme.colorScheme.surface.withOpacity(0.5),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(
          color: theme.colorScheme.outline.withOpacity(0.2),
          width: 1,
        ),
      ),
      child: PropertyCardsGrid(
        properties: message.propertyResults!,
        maxInitialItems: 6, // Show first 6 properties initially
      ),
    );
  }

  Widget _buildFooter(
    BuildContext context,
    ThemeData theme,
    Color textColor,
  ) {
    final timeOfDay = TimeOfDay.fromDateTime(message.createdAt.toLocal());
    final timeLabel = MaterialLocalizations.of(context).formatTimeOfDay(
      timeOfDay,
      alwaysUse24HourFormat:
          MediaQuery.maybeOf(context)?.alwaysUse24HourFormat ?? false,
    );

    final metadataChips = <Widget>[];

    if (message.intent != null && message.intent!.isNotEmpty) {
      metadataChips.add(_MetaPill(
        icon: Icons.explore_outlined,
        label: message.intent!,
        textColor: textColor,
      ));
    }

    if (message.confidenceScore != null) {
      metadataChips.add(_MetaPill(
        icon: Icons.insights_outlined,
        label: 'Confidence ${message.confidenceScore!.toStringAsFixed(2)}',
        textColor: textColor,
      ));
    }

    return DefaultTextStyle(
      style: theme.textTheme.labelSmall?.copyWith(
            color: textColor.withOpacity(0.8),
          ) ??
          TextStyle(color: textColor.withOpacity(0.8)),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(timeLabel),
          if (metadataChips.isNotEmpty) ...[
            const SizedBox(width: 12),
            Flexible(
              child: Wrap(
                spacing: 6,
                runSpacing: 4,
                children: metadataChips,
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _MetaPill extends StatelessWidget {
  const _MetaPill({
    required this.icon,
    required this.label,
    required this.textColor,
  });

  final IconData icon;
  final String label;
  final Color textColor;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: textColor.withOpacity(0.12),
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 12, color: textColor.withOpacity(0.9)),
          const SizedBox(width: 4),
          Text(
            label,
            style: TextStyle(
              color: textColor.withOpacity(0.9),
              fontSize: 11,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}
