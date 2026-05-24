import { useEffect, useRef } from 'react';
import { useTrainStore } from '@/store/useTrainStore';
import type { LiveTrain } from '@/types/train.types';

const WS_BASE = import.meta.env.VITE_WS_URL ?? 'ws://localhost:8000/ws';

// Backend event shapes (from websocket/events.py)
type TrainPositionData = {
  train_id: string;
  station: string | null;
  direction: string;
  occupancy: number;
  status: string;
  progress: number;
};

type WsTrainPositionsEvent = { event: 'train_positions'; data: TrainPositionData[]; timestamp: string };
type WsHeartbeatEvent     = { event: 'heartbeat'; timestamp: string };
type WsConnectedEvent     = { event: 'connected'; channel: string; timestamp: string };
type WsMessage = WsTrainPositionsEvent | WsHeartbeatEvent | WsConnectedEvent;

/** Manages a single WebSocket connection to /ws/live-trains for real-time train updates. */
export function useWebSocket(enabled = true) {
  const wsRef   = useRef<WebSocket | null>(null);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const { setTrains, setWsConnected } = useTrainStore();

  useEffect(() => {
    if (!enabled) return;
    let cancelled = false;

    function connect() {
      if (cancelled) return;
      const ws = new WebSocket(`${WS_BASE}/live-trains`);
      wsRef.current = ws;

      ws.onopen = () => setWsConnected(true);

      ws.onmessage = (event: MessageEvent<string>) => {
        try {
          const msg = JSON.parse(event.data) as WsMessage;
          if (msg.event === 'train_positions') {
            const trains: LiveTrain[] = msg.data.map(t => ({
              train_id:  t.train_id,
              station:   t.station,
              direction: t.direction as LiveTrain['direction'],
              occupancy: t.occupancy,
              status:    t.status as LiveTrain['status'],
            }));
            setTrains(trains);
          }
        } catch {
          // Silently ignore malformed messages
        }
      };

      ws.onclose = () => {
        setWsConnected(false);
        if (!cancelled) {
          timerRef.current = setTimeout(connect, 5_000);
        }
      };

      ws.onerror = () => ws.close();
    }

    connect();

    return () => {
      cancelled = true;
      if (timerRef.current) clearTimeout(timerRef.current);
      wsRef.current?.close();
    };
  }, [enabled, setTrains, setWsConnected]);
}
