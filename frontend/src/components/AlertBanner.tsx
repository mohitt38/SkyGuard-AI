import type { AnomalyEvent } from "../types/api";
import { anomalyTitle, formatConfidence, severityLabel } from "../utils/format";

interface Props {
  anomaly: AnomalyEvent;
}

export function AlertBanner({ anomaly }: Props) {
  return (
    <aside className="rounded-xl bg-critical-red/10 border border-critical-red/30 px-space-lg py-space-md flex flex-wrap items-center gap-space-md" role="status" aria-live="polite">
      <strong className="font-headline-md text-critical-red">Alert raised</strong>
      <span className="font-body-md text-on-surface">{anomalyTitle(anomaly.anomaly_type)}</span>
      <span className="px-2 py-0.5 rounded bg-critical-red text-white font-label-ui text-label-ui">{severityLabel(anomaly.severity)}</span>
      <span className="font-label-numeric-sm text-on-surface-variant">{formatConfidence(anomaly.confidence_score)}</span>
    </aside>
  );
}
