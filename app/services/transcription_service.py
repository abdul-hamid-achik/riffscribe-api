"""Audio transcription service"""

import numpy as np
import librosa
import logging
from typing import Dict, List, Optional, Any
import asyncio

from app.services.audio_analyzer import AudioAnalyzer
from app.services.note_detector import NoteDetector
from app.services.guitar_mapper import GuitarMapper
from app.models.schemas import AudioAnalysisResponse, GuitarNote, Complexity

logger = logging.getLogger(__name__)


class TranscriptionService:
    """Service for transcribing audio to guitar tabs"""
    
    def __init__(self):
        self.audio_analyzer = AudioAnalyzer()
        self.note_detector = NoteDetector()
        self.guitar_mapper = GuitarMapper()
    
    async def process_audio(
        self,
        file_path: str,
        analyze_only: bool = False,
        include_analysis: bool = True,
        format: str = "musicxml"
    ) -> Dict[str, Any]:
        """
        Process audio file for transcription
        
        Args:
            file_path: Path to audio file
            analyze_only: Only perform analysis without transcription
            include_analysis: Include analysis in response
            format: Export format
        
        Returns:
            Dictionary containing analysis and/or transcription results
        """
        
        result = {}
        
        try:
            # Load audio file
            logger.info(f"Loading audio file: {file_path}")
            audio, sr = librosa.load(file_path, sr=44100, mono=True)
            
            # Perform audio analysis if requested
            if include_analysis or analyze_only:
                logger.info("Analyzing audio...")
                analysis = await self.audio_analyzer.analyze(audio, sr)
                result["analysis"] = analysis
            
            # Stop here if only analysis is requested
            if analyze_only:
                return result
            
            # Detect notes from audio
            logger.info("Detecting notes...")
            notes = await self.note_detector.detect_notes(audio, sr)
            
            # Map notes to guitar strings and frets
            logger.info("Mapping to guitar tabs...")
            guitar_notes = await self.guitar_mapper.map_to_guitar(notes)
            
            result["notes"] = guitar_notes
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing audio: {str(e)}")
            raise