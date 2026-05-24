/** Format minutes into human-readable duration. */
export function formatDuration(minutes: number): string {
  if (minutes < 60) return `${minutes} min`;
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return m > 0 ? `${h}h ${m}m` : `${h}h`;
}

/** Format fare in Indian Rupees. */
export function formatFare(rupees: number): string {
  return `₹${rupees}`;
}

/** Format hour (0–23) to 12-hour AM/PM label. */
export function formatHour(hour: number): string {
  if (hour === 0) return '12 AM';
  if (hour === 12) return '12 PM';
  return hour < 12 ? `${hour} AM` : `${hour - 12} PM`;
}

/** Pad number with leading zero. */
export function pad2(n: number): string {
  return String(n).padStart(2, '0');
}

/** Get current time as HH:MM string. */
export function currentTimeString(): string {
  const now = new Date();
  return `${pad2(now.getHours())}:${pad2(now.getMinutes())}`;
}
