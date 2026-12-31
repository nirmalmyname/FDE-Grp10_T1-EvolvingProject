import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import App from "./App";
import { api } from "./api/client";
import { awaitingRun, breakFixture } from "./test/fixtures";

describe("App", () => {
  it("loads breaks on start and prompts the analyst to pick one", async () => {
    const list = vi.spyOn(api, "listBreaks").mockResolvedValue([breakFixture]);

    render(<App />);

    expect(await screen.findByRole("button", { name: "BRK-0001" })).toBeInTheDocument();
    expect(screen.getByText("Select a break to triage it.")).toBeInTheDocument();
    expect(list).toHaveBeenCalledTimes(1);
  });

  it("opens the break detail when a break is selected", async () => {
    vi.spyOn(api, "listBreaks").mockResolvedValue([breakFixture]);
    const getRun = vi.spyOn(api, "getRun").mockResolvedValue(awaitingRun);

    render(<App />);
    await userEvent.click(await screen.findByRole("button", { name: "BRK-0001" }));

    expect(getRun).toHaveBeenCalledWith("BRK-0001");
    expect(screen.queryByText("Select a break to triage it.")).not.toBeInTheDocument();
  });

  it("shows an error when the API is unreachable", async () => {
    vi.spyOn(api, "listBreaks").mockRejectedValue(new Error("Network down"));

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent("Could not load breaks: Network down");
  });
});
