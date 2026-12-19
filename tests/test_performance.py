import time
import pytest
from DB import get_db_connection


@pytest.fixture(autouse=True)
def need_database():
    try:
        get_db_connection().close()
    except Exception:
        pytest.skip("No database connection")      

def measure(client, url):
    start = time.perf_counter()
    response = client.get(url)
    elapsed = time.perf_counter() - start
    return response.status_code, elapsed


def test_search_under_3_seconds(student_client):
    for _ in range(10):                             
        status, seconds = measure(student_client, "/courses?keyword=data")
        assert status == 200
        assert seconds < 3


def test_timetable_under_3_seconds(student_client):
    for _ in range(10):
        status, seconds = measure(student_client, "/schedule")
        assert status == 200
        assert seconds < 3