import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import review_store
import telegram_bot


class TelegramReviewFlowTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        root = Path(self.temp_dir.name)
        review_store.DATA_DIR = root / "data"
        review_store.DATABASE = review_store.DATA_DIR / "test.sqlite3"
        review_store.PUBLIC_REVIEWS = root / "reviews.json"
        review_store.AUTO_PUBLISH = False
        review_store.init_db()
        self.calls = []
        self.admin_id = telegram_bot.ADMIN_TELEGRAM_ID
        telegram_bot.ADMIN_TELEGRAM_ID = "999"
        self.api_patch = patch.object(telegram_bot, "api", self.fake_api)
        self.api_patch.start()

    def tearDown(self):
        self.api_patch.stop()
        telegram_bot.ADMIN_TELEGRAM_ID = self.admin_id
        self.temp_dir.cleanup()

    def fake_api(self, method, payload=None):
        self.calls.append((method, payload or {}))
        return []

    def callback(self, data, sender_id=999, chat_id=999, callback_id="callback"):
        telegram_bot.handle_callback(
            {
                "id": callback_id,
                "data": data,
                "message": {"chat": {"id": chat_id}},
                "from": {"id": sender_id},
            }
        )

    def test_owner_approval_is_required_before_publication(self):
        telegram_bot.handle_callback(
            {
                "id": "menu-review",
                "data": "menu:review",
                "message": {"chat": {"id": 123}},
                "from": {"id": 123},
            }
        )
        telegram_bot.handle_message(
            {
                "chat": {"id": 123, "type": "private"},
                "from": {"id": 123, "username": "guest", "first_name": "Guest"},
                "text": "Guest",
            }
        )
        telegram_bot.handle_callback(
            {
                "id": "rating",
                "data": "review:rating:5",
                "message": {"chat": {"id": 123}},
                "from": {"id": 123},
            }
        )
        telegram_bot.handle_message(
            {
                "chat": {"id": 123, "type": "private"},
                "from": {"id": 123, "username": "guest", "first_name": "Guest"},
                "text": "Clear communication and a lovely website.",
            }
        )

        pending = review_store.pending_reviews()
        self.assertEqual(len(pending), 1)
        self.assertFalse(review_store.PUBLIC_REVIEWS.exists())
        review_id = pending[0]["id"]
        admin_notice = [
            payload
            for method, payload in self.calls
            if method == "sendMessage" and payload.get("chat_id") == "999"
        ][-1]
        self.assertIn(f"admin:review:approve:{review_id}", json.dumps(admin_notice))

        self.callback(f"admin:review:approve:{review_id}", callback_id="approve")

        public = json.loads(review_store.PUBLIC_REVIEWS.read_text(encoding="utf-8"))
        self.assertEqual(len(public), 1)
        self.assertEqual(public[0]["text"], "Clear communication and a lovely website.")
        self.assertNotIn("user_id", public[0])

    def test_first_time_visitor_alert_is_sent_once_with_profile_details(self):
        message = {
            "chat": {"id": 123, "type": "private"},
            "from": {
                "id": 123,
                "username": "guest_name",
                "first_name": "Guest",
                "last_name": "Person",
                "language_code": "en",
            },
            "text": "/start@PortfolioBot campaign-42",
        }

        telegram_bot.handle_message(message)
        telegram_bot.handle_message({**message, "text": "Another message"})

        notices = [
            payload["text"]
            for method, payload in self.calls
            if method == "sendMessage" and payload.get("chat_id") == "999"
        ]
        self.assertEqual(len(notices), 1)
        for detail in ("Guest Person", "@guest_name", "Telegram ID: 123", "en", "campaign-42"):
            self.assertIn(detail, notices[0])

    def test_project_calculator_start_creates_lead_notification(self):
        telegram_bot.handle_message(
            {
                "chat": {"id": 123, "type": "private"},
                "from": {
                    "id": 123,
                    "username": "guest",
                    "first_name": "Guest",
                    "language_code": "en",
                },
                "text": "/start order-Guest%7CBusiness%20website%7CTelegram%20bot%7C%E2%82%B913%2C500",
            }
        )

        leads = review_store.new_leads()
        self.assertEqual(len(leads), 1)
        self.assertIn("Заказ с калькулятора", leads[0]["request"])
        self.assertTrue(
            any(
                "Новый заказ #1" in payload["text"]
                for method, payload in self.calls
                if method == "sendMessage"
            )
        )

    def test_project_order_is_not_duplicated_when_existing_visitor_restarts(self):
        update = {
            "chat": {"id": 123, "type": "private"},
            "from": {
                "id": 123,
                "username": "guest",
                "first_name": "Guest",
                "language_code": "en",
            },
            "text": "/start order-biz|tg,acc|19500|guest@example.com",
        }
        telegram_bot.handle_message(update)
        telegram_bot.handle_message(update)

        self.assertEqual(len(review_store.new_leads()), 1)

    def test_non_admin_cannot_open_admin_panel_or_approve_review(self):
        review = review_store.create_review(
            "telegram", 123, "guest", "Guest", 5, "Pending review."
        )

        self.callback("admin:menu", sender_id=123, chat_id=123)
        self.callback(
            f"admin:review:approve:{review['id']}", sender_id=123, chat_id=123
        )

        self.assertEqual(review_store.get_review(review["id"])["status"], "pending")
        self.assertFalse(review_store.PUBLIC_REVIEWS.exists())
        self.assertTrue(
            any(
                method == "answerCallbackQuery"
                and "только владельцу" in payload["text"]
                for method, payload in self.calls
            )
        )

    def test_admin_panel_lists_and_processes_reviews_and_leads(self):
        review = review_store.create_review(
            "telegram", 123, "guest", "Guest", 4, "A useful review."
        )
        review_store.register_visitor("telegram", 456, "recent", "Recent Guest", "en")
        lead_id = review_store.add_lead(
            "telegram", 123, "guest", "Guest", "I need a business website."
        )
        telegram_bot.handle_message(
            {
                "chat": {"id": 999, "type": "private"},
                "from": {"id": 999},
                "text": "/admin",
            }
        )
        self.callback("admin:stats")
        self.callback("admin:reviews")
        self.callback("admin:leads")
        self.callback("admin:visitors")
        self.callback("admin:prices")
        self.callback(f"admin:lead:done:{lead_id}")
        self.callback(f"admin:review:reject:{review['id']}")

        self.assertEqual(review_store.get_review(review["id"])["status"], "rejected")
        self.assertEqual(review_store.new_leads(), [])
        self.assertFalse(review_store.PUBLIC_REVIEWS.exists())
        sent = [
            payload["text"]
            for method, payload in self.calls
            if method == "sendMessage" and payload.get("chat_id") == 999
        ]
        self.assertTrue(any("Панель администратора" in text for text in sent))
        self.assertTrue(any("Посетителей бота: 1" in text for text in sent))
        self.assertTrue(any("Recent Guest" in text for text in sent))
        self.assertTrue(any("12 000" in text or "от 3 500" in text for text in sent))
        self.assertTrue(any("I need a business website." in text for text in sent))

    def test_owner_can_reply_to_a_lead_from_admin_panel(self):
        lead_id = review_store.add_lead(
            "telegram", 123, "guest", "Guest", "Please call me about an account system."
        )

        self.callback(f"admin:lead:reply:{lead_id}", chat_id=999)
        telegram_bot.handle_message(
            {
                "chat": {"id": 999, "type": "private"},
                "from": {"id": 999, "first_name": "Owner"},
                "text": "Hi, tell me about the roles you need.",
            }
        )

        client_messages = [
            payload["text"]
            for method, payload in self.calls
            if method == "sendMessage"
            and str(payload.get("chat_id")) in {"123", "123.0"}
        ]
        self.assertTrue(
            any("Hi, tell me about the roles you need." in text for text in client_messages)
        )

    def test_first_time_notification_failure_does_not_block_visitor_reply(self):
        def failing_admin_api(method, payload=None):
            if method == "sendMessage" and payload.get("chat_id") == "999":
                raise RuntimeError("admin unavailable")
            return self.fake_api(method, payload)

        with patch.object(telegram_bot, "api", failing_admin_api), patch.object(
            telegram_bot.traceback, "print_exc"
        ):
            telegram_bot.handle_message(
                {
                    "chat": {"id": 123, "type": "private"},
                    "from": {"id": 123, "first_name": "Guest"},
                    "text": "/start",
                }
            )

        self.assertTrue(
            any(
                method == "sendMessage" and payload.get("chat_id") == 123
                for method, payload in self.calls
            )
        )

    def test_myid_command_works_before_owner_id_is_configured(self):
        telegram_bot.handle_message(
            {
                "chat": {"id": 123, "type": "private"},
                "from": {"id": 123, "username": "owner"},
                "text": "/myid",
            }
        )

        response = self.calls[-1][1]
        self.assertIn("123", response["text"])
        self.assertIn("ADMIN_TELEGRAM_ID", response["text"])

    def test_prices_menu_matches_portfolio_starter_prices(self):
        telegram_bot.handle_callback(
            {
                "id": "prices",
                "data": "menu:prices",
                "message": {"chat": {"id": 123}},
                "from": {"id": 123},
            }
        )

        text = [
            payload["text"]
            for method, payload in self.calls
            if method == "sendMessage" and payload.get("chat_id") == 123
        ][-1]
        for price in ("3 500", "5 500", "12 000", "2 000", "5 000", "1 800", "1 500", "3 000", "1 000"):
            self.assertIn(price, text)


if __name__ == "__main__":
    unittest.main()
