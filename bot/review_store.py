import json
import sqlite3
import subprocess
import threading
from contextlib import contextmanager
from datetime import datetime, timezone

from config import AUTO_PUBLISH, ROOT


DATA_DIR = ROOT / "bot" / "data"
DATABASE = DATA_DIR / "bot.sqlite3"
PUBLIC_REVIEWS = ROOT / "reviews.json"
_publish_lock = threading.Lock()


@contextmanager
def _connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE, timeout=15)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    with _connect() as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                user_id TEXT NOT NULL,
                username TEXT NOT NULL DEFAULT '',
                name TEXT NOT NULL,
                rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
                text TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'approved', 'rejected')),
                created_at TEXT NOT NULL,
                published_at TEXT
            )"""
        )
        db.execute(
            """CREATE TABLE IF NOT EXISTS flows (
                chat_id TEXT PRIMARY KEY,
                payload TEXT NOT NULL
            )"""
        )
        db.execute(
            """CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                user_id TEXT NOT NULL,
                username TEXT NOT NULL DEFAULT '',
                display_name TEXT NOT NULL,
                request TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'new'
            )"""
        )
        columns = {
            row["name"] for row in db.execute("PRAGMA table_info(leads)").fetchall()
        }
        if "status" not in columns:
            db.execute(
                "ALTER TABLE leads ADD COLUMN status TEXT NOT NULL DEFAULT 'new'"
            )
        db.execute(
            """CREATE TABLE IF NOT EXISTS visitors (
                platform TEXT NOT NULL,
                user_id TEXT NOT NULL,
                username TEXT NOT NULL DEFAULT '',
                display_name TEXT NOT NULL,
                language_code TEXT NOT NULL DEFAULT '',
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                PRIMARY KEY (platform, user_id)
            )"""
        )
        db.execute(
            """CREATE TABLE IF NOT EXISTS bot_state (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )"""
        )


def _dict(row):
    return dict(row) if row else None


def get_flow(chat_id):
    with _connect() as db:
        row = db.execute(
            "SELECT payload FROM flows WHERE chat_id = ?", (str(chat_id),)
        ).fetchone()
    return json.loads(row["payload"]) if row else None


def set_flow(chat_id, payload):
    with _connect() as db:
        db.execute(
            """INSERT INTO flows (chat_id, payload) VALUES (?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET payload = excluded.payload""",
            (str(chat_id), json.dumps(payload, ensure_ascii=False)),
        )


def clear_flow(chat_id):
    with _connect() as db:
        db.execute("DELETE FROM flows WHERE chat_id = ?", (str(chat_id),))


def create_review(platform, user_id, username, name, rating, text):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect() as db:
        cursor = db.execute(
            """INSERT INTO reviews
            (platform, user_id, username, name, rating, text, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                platform,
                str(user_id),
                username[:100],
                name[:80],
                int(rating),
                text[:1200],
                now,
            ),
        )
        review_id = cursor.lastrowid
        row = db.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
    return _dict(row)


def get_review(review_id):
    with _connect() as db:
        row = db.execute(
            "SELECT * FROM reviews WHERE id = ?", (int(review_id),)
        ).fetchone()
    return _dict(row)


def pending_reviews(limit=10):
    with _connect() as db:
        rows = db.execute(
            """SELECT * FROM reviews WHERE status = 'pending'
            ORDER BY id DESC LIMIT ?""",
            (max(1, min(int(limit), 25)),),
        ).fetchall()
    return [_dict(row) for row in rows]


def moderate_review(review_id, approve):
    status = "approved" if approve else "rejected"
    published_at = datetime.now(timezone.utc).isoformat(timespec="seconds") if approve else None
    with _connect() as db:
        cursor = db.execute(
            """UPDATE reviews SET status = ?, published_at = ?
            WHERE id = ? AND status = 'pending'""",
            (status, published_at, int(review_id)),
        )
        row = db.execute(
            "SELECT * FROM reviews WHERE id = ?", (int(review_id),)
        ).fetchone()
    if cursor.rowcount != 1:
        return False, _dict(row), "This review has already been moderated."
    if not approve:
        return True, _dict(row), "Review rejected; it will not appear on the website."
    try:
        publish_approved_reviews()
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        return True, _dict(row), f"Review approved, but website publishing failed: {error}"
    if AUTO_PUBLISH:
        return True, _dict(row), "Review approved and pushed; GitHub Pages should update after its deployment finishes."
    return True, _dict(row), "Review approved locally. AUTO_PUBLISH is off; push the reviews.json change to publish it."


def _git(args, timeout=30):
    result = subprocess.run(
        ["git", "-C", str(ROOT), *args],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip() or "no Git output"
        raise RuntimeError(f"Git {' '.join(args)} failed: {detail}")
    return result


def add_lead(platform, user_id, username, display_name, request):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect() as db:
        cursor = db.execute(
            """INSERT INTO leads
            (platform, user_id, username, display_name, request, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                platform,
                str(user_id),
                username[:100],
                display_name[:100],
                request[:2000],
                now,
            ),
        )
        return cursor.lastrowid


def register_visitor(platform, user_id, username, display_name, language_code=""):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect() as db:
        cursor = db.execute(
            """INSERT INTO visitors
            (platform, user_id, username, display_name, language_code, first_seen, last_seen)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(platform, user_id) DO NOTHING""",
            (
                platform,
                str(user_id),
                username[:100],
                display_name[:120],
                language_code[:20],
                now,
                now,
            ),
        )
        is_new = cursor.rowcount == 1
        if not is_new:
            db.execute(
                """UPDATE visitors
                SET username = ?, display_name = ?, language_code = ?, last_seen = ?
                WHERE platform = ? AND user_id = ?""",
                (
                    username[:100],
                    display_name[:120],
                    language_code[:20],
                    now,
                    platform,
                    str(user_id),
                ),
            )
        row = db.execute(
            "SELECT * FROM visitors WHERE platform = ? AND user_id = ?",
            (platform, str(user_id)),
        ).fetchone()
    return is_new, _dict(row)


def admin_stats():
    with _connect() as db:
        return {
            "visitors": db.execute("SELECT COUNT(*) FROM visitors").fetchone()[0],
            "pending_reviews": db.execute(
                "SELECT COUNT(*) FROM reviews WHERE status = 'pending'"
            ).fetchone()[0],
            "new_leads": db.execute(
                "SELECT COUNT(*) FROM leads WHERE status = 'new'"
            ).fetchone()[0],
            "total_reviews": db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0],
            "total_leads": db.execute("SELECT COUNT(*) FROM leads").fetchone()[0],
        }


def new_leads(limit=10):
    with _connect() as db:
        rows = db.execute(
            """SELECT * FROM leads WHERE status = 'new'
            ORDER BY id DESC LIMIT ?""",
            (max(1, min(int(limit), 25)),),
        ).fetchall()
    return [_dict(row) for row in rows]


def close_lead(lead_id):
    with _connect() as db:
        cursor = db.execute(
            "UPDATE leads SET status = 'done' WHERE id = ? AND status = 'new'",
            (int(lead_id),),
        )
        row = db.execute(
            "SELECT * FROM leads WHERE id = ?", (int(lead_id),)
        ).fetchone()
    return cursor.rowcount == 1, _dict(row)


def get_lead(lead_id):
    with _connect() as db:
        row = db.execute(
            "SELECT * FROM leads WHERE id = ?", (int(lead_id),)
        ).fetchone()
    return _dict(row)


def recent_visitors(limit=10):
    with _connect() as db:
        rows = db.execute(
            """SELECT * FROM visitors ORDER BY last_seen DESC LIMIT ?""",
            (max(1, min(int(limit), 25)),),
        ).fetchall()
    return [_dict(row) for row in rows]


def get_state(key, default=""):
    with _connect() as db:
        row = db.execute(
            "SELECT value FROM bot_state WHERE key = ?", (key,)
        ).fetchone()
    return row["value"] if row else default


def set_state(key, value):
    with _connect() as db:
        db.execute(
            """INSERT INTO bot_state (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
            (key, str(value)),
        )


def publish_approved_reviews():
    with _publish_lock, _connect() as db:
        rows = db.execute(
            """SELECT id, name, rating, text, published_at
            FROM reviews WHERE status = 'approved'
            ORDER BY published_at DESC, id DESC"""
        ).fetchall()
        payload = [
            {
                "id": row["id"],
                "name": row["name"],
                "rating": row["rating"],
                "text": row["text"],
                "date": row["published_at"],
            }
            for row in rows
        ]
        temp_path = PUBLIC_REVIEWS.with_suffix(".json.tmp")
        temp_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temp_path.replace(PUBLIC_REVIEWS)

        if not AUTO_PUBLISH:
            return

        _git(["add", "--", "reviews.json"])
        _git(
            [
                "commit",
                "--only",
                "-m",
                "Publish approved portfolio review",
                "--",
                "reviews.json",
            ]
        )
        _git(["push"], timeout=90)
