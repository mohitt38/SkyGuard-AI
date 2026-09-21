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
      <div>
        <p className="eyebrow">{eyebrow}</p>
        <h2>{title}</h2>
        {lead ? <p className="lead">{lead}</p> : null}
      </div>
      {children}
    </header>
  );
}
