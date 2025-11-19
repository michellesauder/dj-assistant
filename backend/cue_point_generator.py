import librosa
import numpy as np
from typing import List, Dict, Optional
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d

class CuePointGenerator:
    """AI-powered cue point generator for DJ tracks"""
    
    def __init__(self):
        self.tempo = None
        self.beats = None
        self.sr = None
        self.y = None
    
    def generate_cue_points(self, filepath: str) -> List[Dict]:
        """
        Generate intelligent cue points for a track
        
        Returns list of cue points with:
        - position (time in seconds)
        - type (intro, phrase, drop, breakdown, outro)
        - label (descriptive name)
        """
        # Load audio file
        self.y, self.sr = librosa.load(filepath, sr=22050)
        duration = librosa.get_duration(y=self.y, sr=self.sr)
        
        # Detect tempo and beats
        self.tempo, beats_frames = librosa.beat.beat_track(
            y=self.y, 
            sr=self.sr
        )
        
        # Convert beats to time positions
        beat_times = librosa.frames_to_time(beats_frames, sr=self.sr)
        self.beats = beat_times
        
        cue_points = []
        
        # 1. Detect intro (first 16-32 bars)
        intro_cue = self._detect_intro(beat_times, duration)
        if intro_cue:
            cue_points.append(intro_cue)
        
        # 2. Detect phrase boundaries (8, 16, 32 bar phrases)
        phrase_cues = self._detect_phrases(beat_times, duration)
        cue_points.extend(phrase_cues)
        
        # 3. Detect drops (energy increases)
        drop_cues = self._detect_drops()
        cue_points.extend(drop_cues)
        
        # 4. Detect breakdowns (energy decreases)
        breakdown_cues = self._detect_breakdowns()
        cue_points.extend(breakdown_cues)
        
        # 5. Detect outro (last 16-32 bars)
        outro_cue = self._detect_outro(beat_times, duration)
        if outro_cue:
            cue_points.append(outro_cue)
        
        # Sort by position and remove duplicates (within 0.5 seconds)
        cue_points = self._deduplicate_cue_points(cue_points)
        cue_points.sort(key=lambda x: x['position'])
        
        return cue_points
    
    def _detect_intro(self, beat_times: np.ndarray, duration: float) -> Optional[Dict]:
        """Detect the intro section (typically first 16-32 bars)"""
        if len(beat_times) < 32:
            return None
        
        # Intro is usually first 16 bars (4 beats per bar = 64 beats)
        intro_length = min(32 * 4, len(beat_times))  # 32 bars max
        intro_end = beat_times[min(intro_length - 1, len(beat_times) - 1)]
        
        return {
            'position': 0.0,
            'type': 'intro',
            'label': 'Intro'
        }
    
    def _detect_phrases(self, beat_times: np.ndarray, duration: float) -> List[Dict]:
        """Detect phrase boundaries (typically every 8, 16, or 32 bars)"""
        phrases = []
        bars_per_phrase = 16  # 16-bar phrases are common in electronic music
        beats_per_bar = 4
        
        # Calculate bar positions
        bars = []
        for i in range(0, len(beat_times), beats_per_bar):
            if i < len(beat_times):
                bars.append(beat_times[i])
        
        # Mark every N bars as a phrase boundary
        for i in range(bars_per_phrase, len(bars), bars_per_phrase):
            position = bars[i]
            
            # Skip if too close to start/end (those are handled separately)
            if position < 10 or position > duration - 10:
                continue
            
            phrases.append({
                'position': float(position),
                'type': 'phrase',
                'label': f'{i // bars_per_phrase} Bar Phrase'
            })
        
        return phrases
    
    def _detect_drops(self) -> List[Dict]:
        """Detect drops by analyzing energy changes"""
        drops = []
        
        # Calculate RMS energy over time
        frame_length = 2048
        hop_length = 512
        rms = librosa.feature.rms(y=self.y, frame_length=frame_length, hop_length=hop_length)[0]
        rms_times = librosa.frames_to_time(np.arange(len(rms)), sr=self.sr, hop_length=hop_length)
        
        # Smooth the energy curve
        rms_smooth = gaussian_filter1d(rms, sigma=10)
        
        # Find energy increases (drops)
        # Calculate gradient
        gradient = np.gradient(rms_smooth)
        
        # Find peaks in gradient (sudden energy increases)
        peaks, properties = find_peaks(
            gradient, 
            height=np.percentile(gradient, 75),
            distance=int(self.sr / hop_length) * 4  # Minimum 4 seconds apart
        )
        
        for peak in peaks:
            position = float(rms_times[peak])
            
            # Skip very beginning and end
            duration = librosa.get_duration(y=self.y, sr=self.sr)
            if position < 5 or position > duration - 5:
                continue
            
            drops.append({
                'position': position,
                'type': 'drop',
                'label': 'Drop'
            })
        
        return drops
    
    def _detect_breakdowns(self) -> List[Dict]:
        """Detect breakdowns by analyzing energy decreases"""
        breakdowns = []
        
        # Calculate RMS energy
        frame_length = 2048
        hop_length = 512
        rms = librosa.feature.rms(y=self.y, frame_length=frame_length, hop_length=hop_length)[0]
        rms_times = librosa.frames_to_time(np.arange(len(rms)), sr=self.sr, hop_length=hop_length)
        
        # Smooth the energy curve
        rms_smooth = gaussian_filter1d(rms, sigma=10)
        
        # Find energy decreases (breakdowns)
        gradient = np.gradient(rms_smooth)
        
        # Find valleys in gradient (sudden energy decreases)
        valleys, properties = find_peaks(
            -gradient,  # Invert to find valleys
            height=np.percentile(-gradient, 75),
            distance=int(self.sr / hop_length) * 4  # Minimum 4 seconds apart
        )
        
        for valley in valleys:
            position = float(rms_times[valley])
            
            # Skip very beginning and end
            duration = librosa.get_duration(y=self.y, sr=self.sr)
            if position < 5 or position > duration - 5:
                continue
            
            breakdowns.append({
                'position': position,
                'type': 'breakdown',
                'label': 'Breakdown'
            })
        
        return breakdowns
    
    def _detect_outro(self, beat_times: np.ndarray, duration: float) -> Optional[Dict]:
        """Detect the outro section (typically last 16-32 bars)"""
        if len(beat_times) < 32:
            return None
        
        # Outro is usually last 16 bars
        outro_length = 32 * 4  # 32 bars
        outro_start_idx = max(0, len(beat_times) - outro_length)
        outro_start = beat_times[outro_start_idx]
        
        return {
            'position': float(outro_start),
            'type': 'outro',
            'label': 'Outro'
        }
    
    def _deduplicate_cue_points(self, cue_points: List[Dict]) -> List[Dict]:
        """Remove cue points that are too close together (within 0.5 seconds)"""
        if not cue_points:
            return []
        
        # Sort by position
        sorted_points = sorted(cue_points, key=lambda x: x['position'])
        deduplicated = [sorted_points[0]]
        
        for point in sorted_points[1:]:
            last_position = deduplicated[-1]['position']
            if point['position'] - last_position > 0.5:  # At least 0.5 seconds apart
                deduplicated.append(point)
        
        return deduplicated

