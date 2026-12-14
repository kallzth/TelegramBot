import asyncio
import logging
from telegram import Update
from telegram.ext import ContextTypes
from bot.utils.sheets_utils import add_user_if_new, get_all_users_from_sheet

# Remembers users already saved since the last restart,
# so we don't hit Google Sheets on every message.
_known_ids = set()


def save_user(user_id: int, first_name: str, username: str = None):
    if user_id in _known_ids:
        return
    add_user_if_new(user_id, first_name, username)
    _known_ids.add(user_id)


def get_all_users() -> list:
    return get_all_users_from_sheet()


def get_user_count() -> int:
    return len(get_all_users_from_sheet())


async def track_user_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Runs on every update and silently saves the user. Never blocks the bot."""
    user = update.effective_user
    chat = update.effective_chat

    # Only real people in private chats can receive announcements
    if not user or user.is_bot or not chat or chat.type != "private":
        return

    try:
        await asyncio.to_thread(save_user, user.id, user.first_name, user.username)
    except Exception as e:
        logging.error("Could not track user %s: %s", user.id, e)