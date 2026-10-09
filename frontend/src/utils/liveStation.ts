const LIVE_STATION_KEY = "skyguard.liveStation";

export function readLiveStation(): string | null {
  try {
    return localStorage.getItem(LIVE_STATION_KEY);
  } catch {
    return null;
  }
}

export function writeLiveStation(stationId: string) {
  try {
    localStorage.setItem(LIVE_STATION_KEY, stationId);
    window.dispatchEvent(new Event("skyguard-session"));
  } catch {
    /* ignore */
  }
}

export function isLiveStation(stationId: string | null | undefined): boolean {
  return Boolean(stationId?.startsWith("LIVE_"));
}
