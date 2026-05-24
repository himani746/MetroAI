import { QueryClient } from '@tanstack/react-query';
import { QUERY_STALE_TIME } from '@/utils/constants';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: QUERY_STALE_TIME,
      retry: (failureCount, error) => {
        // Don't retry on 4xx errors (auth/validation)
        if (error instanceof Error) {
          const msg = error.message.toLowerCase();
          if (msg.includes('401') || msg.includes('403') ||
              msg.includes('not authenticated') || msg.includes('forbidden')) return false;
        }
        return failureCount < 2;
      },
      refetchOnWindowFocus: false,
    },
    mutations: {
      retry: 0,
    },
  },
});
