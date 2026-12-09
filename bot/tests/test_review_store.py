import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import review_store


class ReviewStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        root = Path(self.temp_dir.name)
        review_store.DATA_DIR = root / "data"
        review_store.DATABASE = review_store.DATA_DIR / "test.sqlite3"
        review_store.PUBLIC_REVIEWS = root / "reviews.json"
        review_store.AUTO_PUBLISH = False
        review_store.init_db()

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_review(self, text):
        return review_store.create_review(
            "telegram", "user-1", "test_user", "Alex", 5, text
        )

    def test_pending_review_is_not_public_until_approved(self):
        review = self.add_review("A helpful project.")
        self.assertFalse(review_store.PUBLIC_REVIEWS.exists())

        changed, _, _ = review_store.moderate_review(review["id"], True)

        self.assertTrue(changed)
        public_reviews = json.loads(review_store.PUBLIC_REVIEWS.read_text())
        self.assertEqual(len(public_reviews), 1)
        self.assertEqual(public_reviews[0]["text"], "A helpful project.")
        self.assertNotIn("user_id", public_reviews[0])

    def test_rejected_review_is_never_added_to_public_file(self):
        review = self.add_review("Do not publish this.")

        changed, _, _ = review_store.moderate_review(review["id"], False)

        self.assertTrue(changed)
        self.assertEqual(review_store.get_review(review["id"])["status"], "rejected")
        self.assertFalse(review_store.PUBLIC_REVIEWS.exists())

    def test_review_can_only_be_moderated_once(self):
        review = self.add_review("Approved once.")
        review_store.moderate_review(review["id"], True)

        changed, _, message = review_store.moderate_review(review["id"], False)

        self.assertFalse(changed)
        self.assertIn("already been moderated", message)
        self.assertEqual(len(json.loads(review_store.PUBLIC_REVIEWS.read_text())), 1)

    def test_visitor_is_registered_once_and_last_seen_is_refreshed(self):
        is_new, first = review_store.register_visitor(
            "telegram", 44, "alex", "Alex Guest", "en"
        )
        self.assertTrue(is_new)

        is_new_again, updated = review_store.register_visitor(
            "telegram", 44, "alex_new", "Alex Updated", "ru"
        )

        self.assertFalse(is_new_again)
        self.assertEqual(updated["first_seen"], first["first_seen"])
        self.assertEqual(updated["username"], "alex_new")
        self.assertEqual(updated["display_name"], "Alex Updated")
        self.assertEqual(updated["language_code"], "ru")
        self.assertGreaterEqual(updated["last_seen"], first["last_seen"])
        self.assertEqual(review_store.admin_stats()["visitors"], 1)

    def test_new_leads_can_be_closed_and_stats_follow_status(self):
        lead_id = review_store.add_lead(
            "telegram", 44, "alex", "Alex Guest", "Need a website."
        )

        changed, lead = review_store.close_lead(lead_id)

        self.assertTrue(changed)
        self.assertEqual(lead["status"], "done")
        self.assertEqual(review_store.new_leads(), [])
        self.assertEqual(review_store.admin_stats()["new_leads"], 0)
        self.assertEqual(review_store.admin_stats()["total_leads"], 1)
        changed_again, _ = review_store.close_lead(lead_id)
        self.assertFalse(changed_again)

    def test_existing_leads_table_gets_status_migration(self):
        review_store.DATA_DIR.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(review_store.DATABASE) as db:
            db.execute("DROP TABLE leads")
            db.execute(
                """CREATE TABLE leads (
                    id INTEGER PRIMARY KEY,
                    platform TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    username TEXT NOT NULL DEFAULT '',
                    display_name TEXT NOT NULL,
                    request TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )"""
            )
        review_store.init_db()

        lead_id = review_store.add_lead(
            "telegram", 44, "alex", "Alex Guest", "Need a website."
        )
        self.assertEqual(review_store.new_leads()[0]["id"], lead_id)
        self.assertEqual(review_store.new_leads()[0]["status"], "new")


if __name__ == "__main__":
    unittest.main()
