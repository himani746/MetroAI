import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { LiveTrain } from '@/types/train.types';

interface ApprovalSlot {
  hour: number;          // clock hour this approval covers (0-23)
  headway: number;       // approved headway in minutes
  trainsRequired: number; // number of trains approved for this slot
  approvedAt: string;    // ISO string
  approvedBy: string;
}

interface TrainState {
  trains: LiveTrain[];
  wsConnected: boolean;
  lastUpdated: Date | null;
  approvedHeadway: number | null;
  approvedTrainCount: number | null;
  currentApproval: ApprovalSlot | null;  // the active approval slot
  setTrains: (trains: LiveTrain[]) => void;
  setWsConnected: (connected: boolean) => void;
  setApprovedHeadway: (headway: number | null) => void;
  setApprovedTrainCount: (count: number | null) => void;
  setCurrentApproval: (slot: ApprovalSlot | null) => void;
}

export const useTrainStore = create<TrainState>()(
  persist(
    (set) => ({
      trains: [],
      wsConnected: false,
      lastUpdated: null,
      approvedHeadway: null,
      approvedTrainCount: null,
      currentApproval: null,
      setTrains: (trains) => set({ trains, lastUpdated: new Date() }),
      setWsConnected: (wsConnected) => set({ wsConnected }),
      setApprovedHeadway: (approvedHeadway) => set({ approvedHeadway }),
      setApprovedTrainCount: (approvedTrainCount) => set({ approvedTrainCount }),
      setCurrentApproval: (currentApproval) => set({ currentApproval }),
    }),
    {
      name: 'kochi-metro-approval',
      // Only persist the approval slot — not live train data
      partialize: (state) => ({
        approvedHeadway: state.approvedHeadway,
        approvedTrainCount: state.approvedTrainCount,
        currentApproval: state.currentApproval,
      }),
    }
  )
);
