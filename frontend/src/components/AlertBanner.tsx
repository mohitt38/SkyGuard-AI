import type { AnomalyEvent } from "../types/api";
import { anomalyTitle, formatConfidence } from "../utils/format";
import { StatusPill } from "./StatusPill";

function severityTone(severity: string): "ok" | "warn" | "danger" | "info" {
  if (severity === "CRITICAL" || severity === "HIGH") return "danger";
  if (severity === "MEDIUM") return "warn";
  return "info";
}

interface Props {
  anomaly: AnomalyEvent;
}

export function AlertBanner({ anomaly }: Props) {
  const tone = severityTone(anomaly.severity);
  return (
    <aside className={`alert-banner alert-${tone}`} role="status" aria-live="polite">
      <strong>Alert raised</strong>
      <span>{anomalyTitle(anomaly.anomaly_type)}</span>
      <StatusPill label={anomaly.severity} tone={tone} />
      <span className="mono">{formatConfidence(anomaly.confidence_score)}</span>
    </aside>
  );
}
