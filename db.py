"""
Database helper: one Oracle connection pool for the whole app and small
helper functions so the rest of the code never repeats cursor handling.
All SQL uses bind variables (:name) which prevents SQL injection.
"""
import oracledb
from flask import g, session

_pool = None


def init_app(app):
    """Create the connection pool once when the app starts."""
    global _pool
    wallet = {}
    if app.config["ORACLE_WALLET_DIR"]:
        wallet = {"config_dir": app.config["ORACLE_WALLET_DIR"],
                  "wallet_location": app.config["ORACLE_WALLET_DIR"],
                  "wallet_password": app.config["ORACLE_WALLET_PASSWORD"]}
    _pool = oracledb.create_pool(
        **wallet,
        user=app.config["ORACLE_USER"],
        password=app.config["ORACLE_PASSWORD"],
        dsn=app.config["ORACLE_DSN"],
        min=1, max=5, increment=1,
    )
    app.teardown_appcontext(close_connection)


def get_connection():
    """Borrow one connection per request (stored in flask.g)."""
    if "db_conn" not in g:
        conn = _pool.acquire()
        # Triggers read this value to record who made a change in AUDIT_LOG
        conn.client_identifier = session.get("email", "guest")
        g.db_conn = conn
    return g.db_conn


def close_connection(exc=None):
    conn = g.pop("db_conn", None)
    if conn is not None:
        if exc is not None:
            conn.rollback()
        _pool.release(conn)


def _rows_as_dicts(cursor):
    columns = [col[0].lower() for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def fetch_all(sql, params=None):
    with get_connection().cursor() as cur:
        cur.execute(sql, params or {})
        return _rows_as_dicts(cur)


def fetch_one(sql, params=None):
    rows = fetch_all(sql, params)
    return rows[0] if rows else None


def fetch_value(sql, params=None):
    with get_connection().cursor() as cur:
        cur.execute(sql, params or {})
        row = cur.fetchone()
        return row[0] if row else None


def execute(sql, params=None, commit=True):
    """INSERT / UPDATE / DELETE. Returns number of affected rows."""
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(sql, params or {})
        count = cur.rowcount
    if commit:
        conn.commit()
    return count


def call_procedure(name, args, commit=True):
    """Call a PL/SQL stored procedure. Returns the (possibly OUT) args."""
    conn = get_connection()
    with conn.cursor() as cur:
        result = cur.callproc(name, args)
    if commit:
        conn.commit()
    return result


def call_function(name, return_type, args):
    """Call a PL/SQL function and return its value."""
    with get_connection().cursor() as cur:
        return cur.callfunc(name, return_type, args)


def call_procedure_out_id(name, args, commit=True):
    """Call a procedure whose LAST parameter is an OUT NUMBER (e.g. new id)."""
    conn = get_connection()
    with conn.cursor() as cur:
        out_id = cur.var(oracledb.NUMBER)
        cur.callproc(name, list(args) + [out_id])
        new_id = int(out_id.getvalue())
    if commit:
        conn.commit()
    return new_id


def oracle_message(error):
    """Turn 'ORA-20011: Slot already booked\\nORA-06512...' into a clean message."""
    err, = error.args
    code = getattr(err, "code", 0)
    first_line = str(getattr(err, "message", error)).splitlines()[0]
    if 20000 <= code <= 20999:                       # our RAISE_APPLICATION_ERROR
        return first_line.split(": ", 1)[-1]
    if code == 1:                                    # unique constraint
        return "This record already exists."
    if code == 2292:                                 # child record found
        return "This record is in use and cannot be deleted."
    if code == 2290:                                 # check constraint
        return "Some values are not allowed. Please check the form."
    return "Database error. Please try again."
