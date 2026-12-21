import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv(Path(__file__).with_name(".env"))

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL or not DATABASE_URL.strip():
    raise RuntimeError(
        "DATABASE_URL is missing or empty. Set it in backend/.env"
    )


def get_conn() -> psycopg.Connection:
    """Open a new Psycopg 3 connection returning dict rows. Use with `with get_conn() as conn:`."""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)
