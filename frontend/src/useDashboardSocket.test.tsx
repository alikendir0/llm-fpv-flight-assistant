import { act, renderHook } from "@testing-library/react";
import { useDashboardSocket } from "./useDashboardSocket";

class MockWS {
  static last: MockWS | null = null;
  onmessage: ((e: { data: string }) => void) | null = null;
  onopen: (() => void) | null = null;
  onclose: (() => void) | null = null;
  sent: string[] = [];
  constructor(_url: string) { MockWS.last = this; }
  send(d: string) { this.sent.push(d); }
  close() {}
  emit(obj: unknown) { this.onmessage?.({ data: JSON.stringify(obj) }); }
}

beforeEach(() => { (globalThis as any).WebSocket = MockWS as any; MockWS.last = null; });

test("telemetry frame updates state", () => {
  const { result } = renderHook(() => useDashboardSocket("/ws"));
  act(() => MockWS.last!.emit({ type: "telemetry", data: { battery_pct: 0.66, alt_m: 12 } }));
  expect(result.current.telemetry?.battery_pct).toBe(0.66);
});

test("proposal frame is stored and confirm() sends a confirm", () => {
  const { result } = renderHook(() => useDashboardSocket("/ws"));
  act(() => MockWS.last!.emit({ type: "proposal", command: { verb: "loiter" } }));
  expect(result.current.proposal?.verb).toBe("loiter");
  act(() => result.current.confirm());
  expect(MockWS.last!.sent.some((s) => s.includes('"confirm"'))).toBe(true);
});

test("video_status frame updates videoStatus", () => {
  const { result } = renderHook(() => useDashboardSocket("/ws"));
  act(() => MockWS.last!.emit({ type: "video_status", ok: true, url: "http://x/s.mjpg" }));
  expect(result.current.videoStatus?.ok).toBe(true);
});
