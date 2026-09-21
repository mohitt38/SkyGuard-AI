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
      <header className="masthead">
        <a className="brand" href="/" aria-label="SkyGuard AI home">
          <img className="brand-logo" src="/skyguard-logo.png?v=user" alt="SkyGuard AI" />
        </a>
        <h1 className="sr-only">SkyGuard AI</h1>
        <div className="masthead-meta">
          <span className="chip">Temperature</span>
          <span className="chip">Pressure</span>
          <span className="chip">Relative humidity</span>
        </div>
      </header>
      <nav className="nav" aria-label="Primary">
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
