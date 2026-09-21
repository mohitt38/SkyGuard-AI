import { formatNumber } from "../utils/format";

interface Props {
  temperature?: number | null;
  pressure?: number | null;
  humidity?: number | null;
}

export function ReadingStrip({ temperature, pressure, humidity }: Props) {
  return (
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
  );
}
