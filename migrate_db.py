"""
migrate_db.py — Migration email → username + hash des IPs existantes.
Utilisation : python migrate_db.py [--db chemin/vers/database.db]
"""
import argparse
import hashlib
import hmac
import os
import sqlite3
import sys
from pathlib import Path

IP_HMAC_KEY = (os.environ.get("IP_HMAC_KEY") or "ip-hmac-secret-key-changez-moi").encode()

def hash_ip(ip: str) -> str:
    if not ip or len(ip) == 64:  # déjà haché (hex sha256 = 64 chars)
        return ip
    return hmac.new(IP_HMAC_KEY, ip.encode(), hashlib.sha256).hexdigest()

def migrate(db_path: str) -> None:
    path = Path(db_path)
    if not path.exists():
        print(f"[ERREUR] Introuvable : {db_path}"); sys.exit(1)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur  = conn.cursor()

    # --- Migration 1 : email → username ---
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    if cur.fetchone():
        cur.execute("PRAGMA table_info(users)")
        cols = {row["name"] for row in cur.fetchall()}

        if "username" not in cols and "email" in cols:
            print("[INFO] Migration email → username ...")
            cur.executescript("""
                BEGIN;
                CREATE TABLE users_new (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    username      TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL
                );
                INSERT INTO users_new (id, username, password_hash)
                SELECT id, email, password_hash FROM users;
                DROP TABLE users;
                ALTER TABLE users_new RENAME TO users;
                COMMIT;
            """)
            print("[OK] Migration email → username terminée.")
        else:
            print("[INFO] Table users OK.")
    else:
        print("[INFO] Table 'users' absente. Rien à faire.")

    # --- Migration 2 : hash des IPs en clair dans calculs ---
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='calculs'")
    if cur.fetchone():
        cur.execute("PRAGMA table_info(calculs)")
        cols = {row["name"] for row in cur.fetchall()}
        if "user_ip" in cols:
            print("[INFO] Hachage des IPs existantes ...")
            cur.execute("SELECT id, user_ip FROM calculs WHERE user_ip IS NOT NULL")
            rows = cur.fetchall()
            updated = 0
            for row in rows:
                hashed = hash_ip(row["user_ip"])
                if hashed != row["user_ip"]:
                    cur.execute("UPDATE calculs SET user_ip = ? WHERE id = ?", (hashed, row["id"]))
                    updated += 1
            conn.commit()
            print(f"[OK] {updated} IP(s) hachée(s).")

    conn.close()
    print("[OK] Migration terminée.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="database.db")
    migrate(parser.parse_args().db)