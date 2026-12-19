import { useEffect, useState } from "react";

import { Icon } from "../components/Icon";
import { api } from "../services/api";
import type { Observation, SensorHealth } from "../types/api";
import { formatNumber, formatTimeUtc } from "../utils/format";
import { isLiveStation, readLiveStation, writeLiveStation } from "../utils/liveStation";
import { stationDisplayName } from "../utils/station";

function cityFromStation(stationId: string): string {
  if (isLiveStation(stationId)) {
    return stationId
      .slice(5)
      .split("_")
      .filter(Boolean)
      .map((part) => part.charAt(0) + part.slice(1).toLowerCase())
      .join(" ");
  }
  return "Udaipur";
}

export function SensorHealthPage() {
  const [station, setStation] = useState(readLiveStation() || "AWS_001");
  const [health, setHealth] = useState<SensorHealth | null>(null);
  const [latest, setLatest] = useState<Observation | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState<string | null>(null);

  async function load(next = station) {
    setError(null);
    const [score, obs] = await Promise.all([
      api.healthFor(next).catch((err: Error) => {
        throw err;
      }),
      api.observations(next).catch(() => ({ items: [] as Observation[], total: 0 })),
    ]);
    setHealth(score);
    setLatest(obs.items[0] ?? null);
  }

  useEffect(() => {
    void load().catch((err: Error) => {
      setHealth(null);
      setError(err.message);
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function pollNow() {
    setBusy(true);
    setError(null);
    if (!isLiveStation(station)) {
      await refreshStored();
      return;
    }
    setNote("Polling live weather…");
    try {
      const city = cityFromStation(station);
      const result = await api.fetchLiveWeather({ city });
      setStation(result.observation.station_id);
      writeLiveStation(result.observation.station_id);
      setLatest(result.observation);
      if (result.sensor_health) setHealth(result.sensor_health);
      else await load(result.observation.station_id);
      setNote(
        `Polled ${stationDisplayName(result.observation.station_id)} · ${formatNumber(result.observation.temperature_c)}°C at ${formatTimeUtc(result.observation.timestamp)}`,
      );
    } catch (err) {
      try {
        await load(station);
        setNote("Could not fetch a new city reading. Showing last stored health.");
        setError((err as Error).message);
      } catch (inner) {
        setError((inner as Error).message);
        setNote(null);
      }
    } finally {
      setBusy(false);
    }
  }

  async function refreshStored() {
    setBusy(true);
    setError(null);
    try {
      await load(station);
      setNote(`Refreshed stored health for ${stationDisplayName(station)}.`);
    } catch (err) {
      setHealth(null);
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-col w-full">
      <section className="w-full bg-surface-card rounded-xl p-space-md shadow-sm mb-space-lg">
        <div className="flex flex-wrap items-center justify-between gap-space-md">
          <div className="flex items-center gap-space-md">
            <div className="flex items-center gap-space-xs bg-primary-container text-on-primary px-3 py-1.5 rounded-lg shadow-sm">
              <Icon name="radar" className="text-[18px] text-atmospheric-ice" />
              <span className="font-label-ui text-label-ui tracking-wider uppercase font-semibold">
                Place: {stationDisplayName(station)}
              </span>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Readout label="Temp" value={formatNumber(latest?.temperature_c)} unit="°C" />
            <Readout label="Press." value={formatNumber(latest?.pressure_hpa)} unit="hPa" />
            <Readout label="Humid." value={formatNumber(latest?.humidity_pct)} unit="%" />
            <button
              type="button"
              disabled={busy}
              className="inline-flex items-center gap-1 bg-primary text-on-primary px-3 py-1.5 rounded-lg font-label-ui text-label-ui font-semibold disabled:opacity-60"
              onClick={() => void pollNow()}
            >
              <Icon name="sync" className={`text-[14px] ${busy ? "animate-spin" : ""}`} />
              {busy ? "Wait" : "Update"}
            </button>
          </div>
        </div>
      </section>

      <header className="flex flex-col md:flex-row md:items-end justify-between mb-space-xl gap-space-md">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="font-label-ui text-label-ui text-secondary uppercase font-semibold tracking-wider">How reliable this session looks</span>
          </div>
          <h1 className="font-headline-xl text-[26px] sm:text-headline-xl text-primary font-bold tracking-tight">Health</h1>
          <p className="font-body-md text-on-surface-variant max-w-3xl mt-1">
            Get a new city reading, then see temperature, pressure, humidity and the session score. A low score is not proof that hardware is broken.
          </p>
        </div>
        <form
          className="flex items-center gap-2 w-full sm:w-auto min-w-0"
          onSubmit={(e) => {
            e.preventDefault();
            void refreshStored();
          }}
        >
          <input className="bg-surface-card px-3 h-9 rounded-md shadow-sm font-body-md min-w-0 flex-1" value={station} onChange={(e) => setStation(e.target.value)} />
          <button type="submit" disabled={busy} className="h-9 shrink-0 bg-primary-container text-on-primary px-3 rounded-md font-semibold text-[13px] disabled:opacity-60">
            Refresh
          </button>
        </form>
      </header>

      {note ? <p className="font-body-sm text-on-surface-variant mb-space-md">{note}</p> : null}
      {error ? <p className="text-critical-red mb-space-md">{error}</p> : null}

      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-space-md mb-space-xl">
        <HealthTile title="Health score" value={health ? String(health.health_score) : "—"} unit="/ 100" bar={health?.health_score ?? 0} note={health?.trend ?? "No score yet"} />
        <HealthTile title="Missing data" value={health ? formatNumber(health.missing_rate * 100, 2) : "—"} unit="%" bar={(health?.missing_rate ?? 0) * 100} note="Share of missing readings" tone="ok" />
        <HealthTile title="Stuck readings" value={health ? String(health.frozen_event_count) : "—"} unit="times" bar={Math.min((health?.frozen_event_count ?? 0) * 10, 100)} note="Value did not change" />
        <HealthTile title="Sudden jumps" value={health ? String(health.spike_count) : "—"} unit="times" bar={Math.min((health?.spike_count ?? 0) * 10, 100)} note="Sharp changes" tone="watch" />
        <HealthTile title="Readings" value={health ? String(health.observation_count) : "—"} unit="count" bar={Math.min(health?.observation_count ?? 0, 100)} note={health?.window_end ? formatTimeUtc(health.window_end) : "—"} />
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-3 gap-space-lg">
        <Channel title="Temperature" value={`${formatNumber(latest?.temperature_c)} °C`} />
        <Channel title="Pressure" value={`${formatNumber(latest?.pressure_hpa)} hPa`} />
        <Channel title="Humidity" value={`${formatNumber(latest?.humidity_pct)} %`} />
      </section>
      {health?.warning ? <p className="mt-space-lg font-body-sm text-warning-amber">{health.warning}</p> : null}
    </div>
  );
}

function Readout({ label, value, unit }: { label: string; value: string; unit: string }) {
  return (
    <div className="flex items-baseline gap-space-xs bg-surface-container-low px-3 py-1.5 rounded-lg">
      <span className="font-label-ui text-label-ui text-on-surface-variant uppercase">{label}</span>
      <span className="font-label-numeric-md text-label-numeric-md text-primary font-semibold">{value}</span>
      <span className="font-label-numeric-sm text-label-numeric-sm text-outline">{unit}</span>
    </div>
  );
}

function HealthTile({ title, value, unit, bar, note, tone }: { title: string; value: string; unit: string; bar: number; note: string; tone?: "ok" | "watch" }) {
  const color = tone === "watch" ? "bg-warning-amber" : tone === "ok" ? "bg-success-green" : "bg-secondary";
  return (
    <div className="bg-surface-card rounded-xl p-space-md shadow-sm flex flex-col justify-between">
      <span className="font-label-ui text-label-ui uppercase text-on-surface-variant">{title}</span>
      <div className="flex items-baseline gap-1 my-1">
        <span className="font-label-numeric-lg text-label-numeric-lg text-primary font-bold">{value}</span>
        <span className="font-label-numeric-sm text-label-numeric-sm text-outline">{unit}</span>
      </div>
      <div className="w-full bg-surface-container h-1.5 rounded-full overflow-hidden mt-2">
        <div className={`${color} h-full rounded-full`} style={{ width: `${Math.min(Math.max(bar, 0), 100)}%` }} />
      </div>
      <span className="font-body-sm text-body-sm text-on-surface-variant mt-2">{note}</span>
    </div>
  );
}

function Channel({ title, value }: { title: string; value: string }) {
  return (
    <article className="bg-surface-card rounded-xl p-space-lg shadow-sm">
      <h3 className="font-headline-md text-headline-md text-primary">{title}</h3>
      <p className="font-label-numeric-lg text-label-numeric-lg text-primary mt-2">{value}</p>
      <p className="font-body-sm text-on-surface-variant mt-2">Last reading in this session. This is not a hardware self-test.</p>
    </article>
  );
}
