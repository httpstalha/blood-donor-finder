from fastapi.testclient import TestClient

from blooddonor.api import app
from blooddonor.cli import main

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_and_filter_donors():
    assert len(client.get("/donors").json()) >= 24
    bahawalpur = client.get("/donors", params={"city": "Bahawalpur"}).json()
    assert bahawalpur and all(d["city"] == "Bahawalpur" for d in bahawalpur)
    assert client.get("/donors", params={"blood_group": "X+"}).status_code == 422


def test_add_donor_and_eligibility():
    payload = {
        "donor_id": "API-1", "name": "Api Donor", "blood_group": "B+",
        "city": "Lahore", "age": 29, "weight_kg": 71,
    }
    created = client.post("/donors", json=payload)
    assert created.status_code == 201
    assert client.post("/donors", json=payload).status_code == 422
    eligibility = client.get("/donors/API-1/eligibility")
    assert eligibility.status_code == 200
    assert eligibility.json()["eligible"] is True
    assert client.get("/donors/NOPE/eligibility").status_code == 404


def test_match_endpoint():
    response = client.post(
        "/match",
        json={
            "request_id": "API-R1", "patient_blood_group": "O-",
            "city": "Bahawalpur", "units_needed": 1, "urgency": "critical",
        },
    )
    assert response.status_code == 200
    matches = response.json()["matches"]
    assert matches and all(m["blood_group"] == "O-" for m in matches)


def test_stats_endpoint():
    body = client.get("/stats").json()
    assert body["total_donors"] >= 24
    assert "by_group" in body


def test_cli_demo_and_stats(capsys):
    assert main(["demo"]) == 0
    assert "Shortfall" in capsys.readouterr().out
    assert main(["stats"]) == 0
    assert "total_donors" in capsys.readouterr().out


def test_cli_match(capsys):
    assert main(["match", "--group", "O-", "--city", "Bahawalpur"]) == 0
    assert "O-" in capsys.readouterr().out
