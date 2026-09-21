import { useMemo, useState } from "react";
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

import { AnomalyCard } from "../components/AnomalyCard";
import { StatusPill } from "../components/StatusPill";
import { useStream } from "../hooks/useStream";
import { api } from "../services/api";
import { formatNumber, formatTime } from "../utils/format";

export function LiveMonitorPage() {
  const stream = useStream();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const chartData = useMemo(
    () =>
      stream.events
        .filter((event) => event.observation.station_id === "AWS_001")
        .map((event) => ({
          time: new Date(event.observation.timestamp).toLocaleTimeString(),
          temperature: event.observation.temperature_c,
          pressure: event.observation.pressure_hpa,
          humidity: event.observation.humidity_pct,
          anomaly: event.anomaly ? event.observation.temperature_c : null,
        })),
    [stream.events],
  );

  async function startReplay(reset: boolean) {
    setBusy(true);
    setMessage(null);
    try {
      const result = await api.startReplay({
        station_id: "AWS_001",
        interval_ms: 200,
        reset_db: reset,
      });
      setMessage(`${result.mode}: queued ${result.rows_queued} rows`);
    } catch (err) {
      setMessage((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <h2>Live Monitor</h2>
      <div className="banner">
        <strong>{stream.mode}</strong>
        <StatusPill label={stream.connected ? "WebSocket connected" : "WebSocket down"} tone={stream.connected ? "ok" : "warn"} />
      </div>
      <div className="actions">
        <button type="button" disabled={busy} onClick={() => startReplay(true)}>
          Start replay
        </button>
        <button type="button" className="secondary" disabled={busy} onClick={() => api.stopReplay()}>
          Stop replay
        </button>
      </div>
      {message && <p className="muted">{message}</p>}
      {stream.last && (
        <p>
          Latest {stream.last.observation.station_id} @ {formatTime(stream.last.observation.timestamp)}:{" "}
          {formatNumber(stream.last.observation.temperature_c)}°C · processed in{" "}
          {formatNumber(stream.last.processing_ms, 2)} ms
        </p>
      )}
      <div className="chart-wrap">
        <h3>Temperature / humidity</h3>
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#243049" />
            <XAxis dataKey="time" stroke="#8b9bb4" minTickGap={24} />
            <YAxis stroke="#8b9bb4" />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="temperature" stroke="#3d9cf0" dot={false} name="Temperature °C" />
            <Line type="monotone" dataKey="humidity" stroke="#4ade80" dot={false} name="Humidity %" />
            <Line type="monotone" dataKey="anomaly" stroke="#f07178" name="Anomaly marker" dot={{ r: 4 }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="chart-wrap">
        <h3>Pressure</h3>
        <ResponsiveContainer width="100%" height={220}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#243049" />
            <XAxis dataKey="time" stroke="#8b9bb4" minTickGap={24} />
            <YAxis stroke="#8b9bb4" domain={["auto", "auto"]} />
            <Tooltip />
            <Line type="monotone" dataKey="pressure" stroke="#f0b429" dot={false} name="Pressure hPa" />
          </LineChart>
        </ResponsiveContainer>
      </div>
      {stream.last?.anomaly && <AnomalyCard anomaly={stream.last.anomaly} />}
    </section>
  );
}
