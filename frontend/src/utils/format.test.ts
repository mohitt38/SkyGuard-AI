import { describe, expect, it } from "vitest";

import { anomalyTitle, evidenceFlags, formatConfidence, formatNumber } from "./format";

describe("format helpers", () => {
  it("formats numbers and empty values", () => {
    expect(formatNumber(25.456, 1)).toBe("25.5");
    expect(formatNumber(null)).toBe("—");
  });

  it("formats confidence as a score not a percent probability", () => {
    expect(formatConfidence(93.2)).toBe("93/100");
  });

  it("maps anomaly types", () => {
    expect(anomalyTitle("SPIKE")).toBe("Spike");
    expect(anomalyTitle("FROZEN_VALUE")).toBe("Frozen value");
    expect(anomalyTitle("MULTIVARIATE_ANOMALY")).toBe("Multivariate anomaly");
    expect(anomalyTitle("SPATIAL_INCONSISTENCY")).toBe("Spatial inconsistency");
  });

  it("lists fired detectors only", () => {
    const flags = evidenceFlags({
      rule: { fired: true },
      statistical: { fired: false },
      multivariate: { fired: true },
      ml: { fired: true },
    });
    expect(flags).toContain("rule detector triggered");
    expect(flags).toContain("multivariate detector triggered");
    expect(flags).toContain("ml detector triggered");
    expect(flags).not.toContain("statistical detector triggered");
  });
});
