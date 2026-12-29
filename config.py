import os

from dotenv import load_dotenv

load_dotenv()  # reads .env on your computer; Render uses its own settings


class Config:
    """App settings. Values can be overridden with environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key")

    # Oracle 19c connection (python-oracledb thin mode, no Instant Client needed)
    ORACLE_USER = os.environ.get("ORACLE_USER", "hms")
    ORACLE_PASSWORD = os.environ.get("ORACLE_PASSWORD", "hms123")
    # host:port/service_name  -> default PDB service of a local 19c install
    ORACLE_DSN = os.environ.get("ORACLE_DSN", "localhost:1521/orclpdb")

    # Wallet folder and password (needed for Oracle Cloud)
    ORACLE_WALLET_DIR = os.environ.get("ORACLE_WALLET_DIR")
    ORACLE_WALLET_PASSWORD = os.environ.get("ORACLE_WALLET_PASSWORD")

    BOOKING_DAYS_AHEAD = 30      # same limit as trigger trg_appointments_bi
    SLOT_MINUTES = 30            # length of one appointment slot
