import { PageHeader } from "../components/PageHeader";

export function AboutPage() {
  return (
    <section className="prose">
      <PageHeader
        eyebrow="System design"
        title="Methodology"
        lead="SkyGuard AI is an explainable monitoring system for Automatic Weather Station observations. It tracks temperature, atmospheric pressure, and relative humidity, then flags readings that look faulty or internally inconsistent."
      />
      <article className="panel">
        <h3>Architecture</h3>
        <p>
          Each observation is validated and stored unchanged, then scored by five layers: rules, robust rolling
          statistics, physical consistency (RH domain and dew point versus air temperature using the Magnus /
          Alduchov–Eskridge 1996 approximation), joint T/P/RH multivariate consistency, and Isolation Forest. A
          configurable weighted sum of the rule, statistical, physical, and ML scores produces an Anomaly Confidence
          Score (0–100). That score is not a calibrated probability. A weak Isolation Forest signal cannot raise a
          user-facing alert by itself.
        </p>
      </article>
      <div className="method-grid">
        <article className="method-card">
          <div className="method-index">1</div>
          <h3>Rules</h3>
          <p>Missing values, frozen windows, jumps, configurable sanity envelopes</p>
        </article>
        <article className="method-card">
          <div className="method-index">2</div>
          <h3>Statistics</h3>
          <p>Causal rolling median and MAD robust z-score</p>
        </article>
        <article className="method-card">
          <div className="method-index">3</div>
          <h3>Physical</h3>
          <p>RH% domain and dew-point consistency</p>
        </article>
        <article className="method-card">
          <div className="method-index">4</div>
          <h3>Multivariate</h3>
          <p>Two or more of T/P/RH deviate together from the recent causal baseline</p>
        </article>
        <article className="method-card">
          <div className="method-index">5</div>
          <h3>Machine learning</h3>
          <p>Isolation Forest on features derived only from T, P, RH, and time</p>
        </article>
        <article className="method-card">
          <div className="method-index">6</div>
          <h3>Nearby points</h3>
          <p>Live feed: compare this reading to four nearby public-weather points (~40 km). Not official AWS neighbours.</p>
        </article>
        <article className="method-card">
          <div className="method-index">7</div>
          <h3>Local baseline</h3>
          <p>Live feed: compare temperature to the last ~14 days at this hour. Not a multi-year climate record.</p>
        </article>
      </div>
      <article className="panel">
        <h3>Operating notes</h3>
        <ul>
          <li>Not a weather forecast, flood model, or rainfall product</li>
          <li>Alerts are a probable category with evidence, not a confirmed hardware diagnosis</li>
          <li>Suggested values are estimates; raw observations are never overwritten</li>
          <li>Live city weather is a public API, not an IMD Automatic Weather Station</li>
          <li>Health trend is a 24-hour / snapshot score, not a predicted failure date</li>
          <li>No ESP32 or on-site sensor is connected; the ingest API can accept one if you add it later</li>
        </ul>
      </article>
    </section>
  );
}
