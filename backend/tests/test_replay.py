from app.core.config import resolve_path
from app.services.csv_io import write_observation_frame
from app.services.injection import inject_anomalies
from app.services.synthetic import generate_clean_frame


def test_replay_start_stop(client, tiny_csv, monkeypatch) -> None:
    from app.core.config import get_skyguard_config

    cfg = get_skyguard_config()
    monkeypatch.setattr(cfg.replay, "default_csv", str(tiny_csv))

    original = {"station_id": "LIVE_TEST", "timestamp": "2026-01-01T10:00:00Z", "temperature_c": 25}
    original_response = client.post("/api/v1/observations", json=original)
    assert original_response.status_code == 201
    started = client.post(
        "/api/v1/replay/start",
        json={"csv_path": str(tiny_csv), "interval_ms": 20, "reset_db": True},
    )
    assert started.status_code == 200
    body = started.json()
    assert body["mode"] == "Simulated Real-Time Stream"
    assert body["rows_queued"] == 4
    assert body["station_ids"][0].startswith("REPLAY_")
    saved = client.get("/api/v1/observations", params={"station_id": "LIVE_TEST"}).json()["items"]
    assert saved[0]["id"] == original_response.json()["observation"]["id"]
    assert saved[0]["is_anomaly"] is True

    busy = client.post("/api/v1/replay/start", json={"csv_path": str(tiny_csv), "interval_ms": 20})
    assert busy.status_code == 409

    stopped = client.post("/api/v1/replay/stop")
    assert stopped.status_code == 200
    assert stopped.json()["status"] in {"stopped", "idle"}


def test_generator_and_injector_are_seeded() -> None:
    a = generate_clean_frame(seed=7)
    b = generate_clean_frame(seed=7)
    assert a["temperature_c"].tolist() == b["temperature_c"].tolist()
    inj_a, lab_a = inject_anomalies(a, seed=7)
    inj_b, lab_b = inject_anomalies(b, seed=7)
    assert len(lab_a) == len(lab_b)
    assert inj_a["temperature_c"].fillna(-999).tolist() == inj_b["temperature_c"].fillna(-999).tolist()


def test_sample_paths_exist_or_can_be_written(tmp_path) -> None:
    frame = generate_clean_frame(seed=1)
    path = tmp_path / "out.csv"
    write_observation_frame(path, frame)
    assert path.exists()
    assert resolve_path("config/skyguard.yaml").exists()

def test_browser_replays_have_independent_history(client, tiny_csv, cfg, monkeypatch) -> None:
    monkeypatch.setattr(cfg.replay, "default_csv", str(tiny_csv))
    first = client.post("/api/v1/replay/session").json()
    second = client.post("/api/v1/replay/session").json()
    assert len(first) == len(second) == 4
    assert first[0]["timestamp"] == second[0]["timestamp"]
    assert first[0]["station_id"] != second[0]["station_id"]
    for session in (first, second):
        assert client.post("/api/v1/observations", json=session[0]).status_code == 201
    stations = client.get("/api/v1/sensors").json()
    assert set(stations) == {first[0]["station_id"], second[0]["station_id"]}
