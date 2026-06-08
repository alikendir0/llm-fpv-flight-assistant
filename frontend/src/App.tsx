import { useDashboardSocket } from "./useDashboardSocket";
import { AbortBar } from "./components/AbortBar";
import { TelemetryCards } from "./components/TelemetryCards";
import { ChatPanel } from "./components/ChatPanel";
import { VideoPane } from "./components/VideoPane";

const WS_URL = (location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/ws";

export function App() {
  const d = useDashboardSocket(WS_URL);
  return (
    <div style={{ height: "100vh", display: "flex", flexDirection: "column",
                  background: "#010409", color: "#c9d1d9",
                  fontFamily: "system-ui, sans-serif" }}>
      <AbortBar control={d.control} onAbort={d.abort} />
      <div style={{ flex: 1, display: "grid", gridTemplateColumns: "1fr 360px", minHeight: 0 }}>
        <div style={{ minHeight: 0 }}>
          <VideoPane videoStatus={d.videoStatus} telemetry={d.telemetry} />
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 10, padding: 12,
                      borderLeft: "1px solid #30363d", minHeight: 0 }}>
          <TelemetryCards t={d.telemetry} />
          <div style={{ flex: 1, minHeight: 0 }}>
            <ChatPanel narration={d.narration} proposal={d.proposal}
              onChat={d.chat} onConfirm={d.confirm} onCancel={d.cancel} />
          </div>
        </div>
      </div>
    </div>
  );
}
