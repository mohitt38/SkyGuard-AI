import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { Icon } from "../components/Icon";
import { api } from "../services/api";
import type { AnomalyEvent, Observation, SensorHealth } from "../types/api";
import { anomalyTitle, formatAge, formatConfidence, formatNumber, formatTimeUtc, severityLabel } from "../utils/format";
import { readLiveStation, writeLiveStation } from "../utils/liveStation";
import { stationDisplayName } from "../utils/station";

export function OverviewPage() {
  const navigate = useNavigate();
  const [latest, setLatest] = useState<Observation | null>(null);
  const [health, setHealth] = useState<SensorHealth | null>(null);
  const [anomalies, setAnomalies] = useState<AnomalyEvent[]>([]);
  const [history, setHistory] = useState<Observation[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const saved = readLiveStation();
    Promise.all([api.observations(), saved ? api.observations(saved) : Promise.resolve({ items: [], total: 0 }), api.anomalies({ limit: 8 })])
      .then(async ([obsRes, liveRes, anomRes]) => {
        const fromList = obsRes.items.find((row) => row.station_id.startsWith("LIVE_")) ?? null;
        const latestObs = liveRes.items[0] ?? fromList ?? obsRes.items[0] ?? null;
        setLatest(latestObs);
        setHistory([...(liveRes.items.length ? liveRes.items : obsRes.items)].reverse().slice(-48));
        setAnomalies(anomRes.items);
        if (latestObs) {
          try {
            setHealth(await api.healthFor(latestObs.station_id));
          } catch {
            setHealth(null);
          }
        }
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  async function runSampleFault() {
    setBusy(true);
    setError(null);
    try {
      await api.stopReplay();
      const result = await api.showSampleFault();
      writeLiveStation(result.observation.station_id);
      navigate("/live");
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function runReplay() {
    setBusy(true);
    setError(null);
    try {
      await api.startReplay({ station_id: "AWS_001", interval_ms: 200, reset_db: true });
      writeLiveStation("AWS_001");
      navigate("/live");
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const chartData = useMemo(
    () =>
      history.map((row) => ({
        time: new Date(row.timestamp).toLocaleTimeString(),
        temperature: row.temperature_c,
        pressure: row.pressure_hpa,
        humidity: row.humidity_pct,
      })),
    [history],
  );

  const lastAlert = anomalies[0] ?? null;
  const high = anomalies.filter((a) => a.severity === "HIGH" || a.severity === "CRITICAL").length;
  const med = anomalies.filter((a) => a.severity === "MEDIUM").length;
  const score = health?.health_score ?? 0;

  return (
    <div className="flex flex-col w-full">
      <section className="bg-surface-card rounded-xl p-3 md:p-space-md shadow-sm mb-3 md:mb-space-lg">
        <div className="flex items-center justify-between gap-2 mb-3">
          <div className="min-w-0">
            <p className="font-headline-md text-[16px] md:text-headline-md text-primary truncate">
              {latest ? stationDisplayName(latest.station_id) : "No place yet"}
            </p>
            <p className="text-[11px] text-on-surface-variant truncate">
              {latest ? formatTimeUtc(latest.timestamp) : "Get weather on Live"}
            </p>
          </div>
          {latest ? (
            <span className="shrink-0 inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-success-green/10 text-success-green text-[11px] font-semibold">
              Active
            </span>
          ) : null}
        </div>
        <div className="grid grid-cols-3 gap-2">
          <Metric icon="thermostat" label="Temp" value={formatNumber(latest?.temperature_c)} unit="°C" />
          <Metric icon="speed" label="Press." value={formatNumber(latest?.pressure_hpa)} unit="hPa" />
          <Metric icon="humidity_percentage" label="Humid." value={formatNumber(latest?.humidity_pct)} unit="%" />
        </div>
      </section>

      <section className="hidden md:flex flex-col md:flex-row md:items-end justify-between gap-space-md mb-space-lg">
        <div>
          <span className="font-label-ui text-label-ui uppercase tracking-wider text-secondary font-semibold">Today’s picture</span>
          <h1 className="font-headline-xl text-headline-xl text-primary font-bold tracking-tight">Home</h1>
          <p className="font-body-md text-on-surface-variant max-w-2xl mt-1">
            Latest temperature, pressure and humidity, plus any alerts from this session.
          </p>
        </div>
        <Link to="/live" className="inline-flex items-center gap-1.5 px-3 py-2 bg-surface-card rounded-lg shadow-sm font-body-md">
          Open Live
        </Link>
      </section>

      <section className="mb-space-lg bg-surface-container-high/40 rounded-xl p-space-md flex flex-col sm:flex-row sm:items-center justify-between gap-space-md">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-secondary/15 flex items-center justify-center text-secondary">
            <Icon name="info" className="text-[20px]" />
          </div>
          <div>
            <div className="font-headline-md text-[14px] text-primary font-semibold">Try a demo</div>
            <p className="font-body-sm text-body-sm text-on-surface-variant">
              City weather is often quiet. Use a sample fault or replay to see an alert.
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            disabled={busy}
            onClick={() => void runSampleFault()}
            className="h-9 px-3 rounded-md bg-surface-card font-body-sm font-semibold text-primary shadow-sm disabled:opacity-60"
          >
            Show sample fault
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={() => void runReplay()}
            className="h-9 px-3 rounded-md bg-primary text-on-primary font-body-sm font-semibold flex items-center gap-1 disabled:opacity-60"
          >
            <Icon name="play_arrow" className="text-[16px]" />
            Play saved series
          </button>
        </div>
      </section>

      {error ? <p className="text-critical-red mb-space-md">{error}</p> : null}

      <section className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-space-md mb-space-lg">
        <article className="bg-surface-card rounded-xl p-4 md:p-space-lg shadow-sm flex flex-col justify-between min-h-0 md:min-h-[170px]">
          <div className="flex items-start justify-between">
            <div>
              <span className="font-label-ui text-label-ui uppercase tracking-wider text-on-surface-variant">Health score</span>
              <div className="mt-1 flex items-baseline gap-2">
                <span className="font-headline-xl text-headline-xl font-bold text-primary">{health ? score : "—"}</span>
                <span className="font-label-numeric-sm text-label-numeric-sm text-on-surface-variant font-medium">/ 100</span>
              </div>
            </div>
            <Icon name="verified" className="text-success-green text-[22px]" />
          </div>
          <div className="pt-3 mt-3 border-t border-border-subtle">
            <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full bg-success-green/10 text-success-green font-label-ui text-label-ui font-semibold">
              {health?.trend ?? "NO SCORE THIS SESSION"}
            </span>
          </div>
        </article>
        <article className="bg-surface-card rounded-xl p-4 md:p-space-lg shadow-sm flex flex-col justify-between min-h-0 md:min-h-[170px]">
          <div className="flex items-start justify-between">
            <div>
              <span className="font-label-ui text-label-ui uppercase tracking-wider text-on-surface-variant">Alerts</span>
              <div className="mt-1 flex items-baseline gap-2">
                <span className="font-headline-xl text-headline-xl font-bold text-primary">{anomalies.length}</span>
                <span className="font-body-sm text-body-sm text-on-surface-variant">this session</span>
              </div>
            </div>
            <div className="w-10 h-10 rounded-lg bg-warning-amber/15 text-warning-amber flex items-center justify-center">
              <Icon name="notification_important" className="text-[22px]" />
            </div>
          </div>
          <div className="pt-3 mt-3 border-t border-border-subtle flex items-center gap-2 flex-wrap">
            <span className="px-2 py-0.5 rounded bg-critical-red/10 text-critical-red font-label-ui text-[10px] font-semibold">{high} serious</span>
            <span className="px-2 py-0.5 rounded bg-warning-amber/10 text-warning-amber font-label-ui text-[10px] font-semibold">{med} watch</span>
          </div>
        </article>
        <article className="bg-surface-card rounded-xl p-4 md:p-space-lg shadow-sm flex flex-col justify-between min-h-0 md:min-h-[170px]">
          <div>
            <div className="flex items-center justify-between mb-1">
              <span className="font-label-ui text-label-ui uppercase tracking-wider text-on-surface-variant">Last alert</span>
            </div>
            <div className="font-label-numeric-md text-label-numeric-md font-semibold text-primary mt-1">
              {lastAlert ? formatTimeUtc(lastAlert.timestamp) : "—"}
            </div>
            <div className="text-body-sm font-body-sm text-on-surface font-medium truncate mt-0.5">
              {lastAlert ? anomalyTitle(lastAlert.anomaly_type) : "No stored alert"}
            </div>
            <div className="text-body-sm font-body-sm text-on-surface-variant mt-0.5">
              {lastAlert ? (lastAlert.explanation ?? "").slice(0, 90) : "A healthy city feed is often empty here."}
            </div>
          </div>
          <div className="pt-2 mt-3 border-t border-border-subtle flex items-center justify-between gap-2 font-label-numeric-sm text-label-numeric-sm text-on-surface-variant">
            <span>{lastAlert ? `Sure: ${formatConfidence(lastAlert.confidence_score)}` : "—"}</span>
            <Link to="/anomalies" className="text-secondary font-semibold">
              See alerts →
            </Link>
          </div>
        </article>
        <article className="bg-surface-card rounded-xl p-4 md:p-space-lg shadow-sm flex flex-col justify-between min-h-0 md:min-h-[170px]">
          <div className="flex items-start justify-between">
            <div>
              <span className="font-label-ui text-label-ui uppercase tracking-wider text-on-surface-variant">Last update</span>
              <div className="mt-1 flex items-baseline gap-2">
                <span className="font-headline-xl text-headline-xl font-bold text-primary">{latest ? formatAge(latest.timestamp) : "—"}</span>
              </div>
            </div>
            <div className="w-10 h-10 rounded-lg bg-surface-container-high text-primary flex items-center justify-center">
              <Icon name="hub" className="text-[20px]" />
            </div>
          </div>
          <div className="pt-3 mt-3 border-t border-border-subtle">
            <span className="font-label-numeric-sm text-label-numeric-sm text-on-surface-variant">This session only · city weather, not a roof station</span>
          </div>
        </article>
      </section>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-space-lg mb-space-lg">
        <div className="lg:col-span-8 bg-surface-card rounded-xl p-space-lg shadow-sm">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-space-md">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="font-headline-md text-headline-md text-primary font-semibold">Readings over time</h2>
                <span className="px-2 py-0.5 rounded bg-surface-container-high text-primary font-label-ui text-label-ui font-medium">
                  {latest ? stationDisplayName(latest.station_id) : "NO DATA"}
                </span>
              </div>
              <p className="font-body-sm text-body-sm text-on-surface-variant">Temperature, pressure and humidity from this session</p>
            </div>
          </div>
          <div className="w-full h-52 bg-surface-canvas rounded-lg p-3">
            {chartData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#dce9ff" />
                  <XAxis dataKey="time" stroke="#43474d" minTickGap={28} />
                  <YAxis stroke="#43474d" />
                  <Tooltip />
                  <Line type="monotone" dataKey="temperature" stroke="#0060a9" strokeWidth={2.5} dot={false} />
                  <Line type="monotone" dataKey="pressure" stroke="#2aa99d" strokeWidth={2} dot={false} />
                  <Line type="monotone" dataKey="humidity" stroke="#819aba" strokeWidth={1.5} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p className="font-body-sm text-on-surface-variant p-4">No chart yet. Open Live and fetch weather.</p>
            )}
          </div>
          <div className="flex flex-wrap items-center gap-space-md pt-space-md font-body-sm">
            <LegendDot color="bg-secondary" label="Temperature (°C)" />
            <LegendDot color="bg-on-tertiary-container" label="Pressure (hPa)" />
            <LegendDot color="bg-on-primary-container" label="Humidity (%)" />
          </div>
        </div>
        <div className="lg:col-span-4 bg-surface-card rounded-xl p-space-lg shadow-sm">
          <div className="flex items-center justify-between mb-space-md">
            <h2 className="font-headline-md text-headline-md text-primary font-semibold">What checks each reading</h2>
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-success-green/10 text-success-green font-label-ui text-label-ui">Running</span>
          </div>
          <ul className="space-y-3 font-body-sm text-body-sm text-on-surface-variant">
            <li>Simple rules for jumps, stuck values, and missing data</li>
            <li>Temperature vs humidity should make sense together</li>
            <li>A pattern model also looks for unusual combinations</li>
          </ul>
        </div>
      </div>

      <section className="bg-surface-card rounded-xl p-space-lg shadow-sm">
        <div className="flex items-center justify-between mb-space-md">
          <div>
            <h2 className="font-headline-md text-headline-md text-primary font-semibold">Recent alerts</h2>
            <p className="font-body-sm text-body-sm text-on-surface-variant">From this session</p>
          </div>
          <Link to="/anomalies" className="font-label-ui text-label-ui text-secondary">
            All alerts →
          </Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr className="bg-surface-container-low text-on-surface-variant font-label-ui text-label-ui uppercase">
                <th className="py-2.5 px-3 rounded-l-lg">Timestamp</th>
                <th className="py-2.5 px-3">How serious</th>
                <th className="py-2.5 px-3">Kind</th>
                <th className="py-2.5 px-3 rounded-r-lg">Why</th>
              </tr>
            </thead>
            <tbody>
              {anomalies.length ? (
                anomalies.map((row) => (
                  <tr key={row.id} className="border-b border-border-subtle">
                    <td className="py-3.5 px-3 font-label-numeric-sm">{formatTimeUtc(row.timestamp)}</td>
                    <td className="py-3.5 px-3 font-label-ui text-label-ui">{severityLabel(row.severity)}</td>
                    <td className="py-3.5 px-3 font-body-sm">{anomalyTitle(row.anomaly_type)}</td>
                    <td className="py-3.5 px-3 font-body-sm text-on-surface-variant">{(row.explanation ?? "").slice(0, 80)}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td className="py-6 px-3 font-body-sm text-on-surface-variant" colSpan={4}>
                    No alerts yet. Normal city weather often stays quiet.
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

function Metric({ icon, label, value, unit }: { icon: string; label: string; value: string; unit: string }) {
  return (
    <div className="flex flex-col items-center md:flex-row md:items-center gap-1 md:gap-space-md px-2 py-2 md:px-3.5 rounded-lg bg-surface-canvas text-center md:text-left">
      <div className="h-8 w-8 md:h-9 md:w-9 rounded-lg bg-primary-container/10 flex items-center justify-center text-primary-container mx-auto md:mx-0">
        <Icon name={icon} className="text-[18px] md:text-[20px]" />
      </div>
      <div>
        <span className="font-label-ui text-[10px] md:text-label-ui text-on-surface-variant block uppercase">{label}</span>
        <div className="flex items-baseline justify-center md:justify-start gap-0.5">
          <span className="font-label-numeric-lg text-[16px] md:text-label-numeric-lg text-primary">{value}</span>
          <span className="font-label-numeric-sm text-[10px] text-on-surface-variant">{unit}</span>
        </div>
      </div>
    </div>
  );
}

function LegendDot({ color, label }: { color: string; label: string }) {
  return (
    <div className="flex items-center gap-2">
      <span className={`w-3 h-0.5 ${color} rounded-full`} />
      <span className="text-on-surface font-medium">{label}</span>
    </div>
  );
}
