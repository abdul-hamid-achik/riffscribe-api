"""Note detection service"""

import numpy as np
import librosa
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class NoteDetector:
    """Service for detecting notes from audio"""
    
    async def detect_notes(self, audio: np.ndarray, sr: int) -> List[Dict]:
        """
        Detect notes from audio signal
        
        Returns list of detected notes with pitch, timing, and velocity
        """
        
        notes = []
        
        # Simple onset detection
        onset_frames = librosa.onset.onset_detect(y=audio, sr=sr)
        onset_times = librosa.frames_to_time(onset_frames, sr=sr)
        
        # For each onset, detect pitch
        for i, onset_time in enumerate(onset_times):
            # Get audio segment around onset
            start_sample = int(onset_time * sr)
            end_sample = min(start_sample + sr // 4, len(audio))  # 250ms window
            
            if start_sample < len(audio):
                segment = audio[start_sample:end_sample]
                
                # Detect pitch using autocorrelation
                pitch = self._detect_pitch(segment, sr)
                
                if pitch > 0:
                    # Calculate duration (time to next onset or 0.5s)
                    if i < len(onset_times) - 1:
                        duration = onset_times[i + 1] - onset_time
                    else:
                        duration = 0.5
                    
                    notes.append({
                        "pitch": pitch,
                        "start_time": onset_time,
                        "duration": duration,
                        "velocity": 80  # Default velocity
                    })
        
        return notes
    
    def _detect_pitch(self, segment: np.ndarray, sr: int) -> int:
        """Detect pitch of audio segment (returns MIDI note number)"""
        
        # Simple autocorrelation-based pitch detection
        if len(segment) < 512:
            return 0
        
        # Calculate autocorrelation
        result = np.correlate(segment, segment, mode='full')
        result = result[len(result) // 2:]
        
        # Find first peak after zero
        d = np.diff(result)
        start = 20  # Minimum lag
        peak = start + np.argmax(result[start:512])
        
        if peak > 0 and result[peak] > 0.3 * result[0]:
            # Convert to frequency
            frequency = sr / peak
            
            # Convert to MIDI note
            if frequency > 0:
                midi_note = 69 + 12 * np.log2(frequency / 440)
                return int(np.round(midi_note))
        
        return 0