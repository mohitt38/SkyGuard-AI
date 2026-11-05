import { useEffect, useState, type ReactNode } from "react";

import { Icon } from "../components/Icon";
import { api } from "../services/api";
import type { AnomalyEvent } from "../types/api";
import { anomalyTitle, formatConfidence, formatNumber, formatTimeUtc, severityLabel } from "../utils/format";
import { isLiveStation, readLiveStation } from "../utils/liveStation";
import { stationDisplayName } from "../utils/station";

export function AnomalyExplorerPage() {
  const [items, setItems] = useState<AnomalyEvent[]>([]);
  const [total, setTotal] = useState(0);
  const [station, setStation] = useState("");
  const [stations, setStations] = useState<string[]>([]);
  const [type, setType] = useState("");
  const [severity, setSeverity] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");

  function toIso(value: string): string | undefined {
    if (!value) return undefined;
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return undefined;
    return date.toISOString();
  }

  async function load(nextStation = station, nextStart = start, nextEnd = end) {
    setError(null);
    const res = await api.anomalies({
      station_id: nextStation || undefined,
      anomaly_type: type || undefined,
      severity: severity || undefined,
      start: toIso(nextStart),
      end: toIso(nextEnd),
      limit: 50,
    });
    setItems(res.items);
    setTotal(res.total);
    setSelectedId((current) => {
      if (current && res.items.some((item) => item.id === current)) return current;
      return res.items[0]?.id ?? null;
    });
  }

  useEffect(() => {
    let cancelled = false;
    async function boot() {
      try {
        const [obs, events] = await Promise.all([api.observations(), api.anomalies({ limit: 50 })]);
        const known = new Set<string>();
        const saved = readLiveStation();
        if (saved) known.add(saved);
        obs.items.forEach((row) => known.add(row.station_id));
        events.items.forEach((row) => known.add(row.station_id));
        const liveFromData = obs.items.find((row) => isLiveStation(row.station_id))?.station_id;
        const next = saved || liveFromData || "";
        if (cancelled) return;
        setStations([...known].sort());
        setStation(next);
        await load(next);
      } catch (err) {
        if (!cancelled) setError((err as Error).message);
      }
    }
    void boot();
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const selected = items.find((item) => item.id === selectedId) ?? items[0] ?? null;

  return (
    <div className="flex flex-col w-full">
      <div className="w-full bg-surface-card rounded-xl p-space-md shadow-sm mb-space-lg">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-space-md">
          <div className="flex items-center gap-space-md">
            <div className="w-10 h-10 rounded-lg bg-surface-container flex items-center justify-center text-primary">
              <Icon name="nest_multi_room" className="text-[22px]" />
            </div>
            <div>
              <div className="flex items-center gap-space-xs">
                <span className="font-headline-md text-headline-md text-primary">{station ? stationDisplayName(station) : "All stations"}</span>
                <span className="px-2 py-0.5 rounded-full bg-success-green/10 text-success-green font-label-ui text-label-ui uppercase ml-1">
                  This session
                </span>
              </div>
              <p className="font-body-sm text-body-sm text-on-surface-variant">{station || "No station selected"}</p>
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-col md:flex-row md:items-end justify-between mb-space-lg gap-space-md">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="px-2 py-0.5 rounded bg-surface-container font-label-ui text-label-ui text-primary uppercase">Alerts</span>
          </div>
          <h1 className="font-headline-xl text-[26px] sm:text-headline-xl text-primary tracking-tight">Alerts</h1>
          <p className="font-body-md text-on-surface-variant max-w-3xl">
            Filter alerts from this session. First get city weather or show a sample fault on Live.
          </p>
        </div>
      </div>

      <form
        className="bg-surface-card rounded-xl p-space-md shadow-sm mb-space-lg"
        onSubmit={(event) => {
          event.preventDefault();
          void load(station);
        }}
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-space-md mb-space-md">
          <Field label="Alert kind">
            <select className="w-full h-9 bg-surface-container-low text-on-surface font-body-md rounded-md px-3" value={type} onChange={(e) => setType(e.target.value)}>
              <option value="">All kinds</option>
              <option value="SPIKE">Sudden jump</option>
              <option value="FROZEN_VALUE">Stuck reading</option>
              <option value="PHYSICAL_INCONSISTENCY">Temperature and humidity do not match</option>
              <option value="MULTIVARIATE_ANOMALY">Several readings look wrong together</option>
              <option value="COMMUNICATION_ERROR">Missing data</option>
            </select>
          </Field>
          <Field label="How serious">
            <select className="w-full h-9 bg-surface-container-low text-on-surface font-body-md rounded-md px-3" value={severity} onChange={(e) => setSeverity(e.target.value)}>
              <option value="">Any</option>
              <option value="LOW">Mild</option>
              <option value="MEDIUM">Watch</option>
              <option value="HIGH">Serious</option>
              <option value="CRITICAL">Urgent</option>
            </select>
          </Field>
          <Field label="Place">
            <select className="w-full h-9 bg-surface-container-low text-on-surface font-body-md rounded-md px-3" value={station} onChange={(e) => setStation(e.target.value)}>
              <option value="">All places</option>
              {stations.map((id) => (
                <option key={id} value={id}>
                  {stationDisplayName(id)}
                </option>
              ))}
            </select>
          </Field>
          <Field label="From">
            <input
              type="datetime-local"
              className="w-full h-9 bg-surface-container-low text-on-surface font-body-md rounded-md px-3"
              value={start}
              onChange={(e) => setStart(e.target.value)}
            />
          </Field>
          <Field label="To">
            <input
              type="datetime-local"
              className="w-full h-9 bg-surface-container-low text-on-surface font-body-md rounded-md px-3"
              value={end}
              onChange={(e) => setEnd(e.target.value)}
            />
          </Field>
        </div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-space-xs">
          <div className="flex items-center gap-2 text-on-surface-variant font-body-sm text-body-sm">
            <Icon name="filter_alt" className="text-[16px] text-secondary" />
            <span>
              Showing <strong className="text-on-surface font-semibold">{total} alerts</strong>
            </span>
          </div>
          <div className="flex items-center gap-space-sm">
            <button type="button" className="h-9 px-3 rounded-md bg-surface-container-low text-on-surface-variant font-semibold text-[13px]" onClick={() => { setType(""); setSeverity(""); setStation(""); setStart(""); setEnd(""); void load("", "", ""); }}>
              Clear
            </button>
            <button type="submit" className="h-9 px-3 rounded-md bg-primary text-on-primary font-semibold text-[13px] flex items-center gap-1">
              <Icon name="done" className="text-[15px]" />
              Apply
            </button>
          </div>
        </div>
      </form>

      {error ? <p className="text-critical-red mb-space-md">{error}</p> : null}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-space-lg mb-space-lg items-start">
        <div className="xl:col-span-7 bg-surface-card rounded-xl p-space-lg shadow-sm">
          <div className="flex items-center justify-between mb-space-md">
            <div className="flex items-center gap-2">
              <h2 className="font-headline-md text-headline-md text-primary">Alert list</h2>
              <span className="px-2 py-0.5 rounded-full bg-surface-container font-label-numeric-sm text-label-numeric-sm text-on-surface-variant font-medium">
                {items.length} shown
              </span>
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr className="bg-surface-container-low text-on-surface-variant font-label-ui text-label-ui uppercase">
                  <th className="py-2.5 px-3 rounded-l-lg">Time (UTC)</th>
                  <th className="py-2.5 px-3">Place</th>
                  <th className="py-2.5 px-3">Kind</th>
                  <th className="py-2.5 px-3 text-center">How sure</th>
                  <th className="py-2.5 px-3 rounded-r-lg text-right">Open</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => {
                  const active = item.id === selectedId;
                  return (
                    <tr
                      key={item.id}
                      onClick={() => setSelectedId(item.id)}
                      className={active ? "bg-secondary-fixed/30 cursor-pointer" : "hover:bg-surface-canvas cursor-pointer"}
                    >
                      <td className="py-3.5 px-3 font-label-numeric-sm text-label-numeric-sm text-primary font-semibold">{formatTimeUtc(item.timestamp)}</td>
                      <td className="py-3.5 px-3">
                        <span className="font-body-md text-body-md text-primary font-semibold">{stationDisplayName(item.station_id)}</span>
                        <span className="block font-body-sm text-body-sm text-on-surface-variant">Temperature, pressure, humidity</span>
                      </td>
                      <td className="py-3.5 px-3">
                        <div className="flex items-center gap-1.5">
                          <span className="w-2 h-2 rounded-full bg-warning-amber" />
                          <span className="font-body-sm text-body-sm text-on-surface font-medium">{anomalyTitle(item.anomaly_type)}</span>
                        </div>
                        <span className="text-[11px] text-on-surface-variant block">{severityLabel(item.severity)}</span>
                      </td>
                      <td className="py-3.5 px-3 text-center">
                        <span className="px-2 py-0.5 rounded bg-warning-amber/15 text-warning-amber font-label-numeric-sm font-semibold">
                          {formatConfidence(item.confidence_score)}
                        </span>
                      </td>
                      <td className="py-3.5 px-3 text-right">
                        <span className={`px-2.5 py-1 rounded font-label-ui text-label-ui inline-flex items-center gap-1 ${active ? "bg-secondary text-on-secondary" : "bg-surface-container"}`}>
                          {active ? "Open" : "View"}
                          <Icon name="arrow_forward" className="text-[13px]" />
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
            {!items.length ? (
              <p className="font-body-sm text-on-surface-variant py-6">No alerts yet. Get city weather or show a sample fault first.</p>
            ) : null}
          </div>
        </div>

        <div className="xl:col-span-5 bg-surface-card rounded-xl p-space-lg shadow-sm">
          {selected ? (
            <>
              <div className="flex items-start justify-between mb-space-md">
                <div>
                  <span className="font-label-ui text-label-ui text-on-surface-variant uppercase">
                    {severityLabel(selected.severity)} · {formatConfidence(selected.confidence_score)}
                  </span>
                  <h2 className="font-headline-lg text-headline-lg text-primary">{anomalyTitle(selected.anomaly_type)}</h2>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-space-md mb-space-md">
                <div className="bg-critical-red/5 rounded-lg p-space-md">
                  <span className="font-label-ui text-label-ui uppercase text-on-surface-variant">This reading</span>
                  <div className="font-label-numeric-lg text-primary">{formatNumber(selected.temperature_c)} °C</div>
                </div>
                <div className="bg-surface-container-low rounded-lg p-space-md">
                  <span className="font-label-ui text-label-ui uppercase text-on-surface-variant">Suggested estimate</span>
                  <div className="font-label-numeric-lg text-primary">{formatNumber(selected.suggested_temperature)} °C</div>
                  <div className="font-body-sm text-on-surface-variant">{selected.correction_method ?? "estimated"}</div>
                </div>
              </div>
              <p className="font-body-md text-body-md text-on-surface mb-space-md">{selected.explanation}</p>
              <div className="font-label-ui text-label-ui uppercase text-on-surface-variant mb-1">What flagged it</div>
              <ul className="font-body-sm text-on-surface-variant list-disc pl-4">
                {Object.keys(selected.detector_evidence ?? {}).map((d) => (
                  <li key={d}>{d}</li>
                ))}
              </ul>
            </>
          ) : (
            <p className="font-body-sm text-on-surface-variant">Select a row. Fetch city weather or show a sample fault first.</p>
          )}
        </div>
      </div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex flex-col gap-1">
      <label className="font-label-ui text-label-ui text-on-surface-variant uppercase">{label}</label>
      {children}
    </div>
  );
}
