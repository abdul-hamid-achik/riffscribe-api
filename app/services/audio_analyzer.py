"""Audio analysis service"""

import numpy as np
import librosa
from typing import List, Dict, Any, Optional
import logging

from app.models.schemas import AudioAnalysisResponse, Complexity

logger = logging.getLogger(__name__)


class AudioAnalyzer:
    """Service for analyzing audio characteristics"""
    
    async def analyze(self, audio: np.ndarray, sr: int) -> AudioAnalysisResponse:
        """
        Analyze audio to extract musical features
        
        Args:
            audio: Audio signal as numpy array
            sr: Sample rate
        
        Returns:
            AudioAnalysisResponse with analysis results
        """
        
        # Calculate duration
        duration = len(audio) / sr
        
        # Estimate tempo
        tempo = self._estimate_tempo(audio, sr)
        
        # Estimate key
        key = self._estimate_key(audio, sr)
        
        # Detect complexity
        complexity = self._estimate_complexity(audio, sr)
        
        # Detect instruments (simplified)
        instruments = self._detect_instruments(audio, sr)
        
        return AudioAnalysisResponse(
            duration=duration,
            sample_rate=sr,
            channels=1,  # Mono
            tempo=tempo,
            key=key,
            complexity=complexity,
            instruments=instruments,
        )
    
    def _estimate_tempo(self, audio: np.ndarray, sr: int) -> int:
        """Estimate tempo using librosa"""
        try:
            tempo, _ = librosa.beat.beat_track(y=audio, sr=sr)
            return int(tempo)
        except Exception as e:
            logger.warning(f"Failed to estimate tempo: {e}")
            return 120  # Default tempo
    
    def _estimate_key(self, audio: np.ndarray, sr: int) -> str:
        """Estimate musical key"""
        try:
            # Extract chroma features
            chroma = librosa.feature.chroma_stft(y=audio, sr=sr)
            
            # Calculate mean chroma vector
            chroma_mean = np.mean(chroma, axis=1)
            
            # Find dominant pitch class
            pitch_classes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
            dominant_pitch = pitch_classes[np.argmax(chroma_mean)]
            
            # Simple major/minor detection based on third
            major_third_idx = (np.argmax(chroma_mean) + 4) % 12
            minor_third_idx = (np.argmax(chroma_mean) + 3) % 12
            
            if chroma_mean[major_third_idx] > chroma_mean[minor_third_idx]:
                return f"{dominant_pitch} major"
            else:
                return f"{dominant_pitch} minor"
                
        except Exception as e:
            logger.warning(f"Failed to estimate key: {e}")
            return "Unknown"
    
    def _estimate_complexity(self, audio: np.ndarray, sr: int) -> Complexity:
        """Estimate audio complexity"""
        try:
            # Calculate spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=sr)[0]
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)[0]
            zero_crossing_rate = librosa.feature.zero_crossing_rate(audio)[0]
            
            # Calculate complexity score
            complexity_score = 0
            
            # High spectral centroid variance = more complex
            if np.std(spectral_centroids) > 1000:
                complexity_score += 1
            
            # High zero crossing rate variance = more complex
            if np.std(zero_crossing_rate) > 0.05:
                complexity_score += 1
            
            # Wide frequency range = more complex
            freq_range = np.max(spectral_rolloff) - np.min(spectral_rolloff)
            if freq_range > 5000:
                complexity_score += 1
            
            # Map score to complexity level
            if complexity_score <= 1:
                return Complexity.SIMPLE
            elif complexity_score == 2:
                return Complexity.MODERATE
            else:
                return Complexity.COMPLEX
                
        except Exception as e:
            logger.warning(f"Failed to estimate complexity: {e}")
            return Complexity.MODERATE
    
    def _detect_instruments(self, audio: np.ndarray, sr: int) -> List[str]:
        """Detect instruments in audio (simplified)"""
        instruments = []
        
        try:
            # Extract features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=sr)[0]
            mean_centroid = np.mean(spectral_centroids)
            
            # Simple frequency-based detection
            if mean_centroid < 500:  # Low frequencies
                instruments.append("Bass")
            
            if 500 <= mean_centroid <= 2000:  # Mid frequencies
                instruments.append("Electric Guitar")
            
            if mean_centroid > 2000:  # High frequencies
                instruments.append("Lead Guitar")
            
            # Check for percussive elements
            onset_env = librosa.onset.onset_strength(y=audio, sr=sr)
            if np.std(onset_env) > 0.5:
                instruments.append("Drums")
            
            # Default to guitar if nothing detected
            if not instruments:
                instruments = ["Electric Guitar"]
                
        except Exception as e:
            logger.warning(f"Failed to detect instruments: {e}")
            instruments = ["Electric Guitar"]
        
        return instruments