import pytest

from test_app import SLOT, URL


@pytest.mark.parametrize(
    "start,end,status",
    [
        ("08:00", "09:00", 201),
        ("10:00", "20:00", 201),
        ("08:30", "09:30", 409),
        ("09:30", "10:30", 409),
        ("09:00", "09:30", 409),
        ("08:00", "20:00", 409),
        ("07:30", "08:30", 400),
        ("19:30", "20:30", 400),
        ("18:00", "18:00", 400),
        ("18:00", "17:30", 400),
    ],
)
def test_boundaries(client, start, end, status):
    client.post(URL, json=SLOT)
    response = client.post(URL, json=dict(SLOT, start=start, end=end))
    assert response.status_code == status
    rows = client.get(URL, query_string={"day": SLOT["day"]}).json
    assert len(rows) == (2 if status == 201 else 1)
    assert [r["start"] for r in rows] == sorted(r["start"] for r in rows)


@pytest.mark.parametrize("update", [{"day": "2026-12-18"}, {"room": "P-01"}])
def test_independent(client, update):
    client.post(URL, json=SLOT)
    assert client.post(URL, json=SLOT | update).status_code == 201


@pytest.mark.parametrize("update", [{"title": "   "}, {"room": "А-999"}, {"start": ""}])
def test_required_fields(client, update):
    assert client.post(URL, json=SLOT | update).status_code == 400


def test_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "А-101" in response.get_data(as_text=True)
