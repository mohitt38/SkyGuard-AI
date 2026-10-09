export function formatNumber(value: number | null | undefined, digits = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return value.toFixed(digits);
}

export function formatConfidence(score: number | null | undefined): string {
  if (score === null || score === undefined) return "—";
  return `${Math.round(score)}/100`;
}

export function formatTime(value: string | null | undefined): string {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString();
}

export function formatTimeUtc(value: string | null | undefined): string {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const y = date.getUTCFullYear();
  const m = String(date.getUTCMonth() + 1).padStart(2, "0");
  const d = String(date.getUTCDate()).padStart(2, "0");
  const hh = String(date.getUTCHours()).padStart(2, "0");
  const mm = String(date.getUTCMinutes()).padStart(2, "0");
  return `${y}-${m}-${d} ${hh}:${mm} UTC`;
}

export function formatAge(value: string | null | undefined, now = Date.now()): string {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  const seconds = Math.max(0, Math.round((now - date.getTime()) / 1000));
  if (seconds < 60) return `${seconds} s ago`;
  const minutes = Math.round(seconds / 60);
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 48) return `${hours} h ago`;
  return `${Math.round(hours / 24)} d ago`;
}

export function formatClockUtc(now = new Date()): string {
  const hh = String(now.getUTCHours()).padStart(2, "0");
  const mm = String(now.getUTCMinutes()).padStart(2, "0");
  const ss = String(now.getUTCSeconds()).padStart(2, "0");
  return `${hh}:${mm}:${ss} UTC`;
}

export function anomalyTitle(type: string | null | undefined): string {
  switch (type) {
    case "SPIKE":
      return "Spike";
    case "FROZEN_VALUE":
      return "Frozen value";
    case "COMMUNICATION_ERROR":
      return "Communication / missing";
    case "RANGE_VIOLATION":
      return "Range violation";
    case "PHYSICAL_INCONSISTENCY":
      return "Physical inconsistency";
    case "MULTIVARIATE_ANOMALY":
      return "Multivariate anomaly";
    case "SPATIAL_INCONSISTENCY":
      return "Spatial inconsistency";
    default:
      return type ?? "Anomaly";
  }
}

export function evidenceFlags(evidence: Record<string, unknown> | undefined): string[] {
  if (!evidence) return [];
  const flags: string[] = [];
  for (const name of ["rule", "statistical", "physical", "multivariate", "spatial", "seasonal", "ml"] as const) {
    const layer = evidence[name];
    if (layer && typeof layer === "object" && "fired" in layer && (layer as { fired: boolean }).fired) {
      flags.push(`${name} detector triggered`);
    }
  }
  return flags;
}
