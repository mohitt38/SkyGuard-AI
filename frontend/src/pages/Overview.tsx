import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { Icon } from "../components/Icon";
import { api } from "../services/api";
import type { AnomalyEvent, Observation, SensorHealth } from "../types/api";
import { anomalyTitle, formatNumber, formatTimeUtc, severityLabel } from "../utils/format";
import { readLiveStation, writeLiveStation } from "../utils/liveStation";
import { stationDisplayName } from "../utils/station";

export function OverviewPage() {
  const navigate = useNavigate();
  const [latest, setLatest] = useState<Observation | null>(null);
  const [health, setHealth] = useState<SensorHealth | null>(null);
  const [anomalies, setAnomalies] = useState<AnomalyEvent[]>([]);
  const [history, setHistory] = useState<Observation[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [modelLoaded, setModelLoaded] = useState<boolean | null>(null);
  const [alertTotal, setAlertTotal] = useState(0);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const saved = readLiveStation();
    void api.modelInfo().then((model) => setModelLoaded(model.loaded)).catch(() => setModelLoaded(null));
    api.stations()
      .then(async (stations) => {
        const station = saved && stations.includes(saved) ? saved : stations[0];
        if (!station) return;
        const [obs, events, score] = await Promise.all([
          api.observations(station), api.anomalies({ station_id: station, limit: 8 }), api.healthFor(station),
        ]);
        setLatest(obs.items[0] ?? null);
        setHistory(obs.items.slice(0, 48).reverse());
        setAnomalies(events.items);
        setAlertTotal(events.total);
        setHealth(score);
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  async function runSampleFault() {
    setBusy(true);
    setError(null);
    try {
      const result = await api.showSampleFault();
      writeLiveStation(result.observation.station_id);
      navigate("/live");
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const [channel, setChannel] = useState<"temperature" | "pressure" | "humidity">("temperature");
  const units = { temperature: "°C", pressure: "hPa", humidity: "%" };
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
  return (
    <div className="flex flex-col w-full">
      <header className="overview-title">
        <div><h1>Station overview</h1><p>{latest ? stationDisplayName(latest.station_id) + " · " + formatTimeUtc(latest.timestamp) : "Choose a station to view its latest readings."}</p></div>
        <div className="dashboard-actions"><Link className="main-action" to="/live">Monitor a station</Link>
        <button type="button" disabled={busy} onClick={() => void runSampleFault()}>Show sample fault</button></div>
      </header>
      {error && <p role="alert">{error}</p>}
      <section className="overview-metrics" aria-label="Station readings">
        <Metric icon="thermostat" label="Temperature" value={formatNumber(latest?.temperature_c)} unit="°C" />
        <Metric icon="speed" label="Pressure" value={formatNumber(latest?.pressure_hpa)} unit="hPa" />
        <Metric icon="humidity_percentage" label="Humidity" value={formatNumber(latest?.humidity_pct)} unit="%" />
        <Metric icon="verified" label="Sensor health" value={formatNumber(health?.health_score)} unit="/ 100" />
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
              <div className="channel-picker" aria-label="Chart measurement">{(["temperature","pressure","humidity"] as const).map((name) =>
                <button key={name} aria-pressed={channel === name} onClick={() => setChannel(name)}>{name[0].toUpperCase() + name.slice(1)}</button>)}</div>
            </div>
          </div>
          <div className="w-full h-52 bg-surface-canvas rounded-lg p-3">
            {chartData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#dce9ff" />
                  <XAxis dataKey="time" stroke="#43474d" minTickGap={28} />
                  <YAxis domain={["auto","auto"]} />
                  <Tooltip />
                  <Line type="monotone" dataKey={channel} name={channel + " (" + units[channel] + ")"} stroke="#0060a9" strokeWidth={2.5} dot={chartData.length === 1} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p className="font-body-sm text-on-surface-variant p-4">Open the station monitor to view readings.</p>
            )}
          </div>
        </div>
        <div className="lg:col-span-4 bg-surface-card rounded-xl p-space-lg shadow-sm">
          <h2>Station status</h2>
          <dl className="station-status"><div><dt>Alerts</dt><dd>{alertTotal}</dd></div>
          <div><dt>Latest alert</dt><dd>{lastAlert ? anomalyTitle(lastAlert.anomaly_type) : "None recorded"}</dd></div>
          <div><dt>Health trend</dt><dd>{health?.trend ?? "Awaiting readings"}</dd></div>
          <div><dt>Isolation Forest</dt><dd>{modelLoaded === null ? "Checking" : modelLoaded ? "Loaded" : "Unavailable"}</dd></div></dl>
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
                  <tr key={row.timestamp} className="border-b border-border-subtle">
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
