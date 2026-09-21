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
