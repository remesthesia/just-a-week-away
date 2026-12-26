import sqlite3

db = sqlite3.connect(".db")
db.execute("CREATE TABLE IF NOT EXISTS configs (guild_id INTEGER PRIMARY KEY, announcement_channel_id INTEGER NOT NULL, timezone_name TEXT NOT NULL)")
db.commit()

def set_config(guild_id: int, announcement_channel_id: int | None, timezone_name: str | None) -> None:
    with db:
        db.execute(
            """
            INSERT INTO configs (guild_id, announcement_channel_id, timezone_name)
            VALUES (?, ?, ?) ON CONFLICT(guild_id) DO
            UPDATE SET
                announcement_channel_id = COALESCE (excluded.announcement_channel_id,
                announcement_channel_id),
                timezone_name = COALESCE (excluded.timezone_name, timezone_name)
            """,
            (guild_id, announcement_channel_id, timezone_name),
        )

def get_config(guild_id: int) -> tuple[int | None, str | None]:
    cursor = db.cursor()
    cursor.execute("SELECT * FROM configs WHERE guild_id = ?", (guild_id,))

    row = cursor.fetchone()

    announcement_channel_id: int | None = row[1] if row else None
    timezone_name: str | None = row[2] if row else None

    return announcement_channel_id, timezone_name
