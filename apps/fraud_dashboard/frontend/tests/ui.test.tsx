import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { DecisionBadge } from "@/components/ui";

describe("DecisionBadge", () => {
  it("renders the decision text", () => {
    render(<DecisionBadge decision="FRAUD" />);
    expect(screen.getByText("FRAUD")).toBeInTheDocument();
  });
});
