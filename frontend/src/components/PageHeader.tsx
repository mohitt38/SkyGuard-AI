import type { ReactNode } from "react";

interface Props {
  eyebrow: string;
  title: string;
  lead?: string;
  children?: ReactNode;
}

export function PageHeader({ eyebrow, title, lead, children }: Props) {
  return (
    <header className="page-head">
      <p className="eyebrow">{eyebrow}</p>
      <div className="page-head-row">
        <h2>{title}</h2>
        {children}
      </div>
      {lead ? <p className="lead">{lead}</p> : null}
    </header>
  );
}
