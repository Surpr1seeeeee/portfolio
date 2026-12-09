import threading

from config import (
    ADMIN_DISCORD_ID,
    ADMIN_TELEGRAM_ID,
    DISCORD_BOT_TOKEN,
    DISCORD_REVIEW_CHANNEL_ID,
    TELEGRAM_BOT_TOKEN,
)
from review_store import init_db


def main():
    if not TELEGRAM_BOT_TOKEN and not DISCORD_BOT_TOKEN:
        raise SystemExit(
            "Configure TELEGRAM_BOT_TOKEN and/or DISCORD_BOT_TOKEN in bot/.env."
        )
    if DISCORD_BOT_TOKEN and not ADMIN_DISCORD_ID:
        raise SystemExit("Set ADMIN_DISCORD_ID to restrict review moderation to the owner.")
    if DISCORD_BOT_TOKEN and not DISCORD_REVIEW_CHANNEL_ID and not ADMIN_DISCORD_ID:
        raise SystemExit("Set DISCORD_REVIEW_CHANNEL_ID or ADMIN_DISCORD_ID for Discord alerts.")
    init_db()

    if TELEGRAM_BOT_TOKEN and DISCORD_BOT_TOKEN:
        from telegram_bot import main as run_telegram
        from discord_bot import run as run_discord

        telegram = threading.Thread(
            target=run_telegram, name="telegram-bot", daemon=True
        )
        telegram.start()
        run_discord()
        return

    if TELEGRAM_BOT_TOKEN:
        from telegram_bot import main as run_telegram

        run_telegram()
        return

    from discord_bot import run as run_discord

    run_discord()


if __name__ == "__main__":
    main()
