import type { AnomalyEvent } from "../types/api";
import { anomalyTitle, evidenceFlags, formatConfidence, formatNumber, severityLabel } from "../utils/format";

interface Props {
  anomaly: AnomalyEvent;
}

export function AnomalyCard({ anomaly }: Props) {
  const evidence = evidenceFlags(anomaly.detector_evidence);
  const ml = anomaly.detector_evidence.ml as { evidence?: { ml_status?: string } } | undefined;
  const modelStatus = ml?.evidence?.ml_status;
  const primaryLayer = Object.values(anomaly.detector_evidence).find((layer) =>
    layer && typeof layer === "object" && "fired" in layer && layer.fired &&
    "type" in layer && layer.type === anomaly.anomaly_type &&
    "messages" in layer && Array.isArray(layer.messages) && typeof layer.messages[0] === "string"
  ) as { messages: string[] } | undefined;
  const reason = primaryLayer?.messages[0] ?? anomaly.explanation;
  return (
    <article className="bg-surface-card rounded-xl p-space-lg shadow-sm" data-testid="anomaly-card" data-severity={anomaly.severity}>
      <header className="flex flex-wrap items-center justify-between gap-2 mb-space-md">
        <h3 className="font-headline-md text-primary">Alert: {anomalyTitle(anomaly.anomaly_type)}</h3>
        <span className="px-2 py-0.5 rounded bg-warning-amber/15 text-warning-amber font-label-ui text-label-ui">{severityLabel(anomaly.severity)}</span>
      </header>
      <dl className="grid grid-cols-1 md:grid-cols-2 gap-space-md font-body-sm">
        <div>
          <dt className="font-label-ui text-label-ui uppercase text-on-surface-variant">How sure</dt>
          <dd className="text-on-surface mt-1">
            {formatConfidence(anomaly.confidence_score)} (0–100, not a probability)
            <div className="mt-1 h-1.5 rounded-full bg-surface-container overflow-hidden">
              <div className="h-full bg-secondary" style={{ width: `${Math.max(0, Math.min(100, anomaly.confidence_score ?? 0))}%` }} />
            </div>
          </dd>
        </div>
        <div>
          <dt className="font-label-ui text-label-ui uppercase text-on-surface-variant">This reading</dt>
          <dd className="text-on-surface mt-1">
            {formatNumber(anomaly.temperature_c)}°C · {formatNumber(anomaly.pressure_hpa)} hPa · {formatNumber(anomaly.humidity_pct)}%
          </dd>
        </div>
        <div className="md:col-span-2">
          <dt className="font-label-ui text-label-ui uppercase text-on-surface-variant">Reason</dt>
          <dd className="text-on-surface mt-1">{reason}</dd>
          {reason !== anomaly.explanation ? (
            <dd className="mt-2">
              <details>
                <summary className="cursor-pointer text-secondary font-semibold">Full detector explanation</summary>
                <p className="mt-2 text-on-surface-variant">{anomaly.explanation}</p>
              </details>
            </dd>
          ) : null}
        </div>
        {modelStatus ? (
          <div>
            <dt className="font-label-ui text-label-ui uppercase text-on-surface-variant">Isolation Forest</dt>
            <dd>{modelStatus === "ok" ? "Evaluated this reading" : modelStatus === "skipped_missing_values" ? "Skipped · incomplete reading" : "Model unavailable"}</dd>
          </div>
        ) : null}
        {evidence.length ? (
          <div className="md:col-span-2">
            <dt className="font-label-ui text-label-ui uppercase text-on-surface-variant">Evidence</dt>
            <dd>
              <ul className="list-disc pl-5 text-on-surface-variant mt-1">
                {evidence.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </dd>
          </div>
        ) : null}
        <div className="md:col-span-2">
          <dt className="font-label-ui text-label-ui uppercase text-on-surface-variant">Suggested value</dt>
          <dd className="text-on-surface mt-1">
            Temperature {formatNumber(anomaly.suggested_temperature)}°C · Pressure {formatNumber(anomaly.suggested_pressure)} hPa · Humidity{" "}
            {formatNumber(anomaly.suggested_humidity)}%
            <div className="text-on-surface-variant mt-1">
              Suggested estimate{anomaly.correction_method ? ` (${anomaly.correction_method})` : ""}
            </div>
          </dd>
        </div>
      </dl>
    </article>
  );
}
