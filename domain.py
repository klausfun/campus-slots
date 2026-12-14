from dataclasses import dataclass
from datetime import date
from re import fullmatch

ROOMS = {"А-101": "Аудитория", "Б-204": "Лаборатория", "P-01": "Проектор"}
TIMES = tuple(f"{n // 2:02}:{n % 2 * 30:02}" for n in range(16, 41))


class InvalidBooking(ValueError):
    pass


class Conflict(Exception):
    pass


def parse_day(value: object) -> str:
    if isinstance(value, str) and fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError:
            pass
    raise InvalidBooking("Укажите дату в формате ГГГГ-ММ-ДД")


def parse_time_range(start: str, end: str) -> tuple[str, str]:
    if start not in TIMES or end not in TIMES:
        raise InvalidBooking("Выберите время с 08:00 до 20:00 с шагом 30 минут")
    if start >= end:
        raise InvalidBooking("Окончание должно быть позже начала")
    return start, end


def parse_title(title: str) -> str:
    title = title.strip()
    if not 1 <= len(title) <= 80:
        raise InvalidBooking("Тема занятия должна содержать от 1 до 80 символов")
    return title


@dataclass(frozen=True)
class Booking:
    day: str
    room: str
    start: str
    end: str
    title: str


def parse_booking(data: object) -> Booking:
    if not isinstance(data, dict):
        raise InvalidBooking("Ожидается объект JSON")
    fields = ("day", "room", "start", "end", "title")
    if not all(isinstance(data.get(key), str) for key in fields):
        raise InvalidBooking("Заполните все поля строками")
    if data["room"] not in ROOMS:
        raise InvalidBooking("Выберите ресурс из списка")
    start, end = parse_time_range(data["start"], data["end"])
    return Booking(
        parse_day(data["day"]), data["room"], start, end, parse_title(data["title"])
    )
