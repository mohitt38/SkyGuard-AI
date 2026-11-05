export type DataSourceKind = "city" | "demo" | "replay" | "none";

export function stationDisplayName(stationId: string | null | undefined): string {
  if (!stationId || stationId === "—") return "—";
  if (stationId === "DEMO_FAULT") return "Sample fault";
  if (stationId.startsWith("LIVE_")) {
    return stationId
      .slice(5)
      .split("_")
      .filter(Boolean)
      .map((part) => part.charAt(0) + part.slice(1).toLowerCase())
      .join(" ");
  }
  return stationId.split("_").join(" ");
}

export function dataSourceKind(stationId: string | null | undefined): DataSourceKind {
  if (!stationId || stationId === "—") return "none";
  if (stationId.startsWith("LIVE_")) return "city";
  if (stationId === "DEMO_FAULT") return "demo";
  return "replay";
}

export function dataSourceLabel(kind: DataSourceKind): string {
  switch (kind) {
    case "city":
      return "City weather";
    case "demo":
      return "Sample fault";
    case "replay":
      return "Saved series";
    default:
      return "No data";
  }
}

export function dataSourceDetail(kind: DataSourceKind): string {
  switch (kind) {
    case "city":
      return "Public city weather (OpenWeather) · not a roof AWS";
    case "demo":
      return "Demonstration row · not city weather";
    case "replay":
      return "Labelled replay file";
    default:
      return "No observation in this session";
  }
}
