import json
import time
import traceback
import hashlib
from urllib.error import HTTPError, URLError
from urllib.parse import unquote
from urllib.request import Request, urlopen

from config import (
    ADMIN_TELEGRAM_ID,
    AUTO_PUBLISH,
    DISCORD_INVITE_URL,
    PORTFOLIO_URL,
    PRICES,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CONTACT_URL,
)
from review_store import (
    add_lead,
    clear_flow,
    close_lead,
    create_review,
    get_flow,
    get_lead,
    get_state,
    init_db,
    moderate_review,
    admin_stats,
    new_leads,
    pending_reviews,
    recent_visitors,
    register_visitor,
    set_flow,
    set_state,
)


API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


def api(method, payload=None):
    data = json.dumps(payload or {}).encode("utf-8")
    request = Request(
        f"{API}/{method}",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=40) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as error:
        raise RuntimeError(f"Telegram {method} request failed: {error}") from error
    if not result.get("ok"):
        raise RuntimeError(f"Telegram {method} returned an error: {result}")
    return result.get("result")


def keyboard(rows):
    return {"inline_keyboard": rows}


def menu_keyboard():
    return keyboard(
        [
            [{"text": "🌐 Портфолио", "url": PORTFOLIO_URL}],
            [{"text": "🧩 Услуги", "callback_data": "menu:services"}],
            [{"text": "💰 Цены", "callback_data": "menu:prices"}],
            [{"text": "✍️ Оставить отзыв", "callback_data": "menu:review"}],
            [{"text": "📝 Обсудить проект", "callback_data": "menu:quote"}],
            [{"text": "📬 Написать Surpr1se", "url": TELEGRAM_CONTACT_URL}],
        ]
        + (
            [[{"text": "Discord server", "url": DISCORD_INVITE_URL}]]
            if DISCORD_INVITE_URL
            else []
        )
    )


def send_message(chat_id, text, reply_markup=None):
    payload = {"chat_id": chat_id, "text": text}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return api("sendMessage", payload)


def answer_callback(callback_id, text=""):
    api("answerCallbackQuery", {"callback_query_id": callback_id, "text": text[:180]})


def quote_text():
    return "\n".join(f"• {name} — {price}" for name, price in PRICES)


def admin_keyboard():
    return keyboard(
        [
            [{"text": "📊 Сводка", "callback_data": "admin:stats"}],
            [{"text": "⭐ Отзывы на проверке", "callback_data": "admin:reviews"}],
            [{"text": "📨 Новые заявки", "callback_data": "admin:leads"}],
            [{"text": "👥 Последние посетители", "callback_data": "admin:visitors"}],
            [{"text": "💰 Прайс", "callback_data": "admin:prices"}],
        ]
    )


def _display_user(sender):
    name = " ".join(
        part
        for part in (sender.get("first_name", ""), sender.get("last_name", ""))
        if part
    ).strip() or "Имя не указано"
    username = f"@{sender['username']}" if sender.get("username") else "не задан"
    user_id = sender.get("id", "неизвестен")
    return name, username, user_id


def process_project_order(sender, start_payload):
    raw_payload = unquote(start_payload.removeprefix("order-"))
    parts = raw_payload.split("|", 3)
    if len(parts) < 3:
        return False

    project_code = parts[0]
    addon_codes = parts[1] if len(parts) > 1 else "none"
    estimate = parts[2] if len(parts) > 2 else "не указано"
    contact = parts[3].strip() if len(parts) > 3 else ""

    project_names = {"lp": "Landing page / Лендинг", "biz": "Business website / Сайт для бизнеса"}
    addon_names = {
        "tg": "Telegram bot",
        "ds": "Discord bot",
        "acc": "Customer accounts",
        "loc": "EN / UK / RU localization",
    }
    project = project_names.get(project_code, project_code)
    addons = (
        ", ".join(addon_names.get(code, code) for code in addon_codes.split(",") if code)
        if addon_codes and addon_codes != "none"
        else "None"
    )
    name, username, user_id = _display_user(sender)

    payload_key = hashlib.sha256(
        f"{user_id}:{start_payload}".encode("utf-8")
    ).hexdigest()
    if get_state(f"telegram_project_order:{payload_key}", ""):
        return False

    lead_id = add_lead(
        "telegram",
        user_id,
        username[1:] if username.startswith("@") else "",
        name,
        f"Заказ с калькулятора портфолио\n"
        f"Проект: {project}\n"
        f"Дополнения: {addons}\n"
        f"Контакт с формы: {contact or 'не указан'}\n"
        f"Оценка: ₴{estimate}",
    )
    set_state(f"telegram_project_order:{payload_key}", str(lead_id))
    notify_admin(
        f"Новый заказ #{lead_id} с сайта\n"
        f"Имя: {name}\n"
        f"Username: {username}\n"
        f"Telegram ID: {user_id}\n"
        f"Контакт с формы: {contact or 'не указан'}\n"
        f"Проект: {project}\n"
        f"Дополнения: {addons}\n"
        f"Оценка: ₴{estimate}",
        reply_markup=keyboard(
            [
                [{
                    "text": "✅ Отметить обработанной",
                    "callback_data": f"admin:lead:done:{lead_id}",
                }],
                [{
                    "text": "💬 Написать клиенту",
                    "callback_data": f"admin:lead:reply:{lead_id}",
                }],
            ]
        ),
    )
    send_message(
        user_id,
        "Спасибо! Ваш проектный запрос принят. Surpr1se получит детали и свяжется с вами в Telegram.",
        menu_keyboard(),
    )
    return True


def notify_new_visitor(sender, start_payload=""):
    name, username, user_id = _display_user(sender)
    language = sender.get("language_code", "не указан")
    text = (
        "👋 Новый человек впервые открыл бота\n"
        f"Имя: {name}\n"
        f"Username: {username}\n"
        f"Telegram ID: {user_id}\n"
        f"Язык Telegram: {language}"
    )
    if start_payload:
        text += f"\nМетка перехода: {start_payload[:100]}"
    notify_admin(
        text,
        reply_markup=keyboard(
            [[{"text": "⚙️ Открыть админ-панель", "callback_data": "admin:menu"}]]
        ),
    )


def notify_admin(text, review_id=None, reply_markup=None):
    if not ADMIN_TELEGRAM_ID:
        raise RuntimeError("Set ADMIN_TELEGRAM_ID in bot/.env to receive notifications.")
    markup = reply_markup
    if review_id is not None:
        approve_label = (
            "✅ Да, опубликовать"
            if AUTO_PUBLISH
            else "✅ Да, одобрить к публикации"
        )
        markup = keyboard(
            [[
                {"text": approve_label, "callback_data": f"admin:review:approve:{review_id}"},
                {"text": "❌ Нет, не публиковать", "callback_data": f"admin:review:reject:{review_id}"},
            ]]
        )
    send_message(ADMIN_TELEGRAM_ID, text, markup)


def require_admin(sender_id):
    return bool(ADMIN_TELEGRAM_ID) and str(sender_id) == ADMIN_TELEGRAM_ID


def handle_admin_command(chat_id, sender_id, command):
    if not require_admin(sender_id):
        send_message(chat_id, "Эта команда доступна только владельцу.")
        return True
    if command in {"/admin", "/panel"}:
        send_message(chat_id, "Панель администратора:", admin_keyboard())
    elif command == "/stats":
        show_admin_stats(chat_id)
    elif command == "/reviews":
        show_pending_reviews(chat_id)
    elif command == "/leads":
        show_new_leads(chat_id)
    elif command == "/visitors":
        show_recent_visitors(chat_id)
    else:
        return False
    return True


def show_admin_stats(chat_id):
    stats = admin_stats()
    send_message(
        chat_id,
        "📊 Сводка\n"
        f"Посетителей бота: {stats['visitors']}\n"
        f"Новых заявок: {stats['new_leads']}\n"
        f"Отзывов ждут решения: {stats['pending_reviews']}\n"
        f"Всего заявок: {stats['total_leads']}\n"
        f"Всего отзывов: {stats['total_reviews']}",
        admin_keyboard(),
    )


def show_pending_reviews(chat_id):
    reviews = pending_reviews(10)
    if not reviews:
        send_message(chat_id, "⭐ Нет отзывов, ожидающих решения.", admin_keyboard())
        return
    send_message(chat_id, f"⭐ Отзывы на проверке: {len(reviews)} (показаны последние 10)")
    for review in reviews:
        username = f"@{review['username']}" if review["username"] else "не задан"
        message = (
            f"Отзыв #{review['id']} · источник: {review['platform']}\n"
            f"Имя в отзыве: {review['name']}\n"
            f"Автор: {username} · ID: {review['user_id']}\n"
            f"Оценка: {'★' * review['rating']}{'☆' * (5 - review['rating'])} "
            f"({review['rating']}/5)\n"
            f"Дата: {review['created_at']}\n\n{review['text']}"
        )
        notify_admin(message, review["id"])


def show_new_leads(chat_id):
    leads = new_leads(10)
    if not leads:
        send_message(chat_id, "📨 Новых заявок нет.", admin_keyboard())
        return
    send_message(chat_id, f"📨 Новые заявки: {len(leads)} (показаны последние 10)")
    for lead in leads:
        username = f"@{lead['username']}" if lead["username"] else "не задан"
        send_message(
            chat_id,
            f"Заявка #{lead['id']} · {lead['platform']}\n"
            f"От: {lead['display_name']} · {username}\n"
            f"ID: {lead['user_id']}\n"
            f"Дата: {lead['created_at']}\n\n{lead['request']}",
            keyboard(
                [[
                    {
                        "text": "✅ Отметить обработанной",
                        "callback_data": f"admin:lead:done:{lead['id']}",
                    },
                    {
                        "text": "💬 Написать клиенту",
                        "callback_data": f"admin:lead:reply:{lead['id']}",
                    },
                ]]
            ),
        )


def show_recent_visitors(chat_id):
    visitors = recent_visitors(10)
    if not visitors:
        send_message(chat_id, "👥 Посетителей пока нет.", admin_keyboard())
        return
    lines = ["👥 Последние посетители бота:"]
    for visitor in visitors:
        username = f"@{visitor['username']}" if visitor["username"] else "username не задан"
        lines.append(
            f"• {visitor['display_name']} · {username} · ID {visitor['user_id']} "
            f"· впервые {visitor['first_seen']}"
        )
    send_message(chat_id, "\n".join(lines), admin_keyboard())


def handle_message(message):
    chat = message.get("chat", {})
    if chat.get("type") != "private":
        return
    chat_id = chat.get("id")
    text = (message.get("text") or "").strip()
    sender = message.get("from", {})
    if not chat_id:
        return
    command = text.split(maxsplit=1)[0].split("@", 1)[0].lower() if text else ""
    text_parts = text.split(maxsplit=1)
    start_payload = (
        text_parts[1]
        if command == "/start" and len(text_parts) > 1
        else ""
    )

    if sender.get("id") and not require_admin(sender["id"]):
        is_new, _ = register_visitor(
            "telegram",
            sender["id"],
            sender.get("username", ""),
            " ".join(
                part
                for part in (sender.get("first_name", ""), sender.get("last_name", ""))
                if part
            )
            or "Имя не указано",
            sender.get("language_code", ""),
        )
        if is_new:
            try:
                if not start_payload.startswith("order-"):
                    notify_new_visitor(sender, start_payload)
            except Exception:
                traceback.print_exc()
        if start_payload.startswith("order-"):
            try:
                process_project_order(sender, start_payload)
            except Exception:
                traceback.print_exc()

    if not text:
        return

    if command in {"/admin", "/panel", "/stats", "/reviews", "/leads", "/visitors"}:
        if handle_admin_command(chat_id, sender.get("id"), command):
            return

    owner_reply = get_flow(chat_id) if require_admin(sender.get("id")) else None
    if owner_reply and owner_reply.get("step") == "reply_client":
        if text == "/cancel":
            clear_flow(chat_id)
            send_message(chat_id, "Ответ клиенту отменён.", admin_keyboard())
            return
        target_chat = owner_reply.get("target_chat")
        if target_chat:
            try:
                send_message(
                    target_chat,
                    "💬 Ответ Surpr1se по вашему проекту:\n\n" + text,
                    menu_keyboard(),
                )
                clear_flow(chat_id)
                send_message(
                    chat_id,
                    f"Сообщение отправлено клиенту Telegram ID {target_chat}.",
                    admin_keyboard(),
                )
            except Exception:
                traceback.print_exc()
                send_message(chat_id, "Не удалось отправить сообщение клиенту. Проверьте ID или попробуйте позже.")
        else:
            clear_flow(chat_id)
            send_message(chat_id, "Не удалось определить чат клиента.", admin_keyboard())
        return

    if command in {"/start", "/menu"}:
        clear_flow(chat_id)
        send_message(
            chat_id,
            "Привет! Здесь можно посмотреть услуги и цены, обсудить заказ или оставить отзыв.\n\n"
            "Отзывы публикуются только после ручного одобрения владельцем. Не отправляйте "
            "конфиденциальные данные.",
            menu_keyboard(),
        )
        return
    if text in {"/myid", "/id"}:
        send_message(
            chat_id,
            f"Ваш числовой Telegram ID: `{sender.get('id', chat_id)}`\n"
            "Скопируйте число в ADMIN_TELEGRAM_ID в файле bot/.env, затем "
            "остановите и снова запустите бота. Не публикуйте файл .env.",
            menu_keyboard(),
        )
        return
    if text == "/cancel":
        clear_flow(chat_id)
        send_message(chat_id, "Действие отменено.", menu_keyboard())
        return
    flow = get_flow(chat_id)
    if not flow:
        send_message(chat_id, "Выберите нужный пункт в меню:", menu_keyboard())
        return
    if flow.get("step") == "review_name":
        name = "Гость" if text == "-" else text
        if len(name) > 80:
            send_message(chat_id, "Имя слишком длинное. Укажите до 80 символов или отправьте «-» анонимно.")
            return
        flow.update({"step": "review_rating", "name": name})
        set_flow(chat_id, flow)
        send_message(
            chat_id,
            "Оцените работу от 1 до 5:",
            keyboard(
                [[
                    {"text": str(rating), "callback_data": f"review:rating:{rating}"}
                    for rating in range(1, 6)
                ]]
            ),
        )
        return
    if flow.get("step") == "review_text":
        if len(text) > 1200:
            send_message(chat_id, "Отзыв слишком длинный. Пожалуйста, уложитесь в 1200 символов.")
            return
        review = create_review(
            "telegram",
            sender.get("id", chat_id),
            sender.get("username", ""),
            flow.get("name", "Гость"),
            flow["rating"],
            text,
        )
        clear_flow(chat_id)
        send_message(
            chat_id,
            "Спасибо! Отзыв отправлен владельцу на проверку. На сайте он появится только после одобрения.",
            menu_keyboard(),
        )
        author_name, username, user_id = _display_user(sender)
        notify_admin(
            f"⭐ Новый отзыв #{review['id']}\n"
            f"Где оставлен: Telegram-бот\n"
            f"Имя, указанное в отзыве: {review['name']}\n"
            f"Кто отправил: {author_name}\n"
            f"Username: {username}\n"
            f"Telegram ID: {user_id}\n"
            f"Оценка: {'★' * review['rating']}{'☆' * (5 - review['rating'])} "
            f"({review['rating']}/5)\n"
            f"Дата: {review['created_at']}\n\n"
            f"Текст: {review['text']}",
            review["id"],
        )
        return
    if flow.get("step") == "quote":
        if len(text) > 2000:
            send_message(chat_id, "Сообщение слишком длинное. Ограничение — 2000 символов.")
            return
        author_name, username, user_id = _display_user(sender)
        lead_id = add_lead(
            "telegram",
            user_id if user_id != "неизвестен" else chat_id,
            username[1:] if username.startswith("@") else "",
            author_name,
            text,
        )
        clear_flow(chat_id)
        send_message(chat_id, "Заявка отправлена. Surpr1se свяжется с вами в этом чате.", menu_keyboard())
        notify_admin(
            f"Новая заявка из Telegram\n"
            f"От: {author_name} ({username}, ID {user_id})\n"
            f"Заявка #{lead_id}\n\n{text}",
            reply_markup=keyboard(
                [
                    [{
                        "text": "✅ Отметить обработанной",
                        "callback_data": f"admin:lead:done:{lead_id}",
                    }],
                    [{
                        "text": "💬 Написать клиенту",
                        "callback_data": f"admin:lead:reply:{lead_id}",
                    }],
                ]
            ),
        )


def handle_admin_callback(data, callback_id, chat_id, sender_id):
    if not require_admin(sender_id):
        answer_callback(callback_id, "Это действие доступно только владельцу.")
        return

    parts = data.split(":")
    action = parts[1] if len(parts) > 1 else ""
    if action == "menu":
        answer_callback(callback_id)
        send_message(chat_id, "Панель администратора:", admin_keyboard())
    elif action == "stats":
        answer_callback(callback_id)
        show_admin_stats(chat_id)
    elif action == "reviews":
        answer_callback(callback_id)
        show_pending_reviews(chat_id)
    elif action == "leads":
        answer_callback(callback_id)
        show_new_leads(chat_id)
    elif action == "visitors":
        answer_callback(callback_id)
        show_recent_visitors(chat_id)
    elif action == "prices":
        answer_callback(callback_id)
        send_message(
            chat_id,
            "💰 Текущий прайс\n\n" + quote_text()
            + "\n\nЦена «от» — за базовый объём. Точную стоимость и срок назову после короткого обсуждения.",
            admin_keyboard(),
        )
    elif action == "review" and len(parts) == 4 and parts[2] in {"approve", "reject"}:
        review_id = int(parts[3])
        approve = parts[2] == "approve"
        changed, review, status = moderate_review(review_id, approve)
        answer_callback(callback_id, "Решение сохранено." if changed else "Отзыв уже обработан.")
        if review:
            send_message(ADMIN_TELEGRAM_ID, f"Отзыв #{review_id}: {status}", admin_keyboard())
            if changed and review["platform"] == "telegram":
                guest_status = (
                    "Спасибо! Ваш отзыв одобрен владельцем."
                    if approve
                    else "Спасибо за отзыв. Владелец проверил его; публикации не будет."
                )
                try:
                    send_message(review["user_id"], guest_status)
                except Exception:
                    traceback.print_exc()
    elif action == "lead" and len(parts) == 4 and parts[2] == "done":
        changed, lead = close_lead(int(parts[3]))
        answer_callback(callback_id, "Заявка отмечена." if changed else "Заявка уже обработана.")
        if lead:
            send_message(
                chat_id,
                f"Заявка #{lead['id']}: "
                f"{'отмечена обработанной' if changed else 'уже была обработана'}.",
                admin_keyboard(),
            )
    elif action == "lead" and len(parts) == 4 and parts[2] == "reply":
        lead = get_lead(int(parts[3]))
        if not lead:
            answer_callback(callback_id, "Заявка не найдена.")
            return
        set_flow(chat_id, {
            "step": "reply_client",
            "target_chat": lead["user_id"],
            "lead_id": lead["id"],
        })
        answer_callback(callback_id)
        send_message(
            chat_id,
            f"Напишите ответ клиенту по заявке #{lead['id']} одним сообщением. "
            "Для отмены отправьте /cancel.",
        )
    else:
        answer_callback(callback_id, "Неизвестное действие.")


def handle_callback(callback):
    callback_id = callback.get("id")
    data = callback.get("data", "")
    message = callback.get("message", {})
    chat_id = message.get("chat", {}).get("id")
    sender_id = str(callback.get("from", {}).get("id", ""))
    try:
        if data.startswith("admin:"):
            handle_admin_callback(data, callback_id, chat_id, sender_id)
            return

        if data.startswith("menu:"):
            action = data.split(":", 1)[1]
            if action == "services":
                send_message(
                    chat_id,
                    "Что могу сделать:\n• адаптивные сайты для малого бизнеса\n"
                    "• Telegram- и Discord-боты\n• сбор отзывов с ручным подтверждением\n"
                    "• уведомления и простые автоматизации",
                    menu_keyboard(),
                )
            elif action == "prices":
                send_message(chat_id, "💰 Цены\n\n" + quote_text() +
                             "\n\nЦена «от» — за базовый объём. Точную стоимость и срок назову после короткого обсуждения.", menu_keyboard())
            elif action == "review":
                set_flow(chat_id, {"step": "review_name"})
                send_message(
                    chat_id,
                    "Как указать ваше имя? Напишите имя или отправьте «-», чтобы оставить отзыв анонимно. "
                    "Публично отзыв появится только после одобрения владельцем.",
                )
            elif action == "quote":
                set_flow(chat_id, {"step": "quote"})
                send_message(
                    chat_id,
                    "Коротко опишите, какой сайт или бот вам нужен. Не отправляйте пароли и платёжные данные.",
                )
            answer_callback(callback_id)
            return

        parts = data.split(":")
        if parts[0] == "review" and parts[1] == "rating":
            flow = get_flow(chat_id)
            rating = int(parts[2])
            if not flow or flow.get("step") != "review_rating" or rating not in range(1, 6):
                answer_callback(callback_id, "Шаг уже завершён или истёк.")
                return
            flow.update({"step": "review_text", "rating": rating})
            set_flow(chat_id, flow)
            answer_callback(callback_id)
            send_message(chat_id, "Напишите отзыв одним сообщением (до 1200 символов). Для отмены отправьте /cancel.")
            return

        if len(parts) >= 3 and parts[0] == "review" and parts[1] in {"approve", "reject"}:
            if not require_admin(sender_id):
                answer_callback(callback_id, "Это действие доступно только владельцу.")
                return
            review_id = int(parts[2])
            approve = parts[1] == "approve"
            changed, review, status = moderate_review(review_id, approve)
            answer_callback(callback_id, "Готово." if changed else "Уже обработано.")
            if review:
                send_message(ADMIN_TELEGRAM_ID, f"Отзыв #{review_id}: {status}")
                if changed and review["platform"] == "telegram":
                    guest_status = (
                        "Спасибо! Ваш отзыв одобрен владельцем."
                        if approve
                        else "Спасибо за отзыв. Владелец проверил его; публикации не будет."
                    )
                    send_message(review["user_id"], guest_status)
            return
        answer_callback(callback_id, "Неизвестное действие.")
    except Exception:
        traceback.print_exc()
        answer_callback(callback_id, "Ошибка обработки. Подробности записаны в терминал.")


def handle_update(update):
    if update.get("callback_query"):
        handle_callback(update["callback_query"])
    elif update.get("message"):
        handle_message(update["message"])


def main():
    if not TELEGRAM_BOT_TOKEN:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in bot/.env to start the Telegram bot.")
    init_db()
    offset = int(get_state("telegram_update_offset", "0"))
    print("Telegram bot polling started.")
    while True:
        try:
            updates = api(
                "getUpdates",
                {
                    "offset": offset,
                    "timeout": 25,
                    "allowed_updates": ["message", "callback_query"],
                },
            )
            for update in updates:
                try:
                    handle_update(update)
                except Exception:
                    traceback.print_exc()
                offset = update["update_id"] + 1
                set_state("telegram_update_offset", offset)
        except Exception as error:
            print(f"Telegram polling error: {error}")
            time.sleep(5)


if __name__ == "__main__":
    main()
