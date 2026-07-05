"""
Migration script to add persistent tutorial onboarding tracking.

Usage:
    python migrate_tutorial_onboarding.py
"""
import os
import sqlite3


def _find_db_path():
    """Find placement.db in common project locations."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(current_dir, 'instance', 'placement.db'),
        os.path.join(os.path.dirname(current_dir), 'instance', 'placement.db'),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return candidates[0]


def main():
    db_path = _find_db_path()
    if not os.path.exists(db_path):
        print(f"[ERROR] Database not found at {db_path}. Run the app once to create it.")
        raise SystemExit(1)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(user)")
    columns = {row[1] for row in cursor.fetchall()}

    if 'tutorial_seen_at' in columns:
        print("[OK] tutorial_seen_at already exists. Nothing to migrate.")
        conn.close()
        raise SystemExit(0)

    cursor.execute("ALTER TABLE user ADD COLUMN tutorial_seen_at DATETIME")
    cursor.execute("CREATE INDEX IF NOT EXISTS ix_user_tutorial_seen_at ON user (tutorial_seen_at)")
    conn.commit()
    conn.close()
    print(f"[OK] Migration completed on {db_path}: added user.tutorial_seen_at")


if __name__ == '__main__':
    main()
