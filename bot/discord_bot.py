import asyncio
import traceback

import discord
from discord import app_commands
from discord.ext import commands

from config import (
    ADMIN_DISCORD_ID,
    AUTO_PUBLISH,
    DISCORD_BOT_TOKEN,
    DISCORD_GUILD_ID,
    DISCORD_INVITE_URL,
    DISCORD_REVIEW_CHANNEL_ID,
    PORTFOLIO_URL,
    PRICES,
    TELEGRAM_CONTACT_URL,
)
from review_store import (
    add_lead,
    create_review,
    init_db,
    moderate_review,
    pending_reviews,
)


def prices_text():
    return "\n".join(f"• **{name}** — {price}" for name, price in PRICES)


async def notify_admin(bot, content, review_id=None):
    view = ReviewModerationView(review_id) if review_id is not None else None
    if DISCORD_REVIEW_CHANNEL_ID:
        channel = bot.get_channel(int(DISCORD_REVIEW_CHANNEL_ID))
        if channel is None:
            channel = await bot.fetch_channel(int(DISCORD_REVIEW_CHANNEL_ID))
        await channel.send(content, view=view)
        return
    if not ADMIN_DISCORD_ID:
        raise RuntimeError("Set ADMIN_DISCORD_ID or DISCORD_REVIEW_CHANNEL_ID in bot/.env.")
    owner = await bot.fetch_user(int(ADMIN_DISCORD_ID))
    await owner.send(content, view=view)


class ReviewModerationView(discord.ui.View):
    def __init__(self, review_id):
        super().__init__(timeout=None)
        self.review_id = int(review_id)
        self.approve.custom_id = f"portfolio-review-approve:{review_id}"
        self.approve.label = (
            "Одобрить и опубликовать"
            if AUTO_PUBLISH
            else "Одобрить (публикация вручную)"
        )
        self.reject.custom_id = f"portfolio-review-reject:{review_id}"

    async def finish(self, interaction, approve):
        if not ADMIN_DISCORD_ID or str(interaction.user.id) != ADMIN_DISCORD_ID:
            await interaction.response.send_message(
                "Это действие доступно только владельцу.", ephemeral=True
            )
            return
        changed, review, status = await asyncio.to_thread(
            moderate_review, self.review_id, approve
        )
        await interaction.response.edit_message(
            content=f"Отзыв #{self.review_id}: {status}",
            view=None if changed else self,
        )
        if changed and review and review["platform"] == "discord":
            try:
                guest = await interaction.client.fetch_user(int(review["user_id"]))
                guest_status = (
                    "Спасибо! Ваш отзыв одобрен владельцем."
                    if approve
                    else "Спасибо за отзыв. Владелец проверил его; публикации не будет."
                )
                await guest.send(guest_status)
            except discord.HTTPException:
                traceback.print_exc()

    @discord.ui.button(label="Одобрить и опубликовать", style=discord.ButtonStyle.success)
    async def approve(self, interaction, button):
        await self.finish(interaction, True)

    @discord.ui.button(label="Отклонить", style=discord.ButtonStyle.danger)
    async def reject(self, interaction, button):
        await self.finish(interaction, False)


class ReviewModal(discord.ui.Modal, title="Оставить отзыв"):
    name = discord.ui.TextInput(
        label="Как к вам обращаться? (необязательно)",
        placeholder="Можно указать псевдоним",
        required=False,
        max_length=80,
    )
    rating = discord.ui.TextInput(
        label="Оценка от 1 до 5",
        placeholder="5",
        min_length=1,
        max_length=1,
    )
    review = discord.ui.TextInput(
        label="Ваш отзыв",
        style=discord.TextStyle.paragraph,
        placeholder="Не добавляйте личные или чувствительные данные",
        min_length=5,
        max_length=1200,
    )

    async def on_submit(self, interaction):
        rating_text = str(self.rating.value).strip()
        if rating_text not in {"1", "2", "3", "4", "5"}:
            await interaction.response.send_message(
                "Оценка должна быть числом от 1 до 5.", ephemeral=True
            )
            return
        name = str(self.name.value).strip() or "Гость"
        review = await asyncio.to_thread(
            create_review,
            "discord",
            interaction.user.id,
            interaction.user.name,
            name,
            int(rating_text),
            str(self.review.value).strip(),
        )
        await interaction.response.send_message(
            "Спасибо! Отзыв отправлен владельцу. На сайте он появится только после ручного одобрения.",
            ephemeral=True,
        )
        try:
            await notify_admin(
                interaction.client,
                f"Новый отзыв #{review['id']} из Discord\n"
                f"Имя: {review['name']}\nОценка: {review['rating']}/5\n"
                f"Автор: {interaction.user} (`{interaction.user.id}`)\n\n{review['text']}",
                review["id"],
            )
        except Exception:
            traceback.print_exc()


class PortfolioBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=discord.Intents.none())

    async def setup_hook(self):
        init_db()
        for review in pending_reviews():
            if review["platform"] == "discord":
                self.add_view(ReviewModerationView(review["id"]))
        if DISCORD_GUILD_ID:
            guild = discord.Object(id=int(DISCORD_GUILD_ID))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()


bot = PortfolioBot()


@bot.tree.command(name="start", description="Показать возможности бота портфолио")
async def start(interaction: discord.Interaction):
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="Портфолио", url=PORTFOLIO_URL))
    view.add_item(discord.ui.Button(label="Telegram", url=TELEGRAM_CONTACT_URL))
    if DISCORD_INVITE_URL:
        view.add_item(discord.ui.Button(label="Discord server", url=DISCORD_INVITE_URL))
    await interaction.response.send_message(
        "Привет! Здесь можно посмотреть работы и цены, оставить отзыв или отправить заявку.\n"
        "Отзывы появляются на сайте только после ручного подтверждения владельцем.\n"
        "Команды: `/services`, `/prices`, `/review`, `/request`, `/contact`.",
        view=view,
        ephemeral=True,
    )


@bot.tree.command(name="services", description="Какие услуги доступны")
async def services(interaction: discord.Interaction):
    await interaction.response.send_message(
        "• Адаптивные сайты для малого бизнеса\n"
        "• Telegram- и Discord-боты\n"
        "• Сбор отзывов с ручным подтверждением\n"
        "• Уведомления и простые автоматизации",
        ephemeral=True,
    )


@bot.tree.command(name="prices", description="Ориентировочные стартовые цены")
async def prices(interaction: discord.Interaction):
    await interaction.response.send_message(
        "💰 **Цены**\n\n"
        + prices_text()
        + "\n\nЦена «от» — за базовый объём. Точную стоимость и срок назову после короткого обсуждения.",
        ephemeral=True,
    )


@bot.tree.command(name="portfolio", description="Ссылка на портфолио")
async def portfolio(interaction: discord.Interaction):
    await interaction.response.send_message(PORTFOLIO_URL, ephemeral=True)


@bot.tree.command(name="contact", description="Связаться с Surpr1se")
async def contact(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"Telegram: {TELEGRAM_CONTACT_URL}", ephemeral=True
    )


@bot.tree.command(name="review", description="Отправить отзыв на проверку")
async def review(interaction: discord.Interaction):
    await interaction.response.send_modal(ReviewModal())


@bot.tree.command(name="request", description="Отправить запрос на сайт или бота")
@app_commands.describe(description="Коротко опишите, что вам нужно")
async def request(interaction: discord.Interaction, description: str):
    description = description.strip()
    if not description or len(description) > 2000:
        await interaction.response.send_message(
            "Опишите запрос (до 2000 символов).", ephemeral=True
        )
        return
    await asyncio.to_thread(
        add_lead,
        "discord",
        interaction.user.id,
        interaction.user.name,
        interaction.user.display_name,
        description,
    )
    await interaction.response.send_message(
        "Запрос отправлен владельцу. Он ответит вам в Discord.", ephemeral=True
    )
    try:
        await notify_admin(
            bot,
            f"Новый запрос из Discord от {interaction.user} "
            f"(`{interaction.user.id}`)\n\n{description}",
        )
    except Exception:
        traceback.print_exc()


def run():
    if not DISCORD_BOT_TOKEN:
        raise RuntimeError("Set DISCORD_BOT_TOKEN in bot/.env to start the Discord bot.")
    bot.run(DISCORD_BOT_TOKEN)
