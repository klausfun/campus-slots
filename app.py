import os
import sqlite3

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["DATABASE"] = os.getenv("DATABASE", "schedule.db")
ROOMS = ["А-101", "Б-204", "P-01"]


@app.get("/")
def index():
    return render_template("index.html", rooms=ROOMS)


@app.route("/api/bookings", methods=["GET", "POST"])
def bookings():
    db = sqlite3.connect(app.config["DATABASE"])
    db.row_factory = sqlite3.Row
    db.execute(
        "CREATE TABLE IF NOT EXISTS bookings (id INTEGER PRIMARY KEY, "
        "day TEXT, room TEXT, start TEXT, end TEXT, title TEXT)"
    )
    if request.method == "GET":
        rows = db.execute(
            "SELECT * FROM bookings WHERE day=? ORDER BY start", (request.args["day"],)
        )
        return jsonify([dict(row) for row in rows])

    data = request.get_json()
    day = data.get("day")
    room = data.get("room")
    start = data.get("start")
    end = data.get("end")
    title = data.get("title", "").strip()
    if not day or room not in ROOMS or not title:
        return jsonify(error="Заполните дату, ресурс и тему"), 400
    if not start or not end or start >= end:
        return jsonify(error="Проверьте начало и конец"), 400
    if start < "08:00" or end > "20:00":
        return jsonify(error="Кампус открыт с 08:00 до 20:00"), 400

    rows = db.execute("SELECT * FROM bookings WHERE day=? AND room=?", (day, room))
    for row in rows.fetchall():
        if row["start"] < end and start < row["end"]:
            return jsonify(error="Это время уже занято"), 409

    cursor = db.execute(
        "INSERT INTO bookings (day,room,start,end,title) VALUES (?,?,?,?,?)",
        (day, room, start, end, title),
    )
    db.commit()
    return jsonify(id=cursor.lastrowid), 201
