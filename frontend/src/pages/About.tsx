export function AboutPage() {
  return (
    <section className="prose">
      <h2>Methodology</h2>
      <p>
        SkyGuard AI is a software project for Smart India Hackathon 2026 Problem Statement 26073:
        AI/ML-based anomaly detection for Automatic Weather Stations. It watches temperature,
        atmospheric pressure, and relative humidity only.
      </p>
      <h3>Architecture</h3>
      <p>
        Each observation is validated, stored unchanged, then scored by five layers: rules, robust
        rolling statistics, physical consistency (RH domain and dew point ≤ temperature using the
        Magnus / Alduchov–Eskridge 1996 approximation), joint T/P/RH multivariate consistency, and
        Isolation Forest. A configurable weighted sum of the rule, statistical, physical, and ML
        scores produces an Anomaly Confidence Score (0–100). That score is not a calibrated
        probability. A weak Isolation Forest score cannot raise a user-facing alert by itself.
      </p>
      <h3>Detectors</h3>
      <ul>
        <li>Rules: missing values, frozen windows, jumps, configurable sanity envelopes</li>
        <li>Statistics: causal rolling median and MAD robust z-score</li>
        <li>Physical: RH% domain and dew-point consistency</li>
        <li>
          Multivariate: two or more of T/P/RH deviate together from the recent causal baseline
        </li>
        <li>ML: Isolation Forest on features derived only from T, P, RH, and time</li>
      </ul>
      <h3>What this is not</h3>
      <ul>
        <li>Not a weather forecast, flood model, or rainfall product</li>
        <li>Not official IMD data or an IMD production system</li>
        <li>Not a hardware-fault confirmation</li>
        <li>ESP32 / Edge AI is a documented future extension, not part of this MVP</li>
      </ul>
      <p>
        Sample files in the repository are synthetic. Full limitations are in{" "}
        <code>docs/ASSUMPTIONS_AND_LIMITATIONS.md</code>.
      </p>
    </section>
  );
}
