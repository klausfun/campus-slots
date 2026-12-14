# Campus Slots

Бронирование учебных помещений и проектора. Исходный MVP, сгенерированный с помощью ИИ по [ТЗ](SPEC.md).

Python 3.12. Установите зависимости командой `python -m pip install -r requirements.txt`, затем выполните `python -m flask --app app run`. Расписание откроется на http://127.0.0.1:5000. Тесты запускаются командой `python -m pytest`.

GET /api/bookings?day=2026-12-17 возвращает список. POST /api/bookings принимает JSON, например

```json
{"day":"2026-12-17","room":"А-101","start":"09:00","end":"10:00","title":"Алгоритмы"}
```
