import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { BreakStatus } from "../types";
import { StatusBadge } from "./StatusBadge";

const cases: [BreakStatus, string][] = [
  ["open", "Open"],
  ["awaiting_approval", "Awaiting approval"],
  ["resolved", "Resolved"],
  ["rejected", "Rejected"],
  ["escalated", "Escalated"],
];

describe("StatusBadge", () => {
  it.each(cases)("renders %s as '%s' with a status-specific class", (status, label) => {
    render(<StatusBadge status={status} />);
    const badge = screen.getByText(label);
    expect(badge).toHaveClass("badge", `badge-${status}`);
  });
});
