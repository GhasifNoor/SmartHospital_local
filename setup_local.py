"""One-time setup of Oracle on your own computer:  python setup_local.py"""
import getpass
import glob

import oracledb

from setup_database import statements

password = getpass.getpass("SYSTEM password (typing stays hidden): ")

# Oracle Database Free uses FREEPDB1, Oracle 19c usually uses orclpdb
for dsn in ("localhost:1521/FREEPDB1", "localhost:1521/orclpdb"):
    try:
        admin = oracledb.connect(user="system", password=password, dsn=dsn)
        break
    except oracledb.DatabaseError as e:
        print(f"Could not connect to {dsn}: {e}")
else:
    raise SystemExit("No connection. Send a screenshot of this window.")

with admin, admin.cursor() as cur:
    cur.execute("SELECT COUNT(*) FROM all_users WHERE username = 'HMS'")
    if cur.fetchone()[0] == 0:
        for sql in statements("database/00_create_schema_user.sql"):
            cur.execute(sql)

with oracledb.connect(user="hms", password="hms123", dsn=dsn) as conn, conn.cursor() as cur:
    cur.execute("SELECT COUNT(*) FROM user_tables WHERE table_name = 'USERS'")
    if cur.fetchone()[0]:
        print("Tables already exist, so nothing was changed.")
    else:
        for path in sorted(glob.glob("database/0[1-8]*.sql")):
            print("Running", path)
            for sql in statements(path):
                cur.execute(sql)
        conn.commit()
        cur.execute("SELECT name, line, text FROM user_errors")
        errors = cur.fetchall()
        print("PROBLEMS:" if errors else "Database is ready.", errors or "")

# tells app.py where the database is
with open(".env", "a") as f:
    f.write(f"\nORACLE_DSN={dsn}\n")
print("Now run: python app.py")
