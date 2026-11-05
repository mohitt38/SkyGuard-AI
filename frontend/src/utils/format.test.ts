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
    expect(anomalyTitle("SPIKE")).toBe("Sudden jump");
    expect(anomalyTitle("FROZEN_VALUE")).toBe("Stuck reading");
    expect(anomalyTitle("MULTIVARIATE_ANOMALY")).toBe("Several readings look wrong together");
    expect(anomalyTitle("SPATIAL_INCONSISTENCY")).toBe("Does not match nearby places");
  });

  it("lists fired detectors only", () => {
    const flags = evidenceFlags({
      rule: { fired: true },
      statistical: { fired: false },
      multivariate: { fired: true },
      ml: { fired: true },
    });
    expect(flags).toContain("Basic checks flagged this");
    expect(flags).toContain("More than one reading looked unusual");
    expect(flags).toContain("The pattern model flagged it");
    expect(flags).not.toContain("It differed from recent readings");
  });
});
