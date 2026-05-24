/** Matches GET /stations response item exactly */
export interface Station {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
  sequence_order: number;  // 0 = Aluva, 24 = Tripunithura Terminal
  is_active: boolean;
  created_at: string;
}
