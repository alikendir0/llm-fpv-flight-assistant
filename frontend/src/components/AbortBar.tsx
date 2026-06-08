import type { ControlWho } from "../types";

export function AbortBar({ control, onAbort }:
  { control: ControlWho; onAbort: () => void }) {
  const isAssistant = control === "assistant";
  return (
    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between",
                  padding: "8px 14px", background: "#0d1117", borderBottom: "1px solid #30363d" }}>
      <span style={{ fontWeight: 700, color: isAssistant ? "#3fb950" : "#58a6ff" }}>
        {isAssistant ? "🟢 ASSISTANT IN CONTROL" : "🔵 MANUAL (PILOT)"}
      </span>
      <button onClick={onAbort}
        style={{ background: "#da3633", color: "#fff", fontWeight: 800, border: "none",
                 borderRadius: 6, padding: "10px 18px", fontSize: 15, cursor: "pointer" }}>
        ABORT / TAKE CONTROL
      </button>
    </div>
  );
}
