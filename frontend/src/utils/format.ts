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
      return "Sudden jump";
    case "FROZEN_VALUE":
      return "Stuck reading";
    case "COMMUNICATION_ERROR":
      return "Missing data";
    case "RANGE_VIOLATION":
      return "Value out of range";
    case "PHYSICAL_INCONSISTENCY":
      return "Temperature and humidity do not match";
    case "MULTIVARIATE_ANOMALY":
      return "Several readings look wrong together";
    case "SPATIAL_INCONSISTENCY":
      return "Does not match nearby places";
    default:
      return type?.replaceAll("_", " ").toLowerCase() ?? "Unusual reading";
  }
}

export function severityLabel(severity: string | null | undefined): string {
  switch (severity) {
    case "LOW":
      return "Mild";
    case "MEDIUM":
      return "Watch";
    case "HIGH":
      return "Serious";
    case "CRITICAL":
      return "Urgent";
    default:
      return severity ?? "—";
  }
}

export function evidenceFlags(evidence: Record<string, unknown> | undefined): string[] {
  if (!evidence) return [];
  const labels: Record<string, string> = {
    rule: "Basic checks flagged this",
    statistical: "It differed from recent readings",
    physical: "Temperature and humidity do not fit together",
    multivariate: "More than one reading looked unusual",
    spatial: "Nearby places look different",
    seasonal: "It is unusual for this time of day",
    ml: "The pattern model flagged it",
  };
  const flags: string[] = [];
  for (const name of Object.keys(labels)) {
    const layer = evidence[name];
    if (layer && typeof layer === "object" && "fired" in layer && (layer as { fired: boolean }).fired) {
      flags.push(labels[name]);
    }
  }
  return flags;
}
