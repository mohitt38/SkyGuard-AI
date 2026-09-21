from datetime import timedelta

from app.schemas.enums import AnomalyType


def test_end_to_end_spike(client, normal_history) -> None:
    """Normal series then an injected-style spike is stored with explanation."""
    for row in normal_history:
        payload = {
            "station_id": "AWS_001",
            "timestamp": row.timestamp.isoformat(),
            "temperature_c": row.temperature_c,
            "pressure_hpa": row.pressure_hpa,
            "humidity_pct": row.humidity_pct,
        }
        response = client.post("/api/v1/observations", json=payload)
        assert response.status_code == 201, response.text

    spike = {
        "station_id": "AWS_001",
        "timestamp": (normal_history[-1].timestamp + timedelta(minutes=10)).isoformat(),
        "temperature_c": 55.0,
        "pressure_hpa": normal_history[-1].pressure_hpa,
        "humidity_pct": normal_history[-1].humidity_pct,
    }
    detected = client.post("/api/v1/observations", json=spike)
    assert detected.status_code == 201
    body = detected.json()
    assert body["anomaly"] is not None
    assert body["anomaly"]["anomaly_type"] == AnomalyType.SPIKE
    assert body["anomaly"]["confidence_score"] > 0
    assert "55" in body["anomaly"]["explanation"] or "Temperature" in body["anomaly"]["explanation"]
    assert body["observation"]["temperature_c"] == 55.0
    if body["anomaly"]["suggested_temperature"] is not None:
        assert body["anomaly"]["suggested_temperature"] != 55.0

    anomalies = client.get("/api/v1/anomalies", params={"station_id": "AWS_001"})
    assert anomalies.json()["total"] >= 1

    health = client.get("/api/v1/sensors/AWS_001/health")
    assert health.status_code == 200
    assert "health_score" in health.json()

    timeline = client.get("/api/v1/sensors/AWS_001/timeline")
    assert timeline.status_code == 200
    assert any(point["is_anomaly"] for point in timeline.json()["points"])


def test_ingest_preserves_raw(client) -> None:
    response = client.post(
        "/api/v1/observations",
        json={
            "station_id": "AWS_001",
            "timestamp": "2026-03-01T00:00:00+00:00",
            "temperature_c": 12.3,
            "pressure_hpa": 1012.0,
            "humidity_pct": 70.0,
        },
    )
    assert response.status_code == 201
    assert response.json()["observation"]["temperature_c"] == 12.3
