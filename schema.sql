-- Run this once against your Render Postgres database to set up tables.
-- (bot.py and weekly_poll.py also run this automatically on startup, so
-- this file is mostly useful if you ever need to reset/recreate the DB.)

CREATE TABLE IF NOT EXISTS polls (
    poll_id     TEXT PRIMARY KEY,
    week_start  DATE NOT NULL,
    options     JSONB NOT NULL   -- ordered list of class ids, matches poll option order
);

CREATE TABLE IF NOT EXISTS attendance (
    week_start  DATE NOT NULL,
    class_id    TEXT NOT NULL,
    attending   BOOLEAN NOT NULL,
    PRIMARY KEY (week_start, class_id)
);
