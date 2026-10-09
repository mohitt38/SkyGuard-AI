import { PageHeader } from "../components/PageHeader";

export function AboutPage() {
  return (
    <section className="prose">
      <PageHeader
        title="Methodology"
        lead="SkyGuard flags T / P / RH readings that look faulty or internally inconsistent. Raw observations are stored unchanged."
      />
      <article className="panel">
        <h3>Scoring</h3>
        <p>
          Each observation is checked by rules, robust rolling statistics, physical consistency (RH domain and dew
          point versus air temperature), joint T/P/RH consistency, and Isolation Forest. A weighted sum of the rule,
          statistical, physical, and ML scores is the Anomaly Confidence Score (0–100). That score is not a
          calibrated probability. A weak Isolation Forest signal cannot raise an alert by itself.
        </p>
      </article>
      <ol className="pipeline">
        <li>
          <strong>Rules.</strong> Missing values, frozen windows, jumps, configurable sanity envelopes.
        </li>
        <li>
          <strong>Statistics.</strong> Causal rolling median and MAD robust z-score.
        </li>
        <li>
          <strong>Physical.</strong> RH% domain and dew-point consistency.
        </li>
        <li>
          <strong>Multivariate.</strong> Two or more of T/P/RH deviate together from the recent causal baseline.
        </li>
        <li>
          <strong>Machine learning.</strong> Isolation Forest on features from T, P, RH, and time only.
        </li>
        <li>
          <strong>Nearby points and hour baseline (live feed).</strong> Compare to four nearby public-weather points
          (~40 km) and the last ~14 days at this hour. Not official AWS neighbours or a climate record.
        </li>
      </ol>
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
