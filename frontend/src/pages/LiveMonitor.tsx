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
import { Icon } from "../components/Icon";
import { useStream } from "../hooks/useStream";
import { api } from "../services/api";
import type { AnomalyEvent, IngestResponse, Observation, SensorHealth } from "../types/api";
import { anomalyTitle, formatNumber, formatTimeUtc, severityLabel } from "../utils/format";
import { readLiveStation, writeLiveStation } from "../utils/liveStation";
import { dataSourceKind, dataSourceLabel, stationDisplayName } from "../utils/station";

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
      { enableHighAccuracy: true, timeout: 15_000, maximumAge: 60_000 },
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
  const [alerts, setAlerts] = useState<AnomalyEvent[]>([]);
  const [health, setHealth] = useState<SensorHealth | null>(null);
  const [city, setCity] = useState("Udaipur");

  async function loadSession(nextStation = station) {
    try {
      if (nextStation) {
        const [obs, events, score] = await Promise.all([
          api.observations(nextStation),
          api.anomalies({ station_id: nextStation, limit: 12 }),
          api.healthFor(nextStation).catch(() => null),
        ]);
        setHistory([...obs.items].reverse());
        setAlerts(events.items);
        setHealth(score);
        return;
      }
      const res = await api.observations();
      const liveRows = res.items.filter((row) => row.station_id.startsWith("LIVE_"));
      const pick = liveRows[0]?.station_id ?? res.items[0]?.station_id ?? "";
      if (pick) {
        setStation(pick);
        writeLiveStation(pick);
        await loadSession(pick);
        return;
      }
      setHistory([]);
      setAlerts([]);
      setHealth(null);
    } catch {
      setHistory([]);
    }
  }

  useEffect(() => {
    void loadSession();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const last = stream.last;
    if (!last) return;
    const id = last.observation.station_id;
    if (id && id !== station) {
      setStation(id);
      writeLiveStation(id);
    }
    setHistory((prev) => {
      if (prev.some((row) => row.id === last.observation.id)) return prev;
      return [...prev, last.observation].slice(-200);
    });
    const anomaly = last.anomaly;
    if (anomaly) {
      setAlerts((prev) => {
        if (prev.some((row) => row.id === anomaly.id)) return prev;
        return [anomaly, ...prev].slice(0, 12);
      });
    }
    if (last.sensor_health) setHealth(last.sensor_health);
  }, [stream.last, station]);

  const latest = live ?? stream.last;
  const latestObs = latest?.observation ?? history[history.length - 1] ?? null;
  const focusStation = latestObs?.station_id ?? station;
  const latestAlert = latest?.anomaly ?? alerts[0] ?? null;
  const source = dataSourceKind(focusStation);

  const chartData = useMemo(() => {
    const fromHistory = history
      .filter((row) => !focusStation || row.station_id === focusStation)
      .map((row) => ({
        key: row.id,
        time: new Date(row.timestamp).toLocaleTimeString(),
        temperature: row.temperature_c,
        pressure: row.pressure_hpa,
        humidity: row.humidity_pct,
        anomaly: null as number | null,
      }));
    const seen = new Set(fromHistory.map((row) => row.key));
    const fromStream = stream.events
      .filter((event) => event.observation.station_id === focusStation && !seen.has(event.observation.id))
      .map((event) => ({
        key: event.observation.id,
        time: new Date(event.observation.timestamp).toLocaleTimeString(),
        temperature: event.observation.temperature_c,
        pressure: event.observation.pressure_hpa,
        humidity: event.observation.humidity_pct,
        anomaly: event.anomaly ? event.observation.temperature_c : null,
      }));
    return [...fromHistory, ...fromStream];
  }, [history, stream.events, focusStation]);

  async function fetchLive() {
    setBusy(true);
    setMessage("Fetching city weather…");
    try {
      await api.stopReplay();
      let payload: { latitude?: number; longitude?: number; city?: string } = { city: city.trim() || "Udaipur" };
      try {
        setMessage("Trying browser location…");
        const coords = await currentPosition();
        payload = coords;
      } catch {
        setMessage(`Location skipped. Using ${payload.city}…`);
      }
      const result = await api.fetchLiveWeather(payload);
      setLive(result);
      setStation(result.observation.station_id);
      writeLiveStation(result.observation.station_id);
      setMessage(
        `City weather ${result.observation.station_id}: ${formatNumber(result.observation.temperature_c)}°C. A flat chart is normal here — alerts fire on jumps, freezes, or inconsistent T/P/RH.`,
      );
      await loadSession(result.observation.station_id);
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
      setHistory([]);
      setAlerts([]);
      setHealth(null);
      setStation("AWS_001");
      writeLiveStation("AWS_001");
      setMessage(`${result.mode}: queued ${result.rows_queued} rows. Watch T/P/RH and Alert raised on this page.`);
    } catch (err) {
      setMessage((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function stopReplay() {
    setBusy(true);
    try {
      await api.stopReplay();
      setMessage("Replay stopped.");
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
        `Sample fault on ${result.observation.station_id}: ${formatNumber(result.observation.temperature_c)}°C. Demonstration row, not city weather.`,
      );
      await loadSession(result.observation.station_id);
    } catch (err) {
      setMessage((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-col w-full">
      <section className="bg-surface-card rounded-xl p-space-md shadow-sm mb-space-lg">
        <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-space-md">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="font-headline-xl text-[24px] sm:text-headline-xl text-primary font-bold tracking-tight">Live</h1>
              <span className="px-2 py-0.5 rounded-full bg-secondary-fixed text-on-primary-fixed font-label-ui text-label-ui uppercase">
                {dataSourceLabel(source)}
              </span>
            </div>
            <p className="font-body-md text-on-surface-variant mt-1 max-w-3xl">
              Fetch city weather, show a sample fault, or play a saved series. Numbers, chart and alerts stay here.
            </p>
            <p className="font-label-numeric-sm text-on-surface-variant mt-1">
              {focusStation ? stationDisplayName(focusStation) : "No place yet"}
              {latest ? ` · checked in ${formatNumber(latest.processing_ms, 2)} ms` : ""}
              {` · ${stream.connected ? "Live updates on" : "Waiting for updates"}`}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <input
              className="h-9 w-[140px] px-3 rounded-md bg-surface-container-low border border-border-subtle font-body-md text-on-surface"
              value={city}
              onChange={(e) => setCity(e.target.value)}
              placeholder="City"
              aria-label="City for live weather"
            />
            <button type="button" disabled={busy} className="h-9 px-3 rounded-md bg-primary text-on-primary font-semibold text-[13px] disabled:opacity-60" onClick={() => void fetchLive()}>
              Get city weather
            </button>
            <button type="button" disabled={busy} className="h-9 px-3 rounded-md bg-primary-container text-on-primary font-semibold text-[13px] disabled:opacity-60" onClick={() => void showSampleFault()}>
              Show sample fault
            </button>
            <button type="button" disabled={busy} className="h-9 px-3 rounded-md bg-surface-container-low text-primary font-semibold text-[13px] disabled:opacity-60" onClick={() => void startReplay()}>
              Play saved series
            </button>
            <button type="button" disabled={busy} className="h-9 px-3 rounded-md bg-surface-card border border-border-subtle text-on-surface font-semibold text-[13px] disabled:opacity-60" onClick={() => void stopReplay()}>
              Stop
            </button>
          </div>
        </div>
      </section>

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-2 mb-space-lg">
        <Reading icon="thermostat" label="Temperature" value={formatNumber(latestObs?.temperature_c)} unit="°C" />
        <Reading icon="speed" label="Pressure" value={formatNumber(latestObs?.pressure_hpa)} unit="hPa" />
        <Reading icon="humidity_percentage" label="Humidity" value={formatNumber(latestObs?.humidity_pct)} unit="%" />
        <Reading icon="verified" label="Health score" value={health ? String(health.health_score) : "—"} unit="/ 100" />
      </section>

      {message ? <p className="font-body-sm text-on-surface-variant mb-space-md">{message}</p> : null}

      {!latestObs ? (
        <article className="bg-surface-card rounded-xl p-space-lg shadow-sm mb-space-lg">
          <h2 className="font-headline-md text-primary">No reading yet</h2>
          <p className="font-body-sm text-on-surface-variant mt-1">
            Type a city and get weather, show a sample fault, or play the saved series.
          </p>
        </article>
      ) : null}

      {latestAlert ? (
        <div className="mb-space-lg space-y-space-md">
          <AlertBanner anomaly={latestAlert} />
          <AnomalyCard anomaly={latestAlert} />
        </div>
      ) : latestObs ? (
        <article className="bg-surface-card rounded-xl p-space-lg shadow-sm mb-space-lg">
          <h2 className="font-headline-md text-primary">No alert on the last reading</h2>
          <p className="font-body-sm text-on-surface-variant mt-1">
            City weather is already cleaned, so it often has no alert. Use Show sample fault or Play saved series.
          </p>
        </article>
      ) : null}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-space-lg mb-space-lg">
        <div className="xl:col-span-8 bg-surface-card rounded-xl p-space-lg shadow-sm">
          <h2 className="font-headline-md text-primary mb-space-md">Temperature / humidity</h2>
          <div className="h-64 bg-surface-canvas rounded-lg">
            {chartData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#dce9ff" />
                  <XAxis dataKey="time" stroke="#43474d" minTickGap={24} />
                  <YAxis stroke="#43474d" />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="temperature" stroke="#0060a9" strokeWidth={2} dot={false} name="Temperature °C" />
                  <Line type="monotone" dataKey="humidity" stroke="#2aa99d" strokeWidth={2} dot={false} name="Humidity %" />
                  <Line type="monotone" dataKey="anomaly" stroke="#DC6464" strokeWidth={2} name="Alert mark" dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p className="font-body-sm text-on-surface-variant p-4">Chart fills after you fetch, replay, or show a fault.</p>
            )}
          </div>
        </div>
        <div className="xl:col-span-4 bg-surface-card rounded-xl p-space-lg shadow-sm">
          <h2 className="font-headline-md text-primary mb-space-md">Session health</h2>
          <ul className="font-body-sm text-on-surface-variant space-y-2">
            <li>Readings: {health?.observation_count ?? history.length}</li>
            <li>Sudden jumps: {health?.spike_count ?? "—"}</li>
            <li>Stuck readings: {health?.frozen_event_count ?? "—"}</li>
            <li>Missing data: {health ? `${formatNumber(health.missing_rate * 100, 2)}%` : "—"}</li>
            <li>Trend: {health?.trend ?? "No score yet"}</li>
          </ul>
          {health?.warning ? <p className="font-body-sm text-warning-amber mt-3">{health.warning}</p> : null}
        </div>
      </div>

      <div className="bg-surface-card rounded-xl p-space-lg shadow-sm mb-space-lg">
        <h2 className="font-headline-md text-primary mb-space-md">Pressure</h2>
        <div className="h-52 bg-surface-canvas rounded-lg">
          {chartData.length ? (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#dce9ff" />
                <XAxis dataKey="time" stroke="#43474d" minTickGap={24} />
                <YAxis stroke="#43474d" domain={["auto", "auto"]} />
                <Tooltip />
                <Line type="monotone" dataKey="pressure" stroke="#E9A23B" strokeWidth={2} dot={false} name="Pressure hPa" />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="font-body-sm text-on-surface-variant p-4">No pressure series yet.</p>
          )}
        </div>
      </div>

      <section className="bg-surface-card rounded-xl p-space-lg shadow-sm">
        <div className="flex items-center justify-between mb-space-md">
          <h2 className="font-headline-md text-primary">Alerts this session</h2>
          <span className="font-label-numeric-sm text-on-surface-variant">{alerts.length} stored</span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr className="bg-surface-container-low text-on-surface-variant font-label-ui text-label-ui uppercase">
                <th className="py-2.5 px-3 rounded-l-lg">Time</th>
                <th className="py-2.5 px-3">Type</th>
                <th className="py-2.5 px-3">Severity</th>
                <th className="py-2.5 px-3 rounded-r-lg">Why</th>
              </tr>
            </thead>
            <tbody>
              {alerts.length ? (
                alerts.map((row) => (
                  <tr key={row.id} className="border-b border-border-subtle">
                    <td className="py-3 px-3 font-label-numeric-sm">{formatTimeUtc(row.timestamp)}</td>
                    <td className="py-3 px-3 font-body-sm">{anomalyTitle(row.anomaly_type)}</td>
                    <td className="py-3 px-3 font-label-ui text-label-ui">{severityLabel(row.severity)}</td>
                    <td className="py-3 px-3 font-body-sm text-on-surface-variant">{(row.explanation ?? "").slice(0, 90)}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td className="py-6 px-3 font-body-sm text-on-surface-variant" colSpan={4}>
                    No alerts yet. City weather often stays quiet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

function Reading({ icon, label, value, unit }: { icon: string; label: string; value: string; unit: string }) {
  return (
    <div className="flex items-center gap-space-md px-3.5 py-3 rounded-xl bg-surface-card shadow-sm">
      <div className="h-9 w-9 rounded-lg bg-surface-container-low flex items-center justify-center text-secondary">
        <Icon name={icon} className="text-[20px]" />
      </div>
      <div>
        <span className="font-label-ui text-label-ui text-on-surface-variant uppercase">{label}</span>
        <div className="flex items-baseline gap-1">
          <span className="font-label-numeric-lg text-primary">{value}</span>
          <span className="font-label-numeric-sm text-on-surface-variant">{unit}</span>
        </div>
      </div>
    </div>
  );
}
