import { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation } from "react-router-dom";

import { api } from "../services/api";
import { formatClockUtc } from "../utils/format";
import { dataSourceKind, dataSourceLabel } from "../utils/station";
import { readLiveStation } from "../utils/liveStation";
import { ErrorBoundary } from "./ErrorBoundary";
import { Icon } from "./Icon";

const links = [
  { to: "/", label: "Home" },
  { to: "/live", label: "Live" },
  { to: "/anomalies", label: "Alerts" },
  { to: "/sensor-health", label: "Health" },
  { to: "/evaluation", label: "Scores" },
  { to: "/about", label: "How it works" },
];

export function Layout() {
  const [clock, setClock] = useState(() => formatClockUtc());
  const [apiOk, setApiOk] = useState<boolean | null>(null);
  const [station, setStation] = useState<string | null>(() => readLiveStation());
  const location = useLocation();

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

  return (
    <div className="dashboard relative font-body-md text-on-surface antialiased min-h-screen overflow-x-hidden">
      <div className="page-sky" aria-hidden="true" />
      <header className="dashboard-header sticky top-0 z-50 bg-white border-b border-border-subtle">
        <div className="h-[72px] px-3 sm:px-5 flex items-center justify-between gap-3">
          <Link className="flex items-center gap-2.5 min-w-0" to="/" aria-label="SkyGuard AI home">
            <img
              alt=""
              className="brand-logo"
              src="/skyguard-logo-tight.png?v=orig"
            />
            <div className="flex items-baseline gap-1 min-w-0">
              <span className="font-brand text-[20px] sm:text-[24px] font-extrabold tracking-[-0.04em] text-primary truncate">SkyGuard</span>
              <span className="font-brand text-[20px] sm:text-[24px] font-extrabold tracking-[-0.04em] text-secondary">AI</span>
            </div>
          </Link>
          <div className="flex items-center gap-2 shrink-0">
            <div className="hidden sm:flex items-center gap-1.5 text-[12px] font-label-numeric-sm text-on-surface bg-surface-container-low px-2 py-1 rounded-md border border-border-subtle">
              <Icon name="schedule" className="text-[14px] text-secondary" />
              <span>{clock}</span>
            </div>
            <div className="flex items-center gap-1.5 px-2 py-1 rounded-md bg-surface-container-low border border-border-subtle">
              <span className={`h-2 w-2 rounded-full ${apiOk ? "bg-success-green" : "bg-critical-red"}`} />
              <span className={`text-[11px] font-semibold ${apiOk ? "text-success-green" : "text-critical-red"}`}>
                {apiOk === null ? "…" : apiOk ? "Online" : "Offline"}
              </span>
            </div>
            <div className="hidden lg:flex items-center gap-1 px-2 py-1 rounded-md bg-primary-fixed text-on-primary-fixed border border-border-subtle text-[11px] font-semibold">
              <Icon name="sensors" className="text-[14px]" />
              <span>{dataSourceLabel(source)}</span>
            </div>
          </div>
        </div>
        <nav className="h-11 px-3 sm:px-5 flex items-center gap-1 overflow-x-auto no-scrollbar" aria-label="Main pages">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              end={link.to === "/"}
              className={({ isActive }) =>
                isActive
                  ? "shrink-0 px-3 h-8 leading-8 rounded-md bg-primary-container text-on-primary font-semibold text-[13px] whitespace-nowrap"
                  : "shrink-0 px-3 h-8 leading-8 rounded-md text-on-surface-variant text-[13px] font-medium hover:bg-surface-container-high whitespace-nowrap"
              }
            >
              {link.label}
            </NavLink>
          ))}
        </nav>
      </header>

      <main className="relative z-10 w-full px-3 sm:px-5 pt-4 pb-8">
        <ErrorBoundary key={location.pathname}>
          <Outlet />
        </ErrorBoundary>
      </main>
    </div>
  );
}
