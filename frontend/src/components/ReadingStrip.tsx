import { formatAge, formatNumber, formatTimeUtc } from "../utils/format";
import { dataSourceLabel, dataSourceKind, stationDisplayName } from "../utils/station";

interface Props {
  temperature?: number | null;
  pressure?: number | null;
  humidity?: number | null;
  stationId?: string | null;
  timestamp?: string | null;
}

export function ReadingStrip({ temperature, pressure, humidity, stationId, timestamp }: Props) {
  const source = dataSourceKind(stationId);
  return (
    <section className="instrument-ribbon">
      <div className="instrument-id">
        <span className="material-symbols-outlined ribbon-icon">radar</span>
        <div>
          <div className="instrument-name">
            <strong>{stationId ? stationDisplayName(stationId) : "No station yet"}</strong>
            {stationId ? <span className="mono">{stationId}</span> : null}
            <span className="live-chip">{dataSourceLabel(source)}</span>
          </div>
          {timestamp ? (
            <p className="muted">
              Last telemetry {formatAge(timestamp)} · {formatTimeUtc(timestamp)}
            </p>
          ) : (
            <p className="muted">Fetch city weather, show a sample fault, or start replay.</p>
          )}
        </div>
      </div>
      <div className="reading-grid">
        <article className="reading reading-temp">
          <span className="reading-label">Temperature</span>
          <div className="reading-value">
            <strong>{formatNumber(temperature)}</strong>
            <span className="reading-unit">°C</span>
          </div>
        </article>
        <article className="reading reading-pressure">
          <span className="reading-label">Pressure</span>
          <div className="reading-value">
            <strong>{formatNumber(pressure)}</strong>
            <span className="reading-unit">hPa</span>
          </div>
        </article>
        <article className="reading reading-humidity">
          <span className="reading-label">Relative Humidity</span>
          <div className="reading-value">
            <strong>{formatNumber(humidity)}</strong>
            <span className="reading-unit">%</span>
          </div>
        </article>
      </div>
    </section>
  );
}
