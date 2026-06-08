import { useEffect, useRef, useState, useCallback } from "react";
import type { Telemetry, VideoStatus, ControlWho } from "./types";

export interface NarrationLine { text: string; }

export function useDashboardSocket(url: string) {
  const wsRef = useRef<WebSocket | null>(null);
  const [connected, setConnected] = useState(false);
  const [telemetry, setTelemetry] = useState<Telemetry | null>(null);
  const [narration, setNarration] = useState<NarrationLine[]>([]);
  const [proposal, setProposal] = useState<any | null>(null);
  const [control, setControl] = useState<ControlWho>("manual");
  const [videoStatus, setVideoStatus] = useState<VideoStatus | null>(null);

  useEffect(() => {
    const ws = new WebSocket(url);
    wsRef.current = ws;
    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (e) => {
      const m = JSON.parse(e.data);
      switch (m.type) {
        case "telemetry": setTelemetry(m.data); break;
        case "narration": setNarration((n) => [...n, { text: m.text }]); break;
        case "proposal": setProposal(m.command); break;
        case "result": setProposal(null); break;
        case "control_state": setControl(m.who); break;
        case "video_status": setVideoStatus({ ok: m.ok, url: m.url }); break;
      }
    };
    return () => ws.close();
  }, [url]);

  const send = useCallback((obj: unknown) => wsRef.current?.send(JSON.stringify(obj)), []);
  const chat = useCallback((text: string) => send({ type: "chat", text }), [send]);
  const confirm = useCallback(() => { setProposal(null); send({ type: "confirm" }); }, [send]);
  const cancel = useCallback(() => { setProposal(null); send({ type: "cancel" }); }, [send]);
  const abort = useCallback(() => send({ type: "abort" }), [send]);

  return { connected, telemetry, narration, proposal, control, videoStatus,
           chat, confirm, cancel, abort };
}
