import { render, screen } from "@testing-library/react";
import { App } from "./App";

// Avoid real WebSocket + WebGL in jsdom.
beforeEach(() => {
  (globalThis as any).WebSocket = class {
    onmessage = null; onopen = null; onclose = null;
    constructor(_: string) {} send() {} close() {}
  } as any;
});
vi.mock("./components/FallbackScene", () => ({ FallbackScene: () => <div data-testid="fallback" /> }));

test("renders abort bar, telemetry cards, and chat", () => {
  render(<App />);
  expect(screen.getByRole("button", { name: /abort/i })).toBeInTheDocument();
  expect(screen.getByText(/Alt/i)).toBeInTheDocument();
  expect(screen.getByPlaceholderText(/type a command/i)).toBeInTheDocument();
});
