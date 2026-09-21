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
import { PageHeader } from "../components/PageHeader";
import { ReadingStrip } from "../components/ReadingStrip";
import { StatusPill } from "../components/StatusPill";
import { useStream } from "../hooks/useStream";
import { api } from "../services/api";
import { formatNumber, formatTime } from "../utils/format";

export function LiveMonitorPage() {
  const stream = useStream();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const focusStation = stream.last?.observation.station_id ?? "AWS_001";
  const chartData = useMemo(
    () =>
      stream.events
        .filter((event) => event.observation.station_id === focusStation)
        .map((event) => ({
          time: new Date(event.observation.timestamp).toLocaleTimeString(),
          temperature: event.observation.temperature_c,
          pressure: event.observation.pressure_hpa,
          humidity: event.observation.humidity_pct,
          anomaly: event.anomaly ? event.observation.temperature_c : null,
        })),
    [stream.events, focusStation],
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
      <PageHeader
        eyebrow="Stream"
        title="Live Monitor"
        lead={`Replay plays the sample file. For city weather, keep replay stopped and run python scripts/poll_openweather.py — station ${focusStation}.`}
      />
      <div className="banner">
        <span className={stream.connected ? "live-dot" : "live-dot down"} />
        <strong>{stream.mode}</strong>
        <StatusPill
          label={stream.connected ? "WebSocket connected" : "WebSocket down"}
          tone={stream.connected ? "ok" : "warn"}
        />
        <div className="actions" style={{ margin: 0 }}>
          <button type="button" disabled={busy} onClick={() => startReplay(true)}>
            Start replay
          </button>
          <button type="button" className="secondary" disabled={busy} onClick={() => api.stopReplay()}>
            Stop replay
          </button>
        </div>
      </div>
      {message && <p className="muted">{message}</p>}
      {stream.last ? (
        <>
          <p className="muted">
            Latest {stream.last.observation.station_id} @ {formatTime(stream.last.observation.timestamp)} · processed
            in {formatNumber(stream.last.processing_ms, 2)} ms
          </p>
          <ReadingStrip
            temperature={stream.last.observation.temperature_c}
            pressure={stream.last.observation.pressure_hpa}
            humidity={stream.last.observation.humidity_pct}
          />
        </>
      ) : (
        <article className="panel">
          <h3>Waiting for stream</h3>
          <p className="muted">Start a replay, or post a live observation. Charts appear as rows arrive.</p>
        </article>
      )}
      <div className="chart-wrap">
        <h3>Temperature / humidity</h3>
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
      {stream.last?.anomaly && <AnomalyCard anomaly={stream.last.anomaly} />}
    </section>
  );
}
