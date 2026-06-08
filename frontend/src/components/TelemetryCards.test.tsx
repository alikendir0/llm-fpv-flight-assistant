import { render, screen } from "@testing-library/react";
import { TelemetryCards } from "./TelemetryCards";

test("formats telemetry values", () => {
  render(<TelemetryCards t={{
    lat: 47, lon: 8, alt_m: 25.4, speed_ms: 4.2, battery_pct: 0.78,
    flight_mode: "ORBIT", armed: true, gps_ok: true, ekf_ok: true }} />);
  expect(screen.getByText(/25.4/)).toBeInTheDocument();
  expect(screen.getByText(/78%/)).toBeInTheDocument();
  expect(screen.getByText(/ORBIT/)).toBeInTheDocument();
});

test("shows placeholders when no telemetry", () => {
  render(<TelemetryCards t={null} />);
  expect(screen.getAllByText("—").length).toBeGreaterThan(0);
});
