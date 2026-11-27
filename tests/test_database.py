from datetime import datetime
import gc
from pathlib import Path
import sqlite3
import tempfile
import unittest

import database as db


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_db_path = db.DB_PATH
        db.DB_PATH = Path(self._tmpdir.name) / "test_findit_nu.db"

        conn = db.get_connection()
        try:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT DEFAULT '',
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'student',
                    is_active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    item_type TEXT NOT NULL CHECK(item_type IN ('Lost', 'Found')),
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    location TEXT NOT NULL,
                    item_date TEXT NOT NULL,
                    image_path TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'Open',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                );

                CREATE TABLE IF NOT EXISTS claims (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id INTEGER NOT NULL,
                    claimant_id INTEGER NOT NULL,
                    message TEXT NOT NULL,
                    proof_details TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'Pending',
                    admin_note TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(item_id) REFERENCES items(id),
                    FOREIGN KEY(claimant_id) REFERENCES users(id)
                );

                CREATE TABLE IF NOT EXISTS admin_actions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    admin_id INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    target_type TEXT NOT NULL,
                    target_id INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(admin_id) REFERENCES users(id)
                );

                CREATE TABLE IF NOT EXISTS matches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lost_item_id INTEGER NOT NULL,
                    found_item_id INTEGER NOT NULL,
                    score REAL NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(lost_item_id, found_item_id),
                    FOREIGN KEY(lost_item_id) REFERENCES items(id),
                    FOREIGN KEY(found_item_id) REFERENCES items(id)
                );
            """)
            conn.commit()
        finally:
            conn.close()

    def tearDown(self):
        db.DB_PATH = self._orig_db_path
        gc.collect()
        self._tmpdir.cleanup()

    def test_tables_created(self):
        rows = db.query_all("SELECT name FROM sqlite_master WHERE type='table'")
        table_names = {row["name"] for row in rows}
        expected = {"users", "items", "claims", "admin_actions", "matches"}
        self.assertTrue(expected.issubset(table_names))

    def test_insert_and_fetch_records(self):
        now = datetime.now().isoformat(timespec="seconds")
        user_id = db.execute(
            """
            INSERT INTO users (username, full_name, email, password_hash, role, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("test_user", "Test User", "user@nu.edu.eg", "hash_value", "student", now),
        )
        self.assertGreater(user_id, 0)

        item_id = db.execute(
            """
            INSERT INTO items (user_id, item_type, title, description, category, location, item_date, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, "Lost", "Backpack", "Grey backpack", "Bags", "Library", "2026-11-27", now),
        )
        row = db.query_one("SELECT * FROM items WHERE id = ?", (item_id,))
        self.assertIsNotNone(row)
        self.assertEqual(row["title"], "Backpack")
        self.assertEqual(row["status"], "Open")

    def test_foreign_key_constraint(self):
        now = datetime.now().isoformat(timespec="seconds")
        with self.assertRaises(sqlite3.IntegrityError):
            db.execute(
                """
                INSERT INTO items (user_id, item_type, title, description, category, location, item_date, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (99999, "Found", "Keys", "Room keys", "Keys", "Gate", "2026-11-27", now),
            )


if __name__ == "__main__":
    unittest.main()