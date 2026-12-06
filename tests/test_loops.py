import pytest

from app import app, HISTORY


@pytest.fixture
def client():
    HISTORY.clear()
    return app.test_client()


def run(client, demo, params=None):
    return client.post(f"/api/run/{demo}", json=params or {})


def test_range_defaults(client):
    data = run(client, "range").get_json()
    assert [s["vars"]["i"] for s in data["steps"]] == list(range(10))
    assert data["after"] == {"i": 9}


def test_range_negative_step(client):
    data = run(client, "range", {"start": 5, "stop": 0, "step": -2}).get_json()
    assert [s["vars"]["i"] for s in data["steps"]] == [5, 3, 1]


def test_range_empty_loop_leaves_variable_unassigned(client):
    data = run(client, "range", {"start": 5, "stop": 5}).get_json()
    assert data["steps"] == []
    assert data["after"]["i"] == "never assigned"


def test_step_zero_is_rejected(client):
    res = run(client, "range", {"step": 0})
    assert res.status_code == 400


def test_too_many_iterations_rejected(client):
    assert run(client, "range", {"start": 0, "stop": 1000}).status_code == 400


def test_closure_gotcha(client):
    data = run(client, "closures", {"n": 4}).get_json()
    assert {s["vars"]["broken()"] for s in data["steps"]} == {3}
    assert [s["vars"]["fixed()"] for s in data["steps"]] == [0, 1, 2, 3]


def test_for_else_found_and_not_found(client):
    found = run(client, "for_else", {"target": "16"}).get_json()
    assert found["after"]["result"] == "found at index 3"
    missing = run(client, "for_else", {"target": "99"}).get_json()
    assert missing["after"]["result"].startswith("not found")


def test_break_and_continue(client):
    data = run(client, "break_continue", {"limit": 12, "skip_multiple_of": 3, "stop_at": 10}).get_json()
    statuses = {s["vars"]["n"]: s["status"] for s in data["steps"]}
    assert statuses[3] == "skip" and statuses[10] == "stop"
    assert 11 not in statuses


def test_zip_stops_at_shorter(client):
    data = run(client, "zip").get_json()
    assert len(data["steps"]) == 3
    assert data["after"]["left unpaired"] == 1


def test_nested_count(client):
    data = run(client, "nested", {"rows": 3, "cols": 4}).get_json()
    assert len(data["steps"]) == 12


def test_accumulator(client):
    data = run(client, "accumulator", {"n": 5}).get_json()
    assert data["after"] == {"total": 15, "product (n!)": 120}


def test_dict_bad_pair(client):
    assert run(client, "dict", {"pairs": "apple-3"}).status_code == 400


def test_unknown_demo_and_history(client):
    assert run(client, "nope").status_code == 404
    run(client, "range")
    assert client.get("/api/history").get_json()[0]["demo"] == "range()"
