import type { Telemetry } from "../types";

const card: React.CSSProperties = {
  background: "#161b22", border: "1px solid #30363d", borderRadius: 6,
  padding: "8px 10px", minWidth: 70,
};

function Card({ label, value }: { label: string; value: string }) {
  return (
    <div style={card}>
      <div style={{ fontSize: 10, color: "#8b949e", textTransform: "uppercase" }}>{label}</div>
      <div style={{ fontSize: 18, fontWeight: 700 }}>{value}</div>
    </div>
  );
}

export function TelemetryCards({ t }: { t: Telemetry | null }) {
  const dash = "—";
  return (
    <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
      <Card label="Alt" value={t ? `${t.alt_m.toFixed(1)} m` : dash} />
      <Card label="Speed" value={t ? `${t.speed_ms.toFixed(1)} m/s` : dash} />
      <Card label="Battery" value={t ? `${Math.round(t.battery_pct * 100)}%` : dash} />
      <Card label="Mode" value={t ? t.flight_mode : dash} />
      <Card label="GPS/EKF" value={t ? `${t.gps_ok ? "ok" : "no"}/${t.ekf_ok ? "ok" : "no"}` : dash} />
    </div>
  );
}
