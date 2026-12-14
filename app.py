import os
from functools import lru_cache

from flask import Flask, jsonify, render_template, request

import storage
from domain import ROOMS, TIMES, Conflict, InvalidBooking, parse_booking, parse_day

app = Flask(__name__)
app.config["DATABASE"] = os.getenv("DATABASE", "schedule.db")


@lru_cache(maxsize=32)
def database(path: str) -> str:
    storage.initialize(path)
    return path


@app.get("/")
def index():
    return render_template("index.html", rooms=ROOMS, times=TIMES)


@app.errorhandler(InvalidBooking)
def invalid(error):
    return jsonify(error=str(error)), 400


@app.errorhandler(Conflict)
def conflict(error):
    return jsonify(error="Это время уже занято"), 409


@app.get("/api/bookings")
def list_bookings():
    day = parse_day(request.args.get("day"))
    return jsonify(storage.schedule(database(app.config["DATABASE"]), day))


@app.post("/api/bookings")
def create_booking():
    booking = parse_booking(request.get_json(silent=True))
    key = storage.reserve(database(app.config["DATABASE"]), booking)
    return jsonify(id=key), 201
