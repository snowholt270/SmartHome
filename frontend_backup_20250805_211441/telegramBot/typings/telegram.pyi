# Type stub for telegram package to suppress linting errors
from typing import Any, Optional, Dict, List, Callable, Union

class Update:
    message: Optional['Message']
    callback_query: Optional['CallbackQuery']
    effective_user: Optional['User']
    effective_chat: Optional['Chat']

class Message:
    text: Optional[str]
    chat: 'Chat'
    from_user: Optional['User']
    
    async def reply_text(
        self, 
        text: str, 
        reply_markup: Optional[Any] = None,
        parse_mode: Optional[str] = None,
        **kwargs: Any
    ) -> 'Message': ...

class CallbackQuery:
    data: Optional[str]
    message: Optional['Message']
    from_user: 'User'
    
    async def answer(self, text: Optional[str] = None, **kwargs: Any) -> bool: ...
    async def edit_message_text(
        self, 
        text: str, 
        reply_markup: Optional[Any] = None,
        parse_mode: Optional[str] = None,
        **kwargs: Any
    ) -> Union['Message', bool]: ...

class User:
    id: int
    username: Optional[str]
    first_name: str
    last_name: Optional[str]

class Chat:
    id: int
    type: str

class InlineKeyboardButton:
    def __init__(self, text: str, callback_data: Optional[str] = None, **kwargs: Any) -> None: ...

class InlineKeyboardMarkup:
    def __init__(self, inline_keyboard: List[List[InlineKeyboardButton]]) -> None: ...

class Application:
    @classmethod
    def builder(cls) -> 'ApplicationBuilder': ...
    
    def add_handler(self, handler: Any) -> None: ...
    async def initialize(self) -> None: ...
    async def start(self) -> None: ...
    async def stop(self) -> None: ...
    
    @property
    def updater(self) -> 'Updater': ...

class ApplicationBuilder:
    def token(self, token: str) -> 'ApplicationBuilder': ...
    def build(self) -> Application: ...

class Updater:
    async def start_polling(self, **kwargs: Any) -> None: ...
    async def stop(self) -> None: ...

class ContextTypes:
    DEFAULT_TYPE: Any

class CommandHandler:
    def __init__(self, command: str, callback: Callable, **kwargs: Any) -> None: ...

class MessageHandler:
    def __init__(self, filters: Any, callback: Callable, **kwargs: Any) -> None: ...

class CallbackQueryHandler:
    def __init__(self, callback: Callable, **kwargs: Any) -> None: ...

class filters:
    TEXT: Any
    COMMAND: Any

class ParseMode:
    MARKDOWN: str
    HTML: str

class constants:
    class ParseMode:
        MARKDOWN: str
        HTML: str
