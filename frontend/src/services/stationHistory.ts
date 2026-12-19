import { openDB, type DBSchema, type IDBPDatabase } from "idb";
import type { AnomalyEvent, IngestResponse, Observation, SensorHealth } from "../types/api";

interface HistoryDatabase extends DBSchema {
  readings: { key: [string, string]; value: Observation; indexes: { station: string } };
  alerts: { key: [string, string]; value: AnomalyEvent; indexes: { station: string } };
  health: { key: string; value: SensorHealth };
}

let connection: Promise<IDBPDatabase<HistoryDatabase> | null> | undefined;

function database() {
  connection ??= openDB<HistoryDatabase>("skyguard-station-history", 1, {
    upgrade(db) {
      for (const store of ["readings", "alerts"] as const) {
        db.createObjectStore(store, { keyPath: ["station_id", "timestamp"] }).createIndex("station", "station_id");
      }
      db.createObjectStore("health", { keyPath: "station_id" });
    },
  }).catch(() => null);
  return connection;
}

export function readingKey(row: { station_id: string; timestamp: string }) {
  return JSON.stringify([row.station_id, row.timestamp]);
}

export async function remember(result: IngestResponse) {
  try {
    const db = await database();
    if (!db) return result;
    const tx = db.transaction(["readings", "alerts", "health"], "readwrite");
    for (const row of result.recent_observations ?? [result.observation]) tx.objectStore("readings").put(row);
    for (const event of result.recent_anomalies ?? (result.anomaly ? [result.anomaly] : [])) tx.objectStore("alerts").put(event);
    if (result.sensor_health) tx.objectStore("health").put(result.sensor_health);
    await tx.done;
  } catch {
    // A browser with storage disabled can still display the API response.
  }
  return result;
}

export async function savedStations() {
  return (await (await database())?.getAllKeys("health")) ?? [];
}

export async function savedHealth(station: string) {
  return (await database())?.get("health", station);
}

export async function savedReadings(station?: string): Promise<Observation[]> {
  const db = await database();
  if (!db) return [];
  return station ? db.getAllFromIndex("readings", "station", station) : db.getAll("readings");
}

export async function savedAlerts(station?: string): Promise<AnomalyEvent[]> {
  const db = await database();
  if (!db) return [];
  return station ? db.getAllFromIndex("alerts", "station", station) : db.getAll("alerts");
}

export function mergeHistory<T extends { station_id: string; timestamp: string }>(
  remote: { items: T[]; total: number }, saved: T[], limit: number,
) {
  const byReading = new Map<string, T>();
  for (const item of [...saved, ...remote.items]) byReading.set(readingKey(item), item);
  const items = [...byReading.values()].sort((a, b) => Date.parse(b.timestamp) - Date.parse(a.timestamp));
  return { items: items.slice(0, limit), total: Math.max(remote.total, items.length) };
}
