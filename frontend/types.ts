export interface CuePoint {
  position: number;
  type: 'intro' | 'phrase' | 'drop' | 'breakdown' | 'outro' | 'other';
  label: string;
}

export interface AnalysisResult {
  filename: string;
  duration: number;
  cue_points: CuePoint[];
  bpm?: number | null;
}

