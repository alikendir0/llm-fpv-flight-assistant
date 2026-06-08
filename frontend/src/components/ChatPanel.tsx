import { useState } from "react";
import type { NarrationLine } from "../useDashboardSocket";

export function ChatPanel({ narration, proposal, onChat, onConfirm, onCancel }: {
  narration: NarrationLine[];
  proposal: any | null;
  onChat: (text: string) => void;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  const [text, setText] = useState("");
  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", minHeight: 0 }}>
      <div style={{ flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: 6 }}>
        {narration.map((n, i) => (
          <div key={i} style={{ background: "#21262d", borderRadius: 6, padding: "6px 9px" }}>{n.text}</div>
        ))}
      </div>

      {proposal && (
        <div style={{ border: "1px solid #d29922", borderRadius: 6, padding: 10, margin: "8px 0" }}>
          <div style={{ fontSize: 11, color: "#d29922", textTransform: "uppercase" }}>Proposed command</div>
          <pre style={{ margin: "4px 0", whiteSpace: "pre-wrap" }}>{JSON.stringify(proposal, null, 2)}</pre>
          <div style={{ display: "flex", gap: 8 }}>
            <button onClick={onConfirm}
              style={{ background: "#238636", color: "#fff", border: "none", borderRadius: 5, padding: "6px 14px", cursor: "pointer" }}>
              Confirm
            </button>
            <button onClick={onCancel}
              style={{ background: "#30363d", color: "#fff", border: "none", borderRadius: 5, padding: "6px 14px", cursor: "pointer" }}>
              Cancel
            </button>
          </div>
        </div>
      )}

      <form data-testid="chat-form" onSubmit={(e) => { e.preventDefault(); if (text.trim()) { onChat(text.trim()); setText(""); } }}
        style={{ display: "flex", gap: 6, marginTop: 8 }}>
        <input value={text} onChange={(e) => setText(e.target.value)}
          placeholder="Type a command…"
          style={{ flex: 1, background: "#0d1117", color: "#c9d1d9", border: "1px solid #30363d", borderRadius: 6, padding: "8px 10px" }} />
        <button type="submit"
          style={{ background: "#1f6feb", color: "#fff", border: "none", borderRadius: 6, padding: "8px 14px", cursor: "pointer" }}>
          Send
        </button>
      </form>
    </div>
  );
}
