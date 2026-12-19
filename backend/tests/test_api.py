def test_health(client) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "skyguard-ai"


def test_post_observation_and_list(client) -> None:
    payload = {
        "station_id": "AWS_001",
        "timestamp": "2026-01-01T10:00:00+00:00",
        "temperature_c": 25.4,
        "pressure_hpa": 1012.3,
        "humidity_pct": 71.0,
    }
    created = client.post("/api/v1/observations", json=payload)
    assert created.status_code == 201
    body = created.json()
    assert body["observation"]["station_id"] == "AWS_001"
    listed = client.get("/api/v1/observations", params={"station_id": "AWS_001"})
    assert listed.status_code == 200
    assert listed.json()["total"] == 1


def test_duplicate_observation(client) -> None:
    payload = {
        "station_id": "AWS_001",
        "timestamp": "2026-01-01T11:00:00+00:00",
        "temperature_c": 25.0,
        "pressure_hpa": 1012.0,
        "humidity_pct": 70.0,
    }
    assert client.post("/api/v1/observations", json=payload).status_code == 201
    dup = client.post("/api/v1/observations", json=payload)
    assert dup.status_code == 409


def test_invalid_payload(client) -> None:
    response = client.post("/api/v1/observations", json={"station_id": "AWS_001"})
    assert response.status_code == 422


def test_model_info_without_artifact(client, monkeypatch) -> None:
    from app.api.routes import model as model_route

    monkeypatch.setattr(model_route, "load_model", lambda: None)
    response = client.get("/api/v1/model/info")
    assert response.status_code == 200
    assert response.json()["loaded"] is False


def test_evaluation_missing(client, monkeypatch) -> None:
    from app.api.routes import evaluation as evaluation_route

    monkeypatch.setattr(evaluation_route, "load_latest_evaluation", lambda: None)
    response = client.get("/api/v1/evaluation/summary")
    assert response.status_code == 404
    assert "evaluate.py" in response.json()["detail"]


def test_demo_response_contains_recoverable_station_history(client) -> None:
    result = client.post("/api/v1/weather/demo-fault")
    assert result.status_code == 201
    data = result.json()
    assert len(data["recent_observations"]) == 9
    assert data["recent_observations"][0] == data["observation"]
    assert data["anomaly"] in data["recent_anomalies"]
    assert client.get("/api/v1/sensors/UNKNOWN/health?optional=true").json() is None
    assert client.get("/api/v1/sensors/UNKNOWN/health").status_code == 404
