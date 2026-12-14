import pytest

from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "DATABASE", str(tmp_path / "test.db"))
    return app.test_client()


SLOT = dict(
    day="2026-12-17", room="А-101", start="09:00", end="10:00", title="Практика"
)
URL = "/api/bookings"


def test_save_and_list(client):
    result = client.post(URL, json=SLOT)
    assert result.status_code == 201
    assert client.get(URL, query_string={"day": SLOT["day"]}).json == [
        dict(SLOT, id=result.json["id"])
    ]


def test_conflict(client):
    client.post(URL, json=SLOT)
    assert client.post(URL, json=SLOT).status_code == 409


def test_adjacent(client):
    client.post(URL, json=SLOT)
    next_slot = dict(SLOT, start="10:00", end="11:00")
    assert client.post(URL, json=next_slot).status_code == 201
