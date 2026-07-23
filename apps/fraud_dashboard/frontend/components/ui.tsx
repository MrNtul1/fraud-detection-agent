import { type ReactNode } from "react";
import clsx from "clsx";
import type { Decision } from "@/lib/schemas";

export function Card({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <div className={clsx("rounded-lg border border-neutral-800 bg-neutral-900/60 p-5", className)}>
      {children}
    </div>
  );
}

export function KpiCard({
  label,
  value,
  accent,
}: {
  label: string;
  value: string;
  accent?: "fraud" | "suspicious" | "safe" | "neutral";
}) {
  const accentColor = {
    fraud: "text-red-400",
    suspicious: "text-amber-400",
    safe: "text-emerald-400",
    neutral: "text-neutral-100",
  }[accent ?? "neutral"];

  return (
    <Card>
      <div className="text-xs uppercase tracking-wide text-neutral-500">{label}</div>
      <div className={clsx("mt-2 font-mono text-2xl font-semibold", accentColor)}>{value}</div>
    </Card>
  );
}

export function DecisionBadge({ decision }: { decision: Decision }) {
  const styles: Record<Decision, string> = {
    FRAUD: "bg-red-500/15 text-red-400 border-red-500/30",
    SUSPICIOUS: "bg-amber-500/15 text-amber-400 border-amber-500/30",
    SAFE: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
  };
  return (
    <span className={clsx("rounded border px-2 py-0.5 text-xs font-medium", styles[decision])}>
      {decision}
    </span>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return <div className={clsx("animate-pulse rounded bg-neutral-800", className)} />;
}

export function ErrorAlert({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="flex items-center justify-between rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
      <span>{message}</span>
      {onRetry && (
        <button
          onClick={onRetry}
          className="ml-4 shrink-0 rounded border border-red-500/40 px-2 py-1 text-xs hover:bg-red-500/20"
        >
          Retry
        </button>
      )}
    </div>
  );
}

export function EmptyState({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="rounded-lg border border-dashed border-neutral-800 p-8 text-center">
      <div className="text-sm font-medium text-neutral-300">{title}</div>
      {hint && <div className="mt-1 text-xs text-neutral-500">{hint}</div>}
    </div>
  );
}

export function Button({
  children,
  onClick,
  variant = "primary",
  disabled,
}: {
  children: ReactNode;
  onClick?: () => void;
  variant?: "primary" | "secondary" | "danger";
  disabled?: boolean;
}) {
  const styles = {
    primary: "bg-amber-500 text-neutral-950 hover:bg-amber-400",
    secondary: "border border-neutral-700 text-neutral-200 hover:bg-neutral-800",
    danger: "border border-red-500/40 text-red-400 hover:bg-red-500/10",
  }[variant];

  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={clsx(
        "rounded px-3 py-1.5 text-sm font-medium transition disabled:cursor-not-allowed disabled:opacity-50",
        styles
      )}
    >
      {children}
    </button>
  );
}
