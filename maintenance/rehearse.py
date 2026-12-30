#!/usr/bin/env python3
"""Rehearse the WikiForum activity migration on a private SQLite backup."""
import argparse
from pathlib import Path
import re
import sqlite3
import tempfile


def rehearse(source, prefix):
    if not re.fullmatch(r"[A-Za-z0-9_]*", prefix):
        raise ValueError("Use the database's alphanumeric table prefix")
    sql = Path(__file__).resolve().parents[1] / "sql" / "activity.sql"
    with tempfile.TemporaryDirectory() as private:
        # Open the supplied snapshot for reading only. All DDL targets the copy.
        db = sqlite3.connect(Path(private) / "rehearsal.sqlite")
        original = sqlite3.connect(source.resolve(strict=True).as_uri() + "?mode=ro", uri=True)
        try:
            original.backup(db)
            db.execute("PRAGMA trusted_schema=OFF")
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            for suffix in ("category", "forums", "threads", "replies"):
                if prefix + "wikiforum_" + suffix not in tables:
                    raise ValueError(f"Missing {suffix} table; run the normal legacy updater on a copy first")
            replies = prefix + "wikiforum_replies"
            threads = prefix + "wikiforum_threads"
            orphan = db.execute(
                f"SELECT COUNT(*) FROM {replies} r LEFT JOIN {threads} t "
                "ON t.wft_thread=r.wfr_thread WHERE t.wft_thread IS NULL"
            ).fetchone()[0]
            if orphan:
                raise ValueError(f"{orphan} replies no longer have a parent thread")
            table = prefix + "wikiforum_activity"
            if table not in tables:
                script = sql.read_text().replace("/*_*/", prefix).replace("/*i*/", prefix)
                db.executescript(script)
                print("Activity table and indexes created on the disposable copy.")
            else:
                print("Activity table already exists.")
            db.execute(f"SELECT wfa_revision, wfa_user, wfa_parent FROM {table} LIMIT 0")
            sample = db.execute(
                f"SELECT wfr_thread,wfr_reply_id FROM {replies} ORDER BY wfr_reply_id DESC LIMIT 1"
            ).fetchone()
            if sample:
                print(f"Compare this link on the test wiki: Special:WikiForum?thread={int(sample[0])}&findreply={int(sample[1])}")
            print("Check permissions, extension registration and the sample link in My forum activity.")
        finally:
            original.close()
            db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--prefix", default="")
    args = parser.parse_args()
    rehearse(args.snapshot, args.prefix)
