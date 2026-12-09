import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BOT_DIR = Path(__file__).resolve().parent


def load_local_env():
    env_file = BOT_DIR / ".env"
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip("\"'")
        os.environ.setdefault(key.strip(), value)


load_local_env()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ADMIN_TELEGRAM_ID = os.getenv("ADMIN_TELEGRAM_ID", "").strip()
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "").strip()
ADMIN_DISCORD_ID = os.getenv("ADMIN_DISCORD_ID", "").strip()
DISCORD_REVIEW_CHANNEL_ID = os.getenv("DISCORD_REVIEW_CHANNEL_ID", "").strip()
DISCORD_GUILD_ID = os.getenv("DISCORD_GUILD_ID", "").strip()
DISCORD_INVITE_URL = os.getenv("DISCORD_INVITE_URL", "").strip()
PORTFOLIO_URL = os.getenv(
    "PORTFOLIO_URL", "https://github.com/Surpr1seeeeee/portfolio"
).strip()
TELEGRAM_CONTACT_URL = os.getenv(
    "TELEGRAM_CONTACT_URL", "https://t.me/Surpr1se_n1"
).strip()
AUTO_PUBLISH = os.getenv("AUTO_PUBLISH", "0").strip().lower() in {
    "1",
    "true",
    "yes",
}

PRICES = (
    ("Лендинг", "от 3 500 ₴ (5–10 дней)"),
    ("Сайт-визитка до 5 страниц", "от 5 500 ₴ (7–14 дней)"),
    ("Интернет-магазин", "от 12 000 ₴ (от 3 недель)"),
    ("Telegram-бот: меню, заявки, рассылки", "от 2 000 ₴ (2–5 дней)"),
    ("Telegram-бот с оплатой, записью и админкой", "от 5 000 ₴ (5–10 дней)"),
    ("Discord-бот", "от 1 800 ₴ (2–5 дней)"),
    ("Программа, парсер или скрипт", "от 1 500 ₴ (от 2 дней)"),
    ("Дизайн лендинга в Figma", "от 3 000 ₴ (3–7 дней)"),
    ("Анимации для готового сайта", "от 1 000 ₴ (от 1 дня)"),
)
