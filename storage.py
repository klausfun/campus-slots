import sqlite3
from contextlib import closing
from dataclasses import asdict

from domain import Booking, Conflict

SCHEMA = """
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    day TEXT NOT NULL,
    room TEXT NOT NULL,
    start TEXT NOT NULL,
    end TEXT NOT NULL,
    title TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS schedule_day ON bookings(day, start);
CREATE INDEX IF NOT EXISTS resource_day ON bookings(day, room, start);
"""


def initialize(path: str) -> None:
    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA)


def schedule(path: str, day: str) -> list[dict]:
    with closing(sqlite3.connect(path)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute(
            "SELECT id,day,room,start,end,title FROM bookings "
            "WHERE day=? ORDER BY start, id",
            (day,),
        )
        return [dict(row) for row in rows]


def reserve(path: str, booking: Booking) -> int:
    params = asdict(booking)
    with closing(sqlite3.connect(path)) as db, db:
        # Сначала получаем право записи, затем проверяем свободное время.
        db.execute("BEGIN IMMEDIATE")
        busy = db.execute(
            "SELECT 1 FROM bookings WHERE day=:day AND room=:room "
            "AND start < :end AND end > :start LIMIT 1",
            params,
        ).fetchone()
        if busy:
            raise Conflict
        result = db.execute(
            "INSERT INTO bookings(day,room,start,end,title) "
            "VALUES (:day,:room,:start,:end,:title)",
            params,
        )
        return result.lastrowid
