import { useEffect, useState } from "react";

import { PageHeader } from "../components/PageHeader";
import { api } from "../services/api";
import type { EvaluationSummary } from "../types/api";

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

  if (loading) {
    return (
      <section>
        <PageHeader title="Evaluation" />
        <article className="panel">
          <p className="muted">Loading…</p>
        </article>
      </section>
    );
  }

  if (error || !data) {
    return (
      <section>
        <PageHeader title="Evaluation" />
        <article className="panel">
          <h3>Hold-out not run on this host</h3>
          <p className="muted">
            No measured metrics are shown until evaluation has been run locally. From the repo root, with the venv
            active: <code>python scripts/evaluate.py</code>
          </p>
        </article>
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
      <PageHeader
        title="Evaluation"
        lead="Latest hold-out run on the labelled series. Frozen prefix rows that cannot yet meet frozen_min_steps are excluded from false negatives."
      />
      <ul className="note-list">
        <li>Dataset: {data.dataset_id}</li>
        <li>Seed: {data.seed}</li>
        <li>Model version: {data.model_version ?? "not recorded"}</li>
        <li>Generated at: {data.generated_at}</li>
      </ul>
      <div className="grid-3">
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
      <article className="table-wrap">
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
      </article>
      {data.notes.map((note) => (
        <p key={note} className="muted">
          {note}
        </p>
      ))}
    </section>
  );
}
