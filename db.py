import sqlite3
from zoneinfo import available_timezones

VALID_TIMEZONES = sorted(available_timezones())

db = sqlite3.connect(".db")
db.execute("CREATE TABLE IF NOT EXISTS announcement_channels (guild_id INTEGER PRIMARY KEY, channel_id INTEGER)")
db.execute(
    "CREATE TABLE IF NOT EXISTS announcements (guild_id INTEGER PRIMARY KEY, channel_id INTEGER, message_id INTEGER)"
)
db.execute("CREATE TABLE IF NOT EXISTS events (guild_id INTEGER PRIMARY KEY, event_id INTEGER)")
db.execute("CREATE TABLE IF NOT EXISTS timezones (guild_id INTEGER PRIMARY KEY, timezone TEXT)")
db.execute("""CREATE TABLE IF NOT EXISTS participants (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            message_id INTEGER NOT NULL,
            response TEXT,
            PRIMARY KEY (guild_id, user_id)
    )"""
)

def get_participant(guild_id: int, user_id: int) -> tuple[int, str] | None:
    with db:
        cursor = db.cursor()
        cursor.execute("SELECT message_id, response FROM participants where guild_id = ? AND user_id = ?",  (guild_id, user_id))

        row = cursor.fetchone()
        return (row[0], row[1]) if row is not None else None

def set_participant_message(guild_id: int, user_id: int, message_id) -> tuple[int, str] | None:
    with db:
        db.execute(
            "INSERT OR REPLACE INTO participants VALUES (?, ?, ?, ?)",
            (guild_id, user_id, message_id, None)
        )


def get_announcement_channel(guild_id: int) -> int | None:
    with db:
        cursor = db.cursor()
        cursor.execute("SELECT channel_id FROM announcement_channels WHERE guild_id = ?", (guild_id,))

        row = cursor.fetchone()
        return row[0] if row is not None else None

def set_announcement_channel(guild_id: int, channel_id: int):
    with db:
        db.execute("INSERT OR REPLACE INTO announcement_channels VALUES (?, ?)", (guild_id, channel_id))

def get_announcement(guild_id: int) -> tuple[int | None, int] | None:
    with db:
        cursor = db.cursor()
        cursor.execute("SELECT message_id FROM announcements WHERE guild_id = ?", (guild_id,))

        row = cursor.fetchone()
        return get_announcement_channel(guild_id), row[0] if row is not None else None

def set_announcement(guild_id: int, channel_id: int, message_id: int):
    with db:
        db.execute("INSERT OR REPLACE INTO announcements VALUES (?, ?, ?)", (guild_id, channel_id, message_id))

def get_event(guild_id: int) -> int | None:
    with db:
        cursor = db.cursor()
        cursor.execute("SELECT event_id FROM events WHERE guild_id = ?", (guild_id,))

        row = cursor.fetchone()
        return row[0] if row is not None else None

def set_event(guild_id: int, event_id: int):
    with db:
        db.execute("INSERT OR REPLACE INTO events VALUES (?, ?)", (guild_id, event_id))


def get_timezone(guild_id: int) -> int | None:
    with db:
        cursor = db.cursor()
        cursor.execute("SELECT timezone FROM timezones WHERE guild_id = ?", (guild_id,))

        row = cursor.fetchone()
        return row[0] if row is not None else None

def set_timezone(guild_id: int, timezone: str):
    if timezone not in VALID_TIMEZONES:
        print(f"{guild_id} tried to insert invalid timezone of {timezone} somehow.")
        return

    with db:
        db.execute("INSERT OR REPLACE INTO timezones VALUES (?, ?)", (guild_id, timezone))

