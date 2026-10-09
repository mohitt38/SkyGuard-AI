import { useEffect, useMemo, useState } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { AlertBanner } from "../components/AlertBanner";
import { AnomalyCard } from "../components/AnomalyCard";
import { PageHeader } from "../components/PageHeader";
import { ReadingStrip } from "../components/ReadingStrip";
import { StatusPill } from "../components/StatusPill";
import { useStream } from "../hooks/useStream";
import { api } from "../services/api";
import type { IngestResponse, Observation } from "../types/api";
import { formatNumber } from "../utils/format";
import { readLiveStation, writeLiveStation } from "../utils/liveStation";

function currentPosition(): Promise<{ latitude: number; longitude: number }> {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error("This browser cannot share location. Use localhost or HTTPS."));
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) =>
        resolve({
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude,
        }),
      (err) =>
        reject(
          new Error(
            err.code === err.PERMISSION_DENIED
              ? "Allow location access, then click Fetch live weather again."
              : "Could not read your location. Try again.",
          ),
        ),
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 60_000 },
    );
  });
}

export function LiveMonitorPage() {
  const stream = useStream();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [history, setHistory] = useState<Observation[]>([]);
  const [live, setLive] = useState<IngestResponse | null>(null);
  const [station, setStation] = useState<string>(readLiveStation() ?? "");

  async function loadHistory(nextStation = station) {
    try {
      if (nextStation) {
        const res = await api.observations(nextStation);
        setHistory([...res.items].reverse());
        return;
      }
      const res = await api.observations();
      const liveRows = res.items.filter((row) => row.station_id.startsWith("LIVE_"));
      if (liveRows[0]) {
        setStation(liveRows[0].station_id);
        writeLiveStation(liveRows[0].station_id);
        const named = await api.observations(liveRows[0].station_id);
        setHistory([...named.items].reverse());
        return;
      }
      setHistory([]);
    } catch {
      setHistory([]);
    }
  }

  useEffect(() => {
    void loadHistory();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const streamLive = stream.last?.observation.station_id?.startsWith("LIVE_") ? stream.last : null;
  const latest = live ?? streamLive;
  const latestObs = latest?.observation ?? history[history.length - 1] ?? null;
  const focusStation = latestObs?.station_id ?? station;

  const chartData = useMemo(() => {
    const fromHistory = history
      .filter((row) => !focusStation || row.station_id === focusStation)
      .map((row) => ({
        time: new Date(row.timestamp).toLocaleTimeString(),
        temperature: row.temperature_c,
        pressure: row.pressure_hpa,
        humidity: row.humidity_pct,
        anomaly: null as number | null,
      }));
    const fromStream = stream.events
      .filter((event) => event.observation.station_id === focusStation)
      .map((event) => ({
        time: new Date(event.observation.timestamp).toLocaleTimeString(),
        temperature: event.observation.temperature_c,
        pressure: event.observation.pressure_hpa,
        humidity: event.observation.humidity_pct,
        anomaly: event.anomaly ? event.observation.temperature_c : null,
      }));
    return fromHistory.length ? fromHistory : fromStream;
  }, [history, stream.events, focusStation]);

  async function fetchLive() {
    setBusy(true);
    setMessage("Reading your location…");
    try {
      await api.stopReplay();
      const coords = await currentPosition();
      setMessage("Fetching weather for your location…");
      const result = await api.fetchLiveWeather(coords);
      setLive(result);
      setStation(result.observation.station_id);
      writeLiveStation(result.observation.station_id);
      setMessage(
        `Live ${result.observation.station_id}: ${formatNumber(result.observation.temperature_c)}°C. City weather is usually smooth, so a flat stretch is normal — alerts fire on jumps, freezes, or inconsistent T/P/RH.`,
      );
      await loadHistory(result.observation.station_id);
    } catch (err) {
      setMessage((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function startReplay() {
    setBusy(true);
    setMessage(null);
    try {
      const result = await api.startReplay({
        station_id: "AWS_001",
        interval_ms: 200,
        reset_db: true,
      });
      setLive(null);
      setMessage(`${result.mode}: queued ${result.rows_queued} rows`);
    } catch (err) {
      setMessage((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function showSampleFault() {
    setBusy(true);
    setMessage(null);
    try {
      await api.stopReplay();
      const result = await api.showSampleFault();
      setLive(result);
      setStation(result.observation.station_id);
      writeLiveStation(result.observation.station_id);
      setMessage(
        `Sample fault on ${result.observation.station_id}: ${formatNumber(result.observation.temperature_c)}°C. This is a demonstration row, not city weather.`,
      );
      await loadHistory(result.observation.station_id);
    } catch (err) {
      setMessage((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <PageHeader
        title="Live Monitor"
        lead="City weather uses this browser’s location. Sample fault posts one demonstration row. Replay plays the labelled file."
      />
      <div className="toolbar toolbar-split">
        <div className="status-row">
          <span className={stream.connected ? "live-dot" : "live-dot down"} />
          <strong>{latestObs?.station_id?.startsWith("LIVE_") ? "City weather" : stream.mode}</strong>
          <StatusPill
            label={stream.connected ? "Stream connected" : "Stream idle"}
            tone={stream.connected ? "ok" : "warn"}
          />
          {latest ? (
            <span className="muted mono">{formatNumber(latest.processing_ms, 2)} ms</span>
          ) : null}
        </div>
        <div className="actions">
          <button type="button" disabled={busy} onClick={() => void fetchLive()}>
            Fetch live weather
          </button>
          <button type="button" disabled={busy} onClick={() => void showSampleFault()}>
            Show sample fault
          </button>
          <button type="button" className="secondary" disabled={busy} onClick={() => void startReplay()}>
            Start replay
          </button>
          <button type="button" className="secondary" disabled={busy} onClick={() => api.stopReplay()}>
            Stop replay
          </button>
        </div>
      </div>
      {message && <p className="status-note muted">{message}</p>}
      {latestObs ? (
        <ReadingStrip
          temperature={latestObs.temperature_c}
          pressure={latestObs.pressure_hpa}
          humidity={latestObs.humidity_pct}
          stationId={latestObs.station_id}
          timestamp={latestObs.timestamp}
        />
      ) : (
        <article className="panel">
          <h3>No observation in this session</h3>
          <p className="muted">Allow location, then fetch city weather — or show a sample fault / start replay.</p>
        </article>
      )}
      {latest?.anomaly ? (
        <>
          <AlertBanner anomaly={latest.anomaly} />
          <AnomalyCard anomaly={latest.anomaly} />
        </>
      ) : (
        <article className="panel">
          <h3>Why there may be no alert</h3>
          <p className="muted">
            Public city weather is already cleaned and changes slowly. Detectors look for spikes, frozen values,
            missing fields, or T/P/RH that do not fit together. That is expected on a healthy feed. Use Show sample
            fault or Start replay to walk through a detection.
          </p>
        </article>
      )}
      <div className="chart-wrap">
        <h3>Temperature / humidity · last 24 hours</h3>
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#d5e2ee" />
            <XAxis dataKey="time" stroke="#5d7086" minTickGap={24} />
            <YAxis stroke="#5d7086" />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="temperature" stroke="#0b6bcb" strokeWidth={2} dot={false} name="Temperature °C" />
            <Line type="monotone" dataKey="humidity" stroke="#0f8a7a" strokeWidth={2} dot={false} name="Humidity %" />
            <Line type="monotone" dataKey="anomaly" stroke="#c42b38" strokeWidth={2} name="Anomaly marker" dot={{ r: 4 }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="chart-wrap">
        <h3>Pressure</h3>
        <ResponsiveContainer width="100%" height={220}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#d5e2ee" />
            <XAxis dataKey="time" stroke="#5d7086" minTickGap={24} />
            <YAxis stroke="#5d7086" domain={["auto", "auto"]} />
            <Tooltip />
            <Line type="monotone" dataKey="pressure" stroke="#c47a00" strokeWidth={2} dot={false} name="Pressure hPa" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
