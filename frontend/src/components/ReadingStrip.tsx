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
    <div>
      {stationId ? (
        <div className="reading-meta">
          <strong>{stationDisplayName(stationId)}</strong>
          <span className="mono">{stationId}</span>
          <span>{dataSourceLabel(source)}</span>
          {timestamp ? (
            <span className="mono">
              {formatAge(timestamp)} · {formatTimeUtc(timestamp)}
            </span>
          ) : null}
        </div>
      ) : null}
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
          <span className="reading-label">Humidity</span>
          <div className="reading-value">
            <strong>{formatNumber(humidity)}</strong>
            <span className="reading-unit">%</span>
          </div>
        </article>
      </div>
    </div>
  );
}
