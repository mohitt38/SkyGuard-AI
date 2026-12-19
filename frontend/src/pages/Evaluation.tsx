import { useEffect, useState } from "react";

import { Icon } from "../components/Icon";
import { api } from "../services/api";
import type { EvaluationSummary } from "../types/api";
import { anomalyTitle } from "../utils/format";

function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" ? (value as Record<string, unknown>) : {};
}

export function EvaluationPage() {
  const [data, setData] = useState<EvaluationSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .evaluation()
      .then(setData)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const metrics = asRecord(data?.metrics);
  const perType = asRecord(metrics.per_anomaly_type);
  const processing = asRecord(metrics.processing_ms);
  const correction = asRecord(metrics.correction);
  const allRows = asRecord(metrics.row_level_all_labelled_rows);
  const eventLevel = asRecord(metrics.event_level);

  return (
    <div className="flex flex-col w-full">
      <div className="mb-space-lg">
        <span className="font-label-ui text-label-ui uppercase tracking-wider text-secondary font-semibold">Test results</span>
        <h1 className="font-headline-xl text-[26px] sm:text-headline-xl text-primary font-bold tracking-tight">Scores</h1>
        <p className="font-body-md text-on-surface-variant max-w-3xl mt-1">
          Measured on a synthetic series with injected faults. A fault event can span several readings.
        </p>
      </div>

      {loading ? (
        <article className="bg-surface-card rounded-xl p-space-lg shadow-sm">
          <p className="font-body-sm text-on-surface-variant">Loading…</p>
        </article>
      ) : null}

      {error || (!loading && !data) ? (
        <article className="bg-surface-card rounded-xl p-space-lg shadow-sm">
          <div className="flex items-center gap-2 mb-2">
            <Icon name="science" className="text-secondary" />
            <h2 className="font-headline-md text-primary">Evaluation unavailable</h2>
          </div>
          <p className="font-body-sm text-on-surface-variant">
            No measured metrics until evaluation has been run locally. From the repo root, with the venv active:{" "}
            <code className="font-label-numeric-sm">python scripts/evaluate.py</code>
          </p>
          {error ? <p className="font-body-sm text-critical-red mt-2">{error}</p> : null}
        </article>
      ) : null}

      {data ? (
        <>
          <ul className="bg-surface-card rounded-xl p-space-lg shadow-sm mb-space-lg font-body-sm text-on-surface-variant space-y-1">
            <li>Dataset: {data.dataset_id}</li>
            <li>Seed: {data.seed}</li>
            <li>Model version: {data.model_version ?? "not recorded"}</li>
            <li>Generated at: {data.generated_at}</li>
          </ul>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-space-md mb-space-lg">
            <Stat title="Alerts that were right" value={String(metrics.precision ?? "—")} />
            <Stat title="Recall · detectable window" value={String(metrics.recall ?? "—")} />
            <Stat title="Recall · all labelled readings" value={String(allRows.recall ?? "—")} />
            <Stat title="F1 · detectable window" value={String(metrics.f1 ?? "—")} />
            <Stat title="Wrong alerts" value={String(metrics.false_alarm_rate ?? "—")} />
            <Stat title="Recall · whole fault events" value={String(eventLevel.recall ?? "—")} />
            <Stat title="Overall correct" value={String(metrics.accuracy ?? "—")} />
            <Stat title="Typical / slow check time" value={`${String(processing.p50 ?? "—")} / ${String(processing.p95 ?? "—")} ms`} />
            <Stat title="Suggested-value error (average)" value={String(correction.mae ?? "—")} />
            <Stat title="Suggested-value error (larger misses)" value={String(correction.rmse ?? "—")} />
          </div>
          <article className="bg-surface-card rounded-xl p-space-lg shadow-sm">
            <h2 className="font-headline-md text-primary mb-space-md">By alert kind</h2>
            <div className="overflow-x-auto">
            <table className="w-full text-left min-w-[480px]">
              <thead>
                <tr className="bg-surface-container-low text-on-surface-variant font-label-ui text-label-ui uppercase">
                  <th className="py-2.5 px-3 rounded-l-lg">Kind</th>
                  <th className="py-2.5 px-3">Right alerts</th>
                  <th className="py-2.5 px-3">Faults caught</th>
                  <th className="py-2.5 px-3 rounded-r-lg">Combined</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(perType).map(([name, value]) => {
                  const row = asRecord(value);
                  return (
                    <tr key={name} className="border-b border-border-subtle">
                      <td className="py-3 px-3 font-body-sm">{anomalyTitle(name)}</td>
                      <td className="py-3 px-3 font-label-numeric-sm">{String(row.precision ?? "—")}</td>
                      <td className="py-3 px-3 font-label-numeric-sm">{String(row.recall ?? "—")}</td>
                      <td className="py-3 px-3 font-label-numeric-sm">{String(row.f1 ?? "—")}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
            </div>
            {(data.notes ?? []).map((note) => (
              <p key={note} className="font-body-sm text-on-surface-variant mt-3">
                {note}
              </p>
            ))}
          </article>
        </>
      ) : null}
    </div>
  );
}

function Stat({ title, value }: { title: string; value: string }) {
  return (
    <article className="bg-surface-card rounded-xl p-space-lg shadow-sm">
      <h3 className="font-label-ui text-label-ui uppercase text-on-surface-variant">{title}</h3>
      <p className="font-label-numeric-lg text-primary mt-1">{value}</p>
    </article>
  );
}
