"""
Telegram delivery service.
Uses python-telegram-bot (async) to push the morning brief.
"""
import telegram
from config import get_settings


async def send_brief(text: str, chat_id: str | None = None) -> None:
    settings = get_settings()
    target_chat = chat_id or settings.telegram_chat_id

    if not settings.telegram_bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN is not set")
    if not target_chat:
        raise ValueError("TELEGRAM_CHAT_ID is not set")

    bot = telegram.Bot(token=settings.telegram_bot_token)
    # Telegram's MarkdownV2 lets us use bold/italic in the brief
    async with bot:
        await bot.send_message(
            chat_id=target_chat,
            text=text,
            parse_mode=telegram.constants.ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )
