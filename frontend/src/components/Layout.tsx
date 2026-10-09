import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";

import { api } from "../services/api";
import { formatClockUtc } from "../utils/format";
import { dataSourceDetail, dataSourceKind, dataSourceLabel } from "../utils/station";
import { readLiveStation } from "../utils/liveStation";
import { StatusPill } from "./StatusPill";

const links = [
  { to: "/", label: "Overview" },
  { to: "/live", label: "Live Monitor" },
  { to: "/anomalies", label: "Anomaly Explorer" },
  { to: "/sensor-health", label: "Sensor Health" },
  { to: "/evaluation", label: "Evaluation" },
  { to: "/about", label: "Methodology" },
];

export function Layout() {
  const [clock, setClock] = useState(() => formatClockUtc());
  const [apiOk, setApiOk] = useState<boolean | null>(null);
  const [station, setStation] = useState<string | null>(() => readLiveStation());

  useEffect(() => {
    const tick = window.setInterval(() => setClock(formatClockUtc()), 1000);
    return () => window.clearInterval(tick);
  }, []);

  useEffect(() => {
    let cancelled = false;
    async function ping() {
      try {
        const health = await api.health();
        if (!cancelled) setApiOk(health.status === "ok");
      } catch {
        if (!cancelled) setApiOk(false);
      }
    }
    void ping();
    const id = window.setInterval(() => void ping(), 30_000);
    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, []);

  useEffect(() => {
    const sync = () => setStation(readLiveStation());
    window.addEventListener("skyguard-session", sync);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener("skyguard-session", sync);
      window.removeEventListener("storage", sync);
    };
  }, []);

  const source = dataSourceKind(station);
  const location = useLocation();

  return (
    <>
      <div className="sky" aria-hidden="true">
        <svg className="sky-clouds sky-clouds-a" viewBox="0 0 1200 280" preserveAspectRatio="xMidYMin slice">
          <ellipse cx="180" cy="92" rx="140" ry="36" fill="#fff" />
          <ellipse cx="280" cy="80" rx="90" ry="28" fill="#fff" />
          <ellipse cx="760" cy="86" rx="110" ry="26" fill="#fff" />
        </svg>
        <svg className="sky-clouds sky-clouds-b" viewBox="0 0 1200 280" preserveAspectRatio="xMidYMin slice">
          <ellipse cx="620" cy="70" rx="160" ry="34" fill="#fff" />
          <ellipse cx="1040" cy="64" rx="150" ry="32" fill="#fff" />
        </svg>
      </div>
      <div className="app-frame">
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="SkyGuard AI home">
          <img className="brand-logo" src="/skyguard-logo.png?v=user" alt="SkyGuard AI" />
          <span className="brand-name">SkyGuard AI</span>
        </a>
        <div className="topbar-meta">
          <time className="clock" dateTime={new Date().toISOString()}>
            {clock}
          </time>
          <StatusPill
            label={apiOk === null ? "API…" : apiOk ? "API online" : "API offline"}
            tone={apiOk ? "ok" : "warn"}
          />
          <span className="source-badge">{dataSourceLabel(source)}</span>
        </div>
      </header>
      <nav className="nav" aria-label="Primary">
        {links.map((link) => (
          <NavLink key={link.to} to={link.to} end={link.to === "/"}>
            {link.label}
          </NavLink>
        ))}
      </nav>
      <main className="content" key={location.pathname}>
        <Outlet />
      </main>
      <footer className="app-footer">{dataSourceDetail(source)}</footer>
    </div>
      </div>
    </>
  );
}
