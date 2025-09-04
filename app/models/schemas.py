"""Pydantic schemas for API models"""

from pydantic import BaseModel, Field, UUID4
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class TranscriptionStatus(str, Enum):
    """Transcription status enum"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ExportFormat(str, Enum):
    """Export format enum"""
    MUSICXML = "musicxml"
    GP5 = "gp5"
    MIDI = "midi"
    ASCII = "ascii"
    PDF = "pdf"


class Complexity(str, Enum):
    """Audio complexity enum"""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


class AudioAnalysisResponse(BaseModel):
    """Audio analysis result"""
    duration: float = Field(..., description="Duration in seconds")
    sample_rate: int = Field(..., description="Sample rate in Hz")
    channels: int = Field(..., description="Number of audio channels")
    tempo: Optional[int] = Field(None, description="Estimated tempo in BPM")
    key: Optional[str] = Field(None, description="Estimated musical key")
    complexity: Complexity = Field(..., description="Audio complexity level")
    instruments: List[str] = Field(default_factory=list, description="Detected instruments")
    
    class Config:
        json_schema_extra = {
            "example": {
                "duration": 180.5,
                "sample_rate": 44100,
                "channels": 2,
                "tempo": 120,
                "key": "C major",
                "complexity": "moderate",
                "instruments": ["Electric Guitar", "Bass", "Drums"]
            }
        }


class GuitarNote(BaseModel):
    """Single guitar note representation"""
    string: int = Field(..., ge=0, le=5, description="Guitar string (0-5)")
    fret: int = Field(..., ge=0, le=24, description="Fret position")
    start_time: float = Field(..., description="Start time in seconds")
    duration: float = Field(..., description="Duration in seconds")
    velocity: int = Field(80, ge=0, le=127, description="Note velocity")
    
    class Config:
        json_schema_extra = {
            "example": {
                "string": 0,
                "fret": 3,
                "start_time": 1.5,
                "duration": 0.5,
                "velocity": 80
            }
        }


class TranscriptionRequest(BaseModel):
    """Transcription request parameters"""
    analyze_only: bool = Field(False, description="Only analyze audio without transcription")
    format: Optional[ExportFormat] = Field(ExportFormat.MUSICXML, description="Export format")
    include_analysis: bool = Field(True, description="Include audio analysis in response")
    tempo_hint: Optional[int] = Field(None, ge=30, le=300, description="Tempo hint in BPM")
    key_hint: Optional[str] = Field(None, description="Key signature hint")


class TranscriptionResponse(BaseModel):
    """Transcription response"""
    id: UUID4 = Field(..., description="Transcription ID")
    status: TranscriptionStatus = Field(..., description="Current status")
    filename: str = Field(..., description="Original filename")
    created_at: datetime = Field(..., description="Creation timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    analysis: Optional[AudioAnalysisResponse] = Field(None, description="Audio analysis")
    notes: Optional[List[GuitarNote]] = Field(None, description="Transcribed guitar notes")
    export_url: Optional[str] = Field(None, description="URL to download exported file")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "filename": "guitar_solo.mp3",
                "created_at": "2024-01-01T12:00:00",
                "completed_at": "2024-01-01T12:01:30",
                "analysis": {
                    "duration": 180.5,
                    "sample_rate": 44100,
                    "channels": 2,
                    "tempo": 120,
                    "key": "C major",
                    "complexity": "moderate",
                    "instruments": ["Electric Guitar"]
                },
                "export_url": "/api/v1/export/550e8400-e29b-41d4-a716-446655440000/musicxml"
            }
        }


class ExportRequest(BaseModel):
    """Export request parameters"""
    transcription_id: UUID4 = Field(..., description="Transcription ID")
    format: ExportFormat = Field(..., description="Export format")
    include_metadata: bool = Field(True, description="Include metadata in export")


class ErrorResponse(BaseModel):
    """Error response"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Invalid audio file",
                "detail": "File format not supported. Supported formats: mp3, wav, flac"
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(..., description="Current timestamp")