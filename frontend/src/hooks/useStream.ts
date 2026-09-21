import { useEffect, useRef, useState } from "react";

import { websocketUrl } from "../services/api";
import type { IngestResponse } from "../types/api";

export interface StreamState {
  connected: boolean;
  mode: string;
  last: IngestResponse | null;
  events: IngestResponse[];
}

export function useStream(): StreamState {
  const [connected, setConnected] = useState(false);
  const [mode, setMode] = useState("Simulated Real-Time Stream");
  const [last, setLast] = useState<IngestResponse | null>(null);
  const [events, setEvents] = useState<IngestResponse[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const ws = new WebSocket(websocketUrl());
    wsRef.current = ws;
    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data) as {
        type: string;
        payload: IngestResponse & { mode?: string; status?: string };
      };
      if (message.payload?.mode) setMode(message.payload.mode);
      if (message.type === "observation") {
        setLast(message.payload);
        setEvents((prev) => [...prev.slice(-400), message.payload]);
      }
    };
    return () => {
      ws.close();
    };
  }, []);

  return { connected, mode, last, events };
}
