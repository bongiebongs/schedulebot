import os
import json
import psycopg2
from psycopg2.extras import RealDictCursor

DATABASE_URL = os.environ["DATABASE_URL"]


def get_conn():
    # Render Postgres requires sslmode=require for external/managed connections
    return psycopg2.connect(DATABASE_URL, sslmode="require", cursor_factory=RealDictCursor)


def init_db():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS polls (
                poll_id     TEXT PRIMARY KEY,
                week_start  DATE NOT NULL,
                options     JSONB NOT NULL
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                week_start  DATE NOT NULL,
                class_id    TEXT NOT NULL,
                attending   BOOLEAN NOT NULL,
                PRIMARY KEY (week_start, class_id)
            );
        """)
        conn.commit()


def save_poll(poll_id: str, week_start, class_ids: list[str]):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO polls (poll_id, week_start, options) VALUES (%s, %s, %s) "
            "ON CONFLICT (poll_id) DO UPDATE SET week_start = EXCLUDED.week_start, options = EXCLUDED.options",
            (poll_id, week_start, json.dumps(class_ids)),
        )
        conn.commit()


def get_poll(poll_id: str):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT poll_id, week_start, options FROM polls WHERE poll_id = %s", (poll_id,))
        row = cur.fetchone()
        if row:
            row["options"] = json.loads(row["options"]) if isinstance(row["options"], str) else row["options"]
        return row


def set_attendance(week_start, class_id: str, attending: bool):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO attendance (week_start, class_id, attending) VALUES (%s, %s, %s) "
            "ON CONFLICT (week_start, class_id) DO UPDATE SET attending = EXCLUDED.attending",
            (week_start, class_id, attending),
        )
        conn.commit()


def get_attendance_for_week(week_start):
    """Returns {class_id: attending_bool} for every class that has been answered for that week."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT class_id, attending FROM attendance WHERE week_start = %s", (week_start,))
        return {r["class_id"]: r["attending"] for r in cur.fetchall()}
