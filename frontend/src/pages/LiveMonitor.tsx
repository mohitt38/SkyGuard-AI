import { useEffect, useMemo, useRef, useState } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { AlertBanner } from "../components/AlertBanner";
import { AnomalyCard } from "../components/AnomalyCard";
import { Icon } from "../components/Icon";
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
              ? "Enter a city or allow browser location access."
              : "Could not read your location. Try again.",
          ),
        ),
      { enableHighAccuracy: true, timeout: 15_000, maximumAge: 60_000 },
    );
  });
}

export function LiveMonitorPage() {
  const [busy, setBusy] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [history, setHistory] = useState<Observation[]>([]);
  const [station, setStation] = useState(readLiveStation() ?? "");
  const [stations, setStations] = useState<string[]>([]);
  const [alerts, setAlerts] = useState<AnomalyEvent[]>([]);
  const [health, setHealth] = useState<SensorHealth | null>(null);
  const [city, setCity] = useState("Udaipur");
  const generation = useRef(0);

  function selectStation(id: string) {
    setStation(id);
    writeLiveStation(id);
    setStations((previous) => [id, ...previous.filter((item) => item !== id)]);
    setHistory([]);
    setAlerts([]);
    setHealth(null);
    setLoadError(null);
  }

  useEffect(() => () => { generation.current += 1; }, []);

  useEffect(() => {
    if (playing || busy) return;
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout>;
    const token = generation.current;
    const active = () => !cancelled && generation.current === token;
    async function refresh() {
      try {
        const ids = await api.stations();
        if (!active()) return;
        setStations(ids);
        if (!station || !ids.includes(station)) {
          if (ids[0]) selectStation(ids[0]);
          else { setHistory([]); setAlerts([]); setHealth(null); }
        } else {
          const [observations, events, score] = await Promise.all([
            api.observations(station), api.anomalies({ station_id: station, limit: 12 }), api.healthFor(station),
          ]);
          if (!active()) return;
          setHistory(observations.items.reverse());
          setAlerts(events.items);
          setHealth(score);
        }
        setLoadError(null);
      } catch (err) {
        if (active()) setLoadError((err as Error).message);
      } finally {
        if (active()) timer = setTimeout(() => void refresh(), 4000);
      }
    }
    void refresh();
    return () => { cancelled = true; clearTimeout(timer); };
  }, [station, playing, busy]);

  function applyReading(result: IngestResponse) {
    const row = result.observation;
    if (result.recent_observations) {
      setHistory([...result.recent_observations].reverse());
    } else {
      setHistory((previous) => [...previous.filter((item) => item.station_id === row.station_id && item.timestamp !== row.timestamp), row].slice(-200));
    }
    if (result.recent_anomalies) {
      setAlerts(result.recent_anomalies.slice(0, 12));
    } else if (result.anomaly) {
      const event = result.anomaly;
      setAlerts((previous) => [event, ...previous.filter((item) => item.station_id === row.station_id && item.timestamp !== event.timestamp)].slice(0, 12));
    }
    setHealth(result.sensor_health);
  }

  const latestObs = history[history.length - 1] ?? null;
  const latestAlert = latestObs ? alerts.find((event) => event.timestamp === latestObs.timestamp && event.station_id === station) : null;
  const source = dataSourceKind(station);
  const chartData = useMemo(() => history.map((row) => ({
    time: row.timestamp, temperature: row.temperature_c,
    pressure: row.pressure_hpa, humidity: row.humidity_pct, flagged: row.is_anomaly,
  })), [history]);

  async function getReading(mode: "city" | "fault") {
    const token = ++generation.current;
    setBusy(true);
    setMessage(mode === "city" ? "Fetching city weather…" : "Checking sample fault…");
    try {
      const result = mode === "fault" ? await api.showSampleFault()
        : await api.fetchLiveWeather(city.trim() ? { city: city.trim() } : await currentPosition());
      if (token !== generation.current) return;
      selectStation(result.observation.station_id);
      applyReading(result);
      setMessage(mode === "fault" ? "Demonstration reading from the sample fault station." : "City weather received.");
    } catch (err) {
      if (token === generation.current) setMessage((err as Error).message);
    } finally {
      if (token === generation.current) setBusy(false);
    }
  }

  async function startReplay() {
    const token = ++generation.current;
    setPlaying(true);
    setMessage("Preparing saved series…");
    try {
      const rows = await api.replaySession();
      if (token !== generation.current) return;
      selectStation(rows[0].station_id);
      for (const [index, row] of rows.entries()) {
        if (token !== generation.current) return;
        const result = await api.postObservation(row);
        if (token !== generation.current) return;
        applyReading(result);
        setMessage("Saved series · reading " + (index + 1) + " of " + rows.length);
        await new Promise((resolve) => setTimeout(resolve, 200));
      }
      setMessage("Replay complete.");
    } catch (err) {
      if (token === generation.current) setMessage((err as Error).message);
    } finally {
      if (token === generation.current) setPlaying(false);
    }
  }

  function stopReplay() {
    generation.current += 1;
    setPlaying(false);
    setMessage("Replay stopped. Its readings remain in the station list.");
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
              {latestObs ? formatTimeUtc(latestObs.timestamp) : "Waiting for a reading"}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <label className="flex flex-col text-xs font-semibold text-primary">
              Station or replay
              <select aria-label="Station or replay" disabled={busy || playing} value={station}
                onChange={(event) => { generation.current += 1; selectStation(event.target.value); setMessage(null); }}
                className="h-9 max-w-full rounded-md border border-border-subtle px-2 text-sm">
                {!station && <option value="">Select a station</option>}
                {Array.from(new Set([station, ...stations])).filter(Boolean).map((id) =>
                  <option key={id} value={id}>{stationDisplayName(id)}</option>)}
              </select>
            </label>
            <input
              className="h-9 w-[140px] px-3 rounded-md bg-surface-container-low border border-border-subtle font-body-md text-on-surface"
              value={city}
              onChange={(e) => setCity(e.target.value)}
              placeholder="City"
              aria-label="City for live weather"
            />
            <button type="button" disabled={busy || playing} className="h-9 px-3 rounded-md bg-primary text-on-primary font-semibold text-[13px] disabled:opacity-60" onClick={() => void getReading("city")}>
              Get city weather
            </button>
            <button type="button" disabled={busy || playing} className="h-9 px-3 rounded-md bg-primary-container text-on-primary font-semibold text-[13px] disabled:opacity-60" onClick={() => void getReading("fault")}>
              Show sample fault
            </button>
            <button type="button" disabled={busy || playing} className="h-9 px-3 rounded-md bg-surface-container-low text-primary font-semibold text-[13px] disabled:opacity-60" onClick={() => void startReplay()}>
              Play saved series
            </button>
            <button type="button" disabled={!playing} className="h-9 px-3 rounded-md bg-surface-card border border-border-subtle text-on-surface font-semibold text-[13px] disabled:opacity-60" onClick={() => void stopReplay()}>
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

      {loadError ? <p role="alert" className="text-critical-red mb-space-md">Station refresh failed: {loadError}</p> : null}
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
      ) : latestObs?.is_anomaly ? (
        <p className="mb-space-md">This reading was flagged. Loading alert evidence…</p>
      ) : latestObs ? (
        <article className="bg-surface-card rounded-xl p-space-lg shadow-sm mb-space-lg">
          <h2 className="font-headline-md text-primary">No alert on the last reading</h2>
          <p className="font-body-sm text-on-surface-variant mt-1">
            Earlier alerts for this station appear under Recent alerts.
          </p>
        </article>
      ) : null}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-space-lg mb-space-lg">
        <div className="xl:col-span-8 bg-surface-card rounded-xl p-space-lg shadow-sm">
          <h2 className="font-headline-md text-primary mb-space-md">Temperature / humidity</h2>
          {chartData.some((point) => point.flagged) && <p className="text-xs mb-2 text-on-surface-variant">Red dashed lines mark flagged readings.</p>}
          <div className="h-64 bg-surface-canvas rounded-lg">
            {chartData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#dce9ff" />
                  <XAxis dataKey="time" tickFormatter={(value) => new Date(value).toLocaleTimeString()} stroke="#43474d" minTickGap={24} />
                  <YAxis stroke="#43474d" />
                  <Tooltip labelFormatter={(value) => formatTimeUtc(String(value))} />
                  <Legend />
                  <Line type="monotone" dataKey="temperature" stroke="#0060a9" strokeWidth={2} dot={false} name="Temperature °C" />
                  <Line type="monotone" dataKey="humidity" stroke="#2aa99d" strokeWidth={2} dot={false} name="Humidity %" />
                  {chartData.filter((point) => point.flagged).map((point) =>
                    <ReferenceLine key={point.time} x={point.time} stroke="#bb3e43" strokeDasharray="3 3" />)}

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
                <XAxis dataKey="time" tickFormatter={(value) => new Date(value).toLocaleTimeString()} stroke="#43474d" minTickGap={24} />
                <YAxis stroke="#43474d" domain={["auto", "auto"]} />
                <Tooltip labelFormatter={(value) => formatTimeUtc(String(value))} />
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
          <h2 className="font-headline-md text-primary">Recent alerts</h2>
          <span className="font-label-numeric-sm text-on-surface-variant">{alerts.length} shown</span>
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
                  <tr key={row.timestamp} className="border-b border-border-subtle">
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
