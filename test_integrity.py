from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from app import app
from test_app import SLOT, URL


@pytest.mark.parametrize(
    "body", [None, [], 1, {}, dict(SLOT, title=7), dict(SLOT, start="09:15")]
)
def test_bad_request(client, body):
    result = client.post(URL, json=body)
    assert result.status_code == 400 and result.json["error"]
    assert client.get(URL, query_string={"day": SLOT["day"]}).json == []


def test_day_required(client):
    assert client.get(URL).status_code == 400


def test_concurrent_writers(client):
    workers = 8
    start = Barrier(workers)

    def submit(_):
        with app.test_client() as session:
            start.wait(timeout=10)
            return session.post(URL, json=SLOT).status_code

    with ThreadPoolExecutor(workers) as pool:
        codes = list(pool.map(submit, range(workers)))
    assert sorted(codes) == [201] + [409] * (workers - 1)
    rows = client.get(URL, query_string={"day": SLOT["day"]}).json
    assert len(rows) == 1
