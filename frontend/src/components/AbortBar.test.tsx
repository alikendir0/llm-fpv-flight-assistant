import { render, screen, fireEvent } from "@testing-library/react";
import { AbortBar } from "./AbortBar";

test("renders control state and fires onAbort", () => {
  const onAbort = vi.fn();
  render(<AbortBar control="assistant" onAbort={onAbort} />);
  expect(screen.getByText(/ASSISTANT/i)).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: /abort/i }));
  expect(onAbort).toHaveBeenCalled();
});
