import { NavLink, Outlet } from "react-router-dom";

const links = [
  { to: "/", label: "Overview" },
  { to: "/live", label: "Live Monitor" },
  { to: "/anomalies", label: "Anomaly Explorer" },
  { to: "/sensor-health", label: "Sensor Health" },
  { to: "/evaluation", label: "Evaluation" },
  { to: "/about", label: "Methodology" },
];

export function Layout() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none">
              <path
                d="M12 3 5 6.2v5.3c0 4.4 2.9 8.4 7 9.5 4.1-1.1 7-5.1 7-9.5V6.2L12 3Z"
                stroke="currentColor"
                strokeWidth="1.8"
              />
              <path
                d="M8.2 13.2c1.4-2.6 3-3.4 3.8-3.5.9 1.6 2.8 3.3 4 3.6-1.6 2.2-3.7 3.2-4.2 3.3-.8-1.2-2.4-2.6-3.6-3.4Z"
                fill="currentColor"
              />
            </svg>
          </div>
          <div>
            <p className="eyebrow">AWS monitoring</p>
            <h1 className="brand-name">SkyGuard AI</h1>
          </div>
        </div>
        <div className="topbar-meta">
          <span className="chip">
            <span className="chip-dot" />
            Temperature
          </span>
          <span className="chip">
            <span className="chip-dot" />
            Pressure
          </span>
          <span className="chip">
            <span className="chip-dot" />
            Relative humidity
          </span>
        </div>
      </header>
      <nav className="nav">
        {links.map((link) => (
          <NavLink key={link.to} to={link.to} end={link.to === "/"}>
            {link.label}
          </NavLink>
        ))}
      </nav>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
