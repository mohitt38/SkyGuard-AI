import { useEffect, useState } from "react";

import { api } from "../services/api";
import type { EvaluationSummary } from "../types/api";

function asRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" ? (value as Record<string, unknown>) : {};
}

export function EvaluationPage() {
  const [data, setData] = useState<EvaluationSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .evaluation()
      .then(setData)
      .catch((err: Error) => setError(err.message));
  }, []);

  if (error) {
    return (
      <section>
        <h2>Evaluation</h2>
        <p className="muted">
          No measured metrics are shown until evaluation has been run. {error}
        </p>
      </section>
    );
  }
  if (!data) {
    return (
      <section>
        <h2>Evaluation</h2>
        <p>Loading…</p>
      </section>
    );
  }

  const metrics = asRecord(data.metrics);
  const perType = asRecord(metrics.per_anomaly_type);
  const processing = asRecord(metrics.processing_ms);
  const correction = asRecord(metrics.correction);
  const eventLevel = asRecord(metrics.event_level);

  return (
    <section>
      <h2>Evaluation</h2>
      <p className="lead">
        Values below were written by <code>python scripts/evaluate.py</code> on labelled synthetic
        injections. They are not official IMD accuracy figures. Headline row-level metrics use the
        detectable window: frozen prefix rows that cannot yet meet <code>frozen_min_steps</code> are
        excluded from false negatives. Injection labels are not rewritten.
      </p>
      <ul className="muted">
        <li>Dataset: {data.dataset_id}</li>
        <li>Seed: {data.seed}</li>
        <li>Model version: {data.model_version ?? "not recorded"}</li>
        <li>Generated at: {data.generated_at}</li>
      </ul>
      <div className="grid-4">
        <article className="stat">
          <h3>Precision</h3>
          <p>{String(metrics.precision ?? "—")}</p>
        </article>
        <article className="stat">
          <h3>Recall</h3>
          <p>{String(metrics.recall ?? "—")}</p>
        </article>
        <article className="stat">
          <h3>F1</h3>
          <p>{String(metrics.f1 ?? "—")}</p>
        </article>
        <article className="stat">
          <h3>False alarm rate</h3>
          <p>{String(metrics.false_alarm_rate ?? "—")}</p>
        </article>
        <article className="stat">
          <h3>Event-level recall</h3>
          <p>{String(eventLevel.recall ?? "—")}</p>
        </article>
        <article className="stat">
          <h3>Accuracy</h3>
          <p>{String(metrics.accuracy ?? "—")}</p>
        </article>
        <article className="stat">
          <h3>Processing p50 / p95</h3>
          <p>
            {String(processing.p50 ?? "—")} / {String(processing.p95 ?? "—")} ms
          </p>
        </article>
        <article className="stat">
          <h3>Correction MAE</h3>
          <p>{String(correction.mae ?? "—")}</p>
        </article>
        <article className="stat">
          <h3>Correction RMSE</h3>
          <p>{String(correction.rmse ?? "—")}</p>
        </article>
      </div>
      <h3>Per-anomaly-type</h3>
      <table className="table">
        <thead>
          <tr>
            <th>Type</th>
            <th>Precision</th>
            <th>Recall</th>
            <th>F1</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(perType).map(([name, value]) => {
            const row = asRecord(value);
            return (
              <tr key={name}>
                <td>{name}</td>
                <td>{String(row.precision ?? "—")}</td>
                <td>{String(row.recall ?? "—")}</td>
                <td>{String(row.f1 ?? "—")}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      {data.notes.map((note) => (
        <p key={note} className="muted">
          {note}
        </p>
      ))}
    </section>
  );
}
