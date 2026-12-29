"""One-time setup of the Oracle Cloud database:  python setup_database.py"""
import glob
import os
import re

import oracledb
from werkzeug.security import generate_password_hash

from config import Config

PLSQL = re.compile(r"^(CREATE\s+(OR\s+REPLACE\s+)?(PROCEDURE|FUNCTION|TRIGGER|PACKAGE)|BEGIN|DECLARE)\b", re.I)


def statements(path):
    """Split a .sql file into statements. PL/SQL blocks end with a '/' line."""
    block = []
    for line in open(path, encoding="utf-8"):
        text = line.strip()
        if not block and (not text or text.startswith("--")):
            continue
        plsql = bool(PLSQL.match(block[0] if block else text))
        if plsql and text == "/":
            yield "".join(block)
            block = []
            continue
        block.append(line.lstrip() if not block else line)
        code = text.split("--")[0].rstrip()
        if not plsql and code.endswith(";"):
            sql = "".join(block).rstrip()
            yield sql[:sql.rfind(";")]
            block = []


def connect(user, password):
    wallet = {}
    if Config.ORACLE_WALLET_DIR:
        wallet = {"config_dir": Config.ORACLE_WALLET_DIR,
                  "wallet_location": Config.ORACLE_WALLET_DIR,
                  "wallet_password": Config.ORACLE_WALLET_PASSWORD}
    return oracledb.connect(user=user, password=password, dsn=Config.ORACLE_DSN, **wallet)


def main():
    user, password = Config.ORACLE_USER, Config.ORACLE_PASSWORD
    site_admin = os.environ.get("HMS_ADMIN_PASSWORD")
    if not site_admin:
        raise SystemExit("Set HMS_ADMIN_PASSWORD in .env first.")

    with connect("ADMIN", os.environ["ORACLE_ADMIN_PASSWORD"]) as conn, conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM all_users WHERE username = UPPER(:u)", u=user)
        if cur.fetchone()[0] == 0:
            cur.execute(f'CREATE USER {user} IDENTIFIED BY "{password}" QUOTA UNLIMITED ON data')
            cur.execute(f"GRANT CREATE SESSION, CREATE TABLE, CREATE VIEW, CREATE SEQUENCE, "
                        f"CREATE PROCEDURE, CREATE TRIGGER TO {user}")

    with connect(user, password) as conn, conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM user_tables WHERE table_name = 'USERS'")
        if cur.fetchone()[0]:
            raise SystemExit("Tables already exist, so nothing was changed.")
        for path in sorted(glob.glob("database/0[1-8]*.sql")):
            print("Running", path)
            for sql in statements(path):
                cur.execute(sql)
        cur.execute("UPDATE users SET password_hash = :h WHERE email = 'admin@hms.com'",
                    h=generate_password_hash(site_admin))
        conn.commit()
        cur.execute("SELECT name, line, text FROM user_errors")
        errors = cur.fetchall()
        print("PROBLEMS:" if errors else "Database is ready.", errors or "")


if __name__ == "__main__":
    main()
