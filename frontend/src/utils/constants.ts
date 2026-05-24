/** Ordered list of all 25 Blue Line stations — sequence_order 0–24.
 *  Source: API_CONTRACTS.md STATION REFERENCE table — do not modify. */
export const BLUE_LINE_STATIONS: string[] = [
  'Aluva',
  'Pulinchodu',
  'Companypady',
  'Ambattukavu',
  'Muttom',
  'Kalamassery',
  'Cochin University',
  'Pathadipalam',
  'Edapally',
  'Changampuzha Park',
  'Palarivattom',
  'JLN Stadium',
  'Kaloor',
  'Town Hall',
  'M.G Road',
  "Maharaja's College",
  'Ernakulam South',
  'Kadavanthra',
  'Elamkulam',
  'Vyttila',
  'Thaikoodam',
  'Petta',
  'Vadakkekotta',
  'SN Junction',
  'Tripunithura Terminal',
];

export const QUERY_STALE_TIME = 30_000;         // 30 s
export const TRAINS_REFETCH_INTERVAL = 10_000;  // 10 s
export const PREDICTIONS_STALE_TIME = 5 * 60_000; // 5 min
