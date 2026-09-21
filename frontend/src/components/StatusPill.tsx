interface Props {
  label: string;
  tone?: "ok" | "warn" | "danger" | "info";
}

export function StatusPill({ label, tone = "info" }: Props) {
  return <span className={`pill pill-${tone}`}>{label}</span>;
}
