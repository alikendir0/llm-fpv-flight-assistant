import { render, screen, fireEvent } from "@testing-library/react";
import { ChatPanel } from "./ChatPanel";

const noop = () => {};

test("typing and submitting fires onChat", () => {
  const onChat = vi.fn();
  render(<ChatPanel narration={[]} proposal={null}
    onChat={onChat} onConfirm={noop} onCancel={noop} />);
  fireEvent.change(screen.getByPlaceholderText(/type a command/i), { target: { value: "orbit 30m" } });
  fireEvent.submit(screen.getByTestId("chat-form"));
  expect(onChat).toHaveBeenCalledWith("orbit 30m");
});

test("whitespace-only input does not fire onChat", () => {
  const onChat = vi.fn();
  render(<ChatPanel narration={[]} proposal={null}
    onChat={onChat} onConfirm={noop} onCancel={noop} />);
  fireEvent.change(screen.getByPlaceholderText(/type a command/i), { target: { value: "   " } });
  fireEvent.submit(screen.getByTestId("chat-form"));
  expect(onChat).not.toHaveBeenCalled();
});

test("a pending proposal shows preview with Confirm and Cancel", () => {
  const onConfirm = vi.fn();
  render(<ChatPanel narration={[{ text: "hi" }]} proposal={{ verb: "orbit", radius: 30 }}
    onChat={noop} onConfirm={onConfirm} onCancel={noop} />);
  expect(screen.getByText(/orbit/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: /confirm/i }));
  expect(onConfirm).toHaveBeenCalled();
});
