export const queryKeys = {
  stations: {
    all: ['stations'] as const,
    byId: (id: number) => ['stations', id] as const,
  },
  trains: {
    live: ['trains', 'live'] as const,
  },
  predictions: {
    hourly: (date?: string) => ['predictions', 'hourly', date ?? 'today'] as const,
  },
  alerts: {
    active:   ['alerts', 'active'] as const,
    resolved: ['alerts', 'resolved'] as const,
  },
};
