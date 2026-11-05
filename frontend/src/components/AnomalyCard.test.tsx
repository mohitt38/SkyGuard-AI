import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import type { AnomalyEvent } from "../types/api";
import { AnomalyCard } from "./AnomalyCard";

const sample: AnomalyEvent = {
  id: 1,
  observation_id: 9,
  station_id: "AWS_001",
  timestamp: "2026-01-01T10:00:00Z",
  anomaly_type: "SPIKE",
  severity: "HIGH",
  confidence_score: 88,
  explanation: "Temperature increased by 29.10°C compared with the previous observation interval.",
  temperature_c: 55,
  pressure_hpa: 1012.1,
  humidity_pct: 70,
  suggested_temperature: 25.6,
  suggested_pressure: null,
  suggested_humidity: null,
  correction_method: "linear_interpolation",
  detector_evidence: { rule: { fired: true }, statistical: { fired: true } },
  created_at: "2026-01-01T10:00:01Z",
};

describe("AnomalyCard", () => {
  it("shows type, confidence, raw value, estimate, and evidence", () => {
    render(<AnomalyCard anomaly={sample} />);
    expect(screen.getByText(/Alert: Sudden jump/)).toBeInTheDocument();
    expect(screen.getByText(/88\/100/)).toBeInTheDocument();
    expect(screen.getByText(/55.0°C/)).toBeInTheDocument();
    expect(screen.getByText(/25.6°C/)).toBeInTheDocument();
    expect(screen.getByText(/Suggested estimate \(linear_interpolation\)/)).toBeInTheDocument();
    expect(screen.getByText(/Basic checks flagged this/)).toBeInTheDocument();
  });
});
