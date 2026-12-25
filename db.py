import sqlite3
from zoneinfo import available_timezones

VALID_TIMEZONES = sorted(available_timezones())

db = sqlite3.connect(".db")
db.execute("CREATE TABLE IF NOT EXISTS announcement_channels (guild_id INTEGER PRIMARY KEY, channel_id INTEGER)")
db.execute("CREATE TABLE IF NOT EXISTS events (guild_id INTEGER PRIMARY KEY, event_id INTEGER)")
db.execute("CREATE TABLE IF NOT EXISTS timezones (guild_id INTEGER PRIMARY KEY, timezone TEXT)")

def get_announcement_channel(guild_id: int) -> int | None:
    with db:
        cursor = db.cursor()
        cursor.execute("SELECT channel_id FROM announcement_channels WHERE guild_id = ?", (guild_id,))

        return cursor.fetchone()[0]

def set_announcement_channel(guild_id: int, channel_id: int):
    with db:
        db.execute("INSERT OR REPLACE INTO announcement_channels VALUES (?, ?)", (guild_id, channel_id))


def get_timezone(guild_id: int) -> int | None:
    with db:
        cursor = db.cursor()
        cursor.execute("SELECT timezone FROM timezones WHERE guild_id = ?", (guild_id,))

        return cursor.fetchone()[0]

def set_timezone(guild_id: int, timezone: str):
    if timezone not in VALID_TIMEZONES:
        print(f"{guild_id} tried to insert invalid timezone of {timezone} somehow.")
        return

    with db:
        db.execute("INSERT OR REPLACE INTO timezones VALUES (?, ?)", (guild_id, timezone))

