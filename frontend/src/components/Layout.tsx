import { NavLink, Outlet } from "react-router-dom";

const links = [
  { to: "/", label: "Overview" },
  { to: "/live", label: "Live Monitor" },
  { to: "/anomalies", label: "Anomaly Explorer" },
  { to: "/health", label: "Sensor Health" },
  { to: "/evaluation", label: "Evaluation" },
  { to: "/about", label: "Methodology" },
];

export function Layout() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">SIH 2026 · PS 26073</p>
          <h1>SkyGuard AI</h1>
        </div>
        <p className="topbar-note">Synthetic demonstration data · not official IMD observations</p>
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
