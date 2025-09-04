"""Transcription API endpoints"""

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends
from fastapi.responses import JSONResponse
from typing import Optional
import uuid
import os
import tempfile
import logging

from app.models.schemas import (
    TranscriptionRequest,
    TranscriptionResponse,
    TranscriptionStatus,
    ErrorResponse,
)
from app.services.transcription_service import TranscriptionService
from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# In-memory storage for demo (use Redis/DB in production)
transcriptions = {}


@router.post(
    "/",
    response_model=TranscriptionResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request"},
        413: {"model": ErrorResponse, "description": "File too large"},
        415: {"model": ErrorResponse, "description": "Unsupported media type"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Transcribe audio to guitar tabs",
    description="Upload an audio file to transcribe it to guitar tablature",
)
async def create_transcription(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(..., description="Audio file to transcribe"),
    analyze_only: bool = False,
    include_analysis: bool = True,
    format: Optional[str] = "musicxml",
):
    """
    Create a new transcription from an audio file.
    
    Supports the following audio formats:
    - MP3
    - WAV
    - FLAC
    - OGG
    - M4A
    - AAC
    
    The transcription process includes:
    1. Audio analysis (tempo, key, instruments)
    2. Note detection and conversion to MIDI
    3. Guitar tab generation with playable fingerings
    4. Export to various formats
    """
    
    # Validate file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_AUDIO_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file format. Allowed: {', '.join(settings.ALLOWED_AUDIO_EXTENSIONS)}"
        )
    
    # Check file size
    if file.size and file.size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / 1024 / 1024:.0f}MB"
        )
    
    # Create transcription ID
    transcription_id = str(uuid.uuid4())
    
    # Save file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_path = tmp_file.name
    
    # Create initial transcription response
    transcription = TranscriptionResponse(
        id=transcription_id,
        status=TranscriptionStatus.PENDING,
        filename=file.filename,
        created_at=datetime.utcnow(),
        completed_at=None,
        analysis=None,
        notes=None,
        export_url=None,
        error_message=None,
    )
    
    # Store in memory
    transcriptions[transcription_id] = transcription
    
    # Start processing in background
    background_tasks.add_task(
        process_transcription,
        transcription_id,
        tmp_path,
        analyze_only,
        include_analysis,
        format
    )
    
    return transcription


async def process_transcription(
    transcription_id: str,
    file_path: str,
    analyze_only: bool,
    include_analysis: bool,
    format: str,
):
    """Process transcription in background"""
    try:
        # Update status
        transcriptions[transcription_id].status = TranscriptionStatus.PROCESSING
        
        # Initialize service
        service = TranscriptionService()
        
        # Process the audio
        result = await service.process_audio(
            file_path,
            analyze_only=analyze_only,
            include_analysis=include_analysis,
            format=format
        )
        
        # Update transcription
        transcriptions[transcription_id].status = TranscriptionStatus.COMPLETED
        transcriptions[transcription_id].completed_at = datetime.utcnow()
        transcriptions[transcription_id].analysis = result.get("analysis")
        transcriptions[transcription_id].notes = result.get("notes")
        transcriptions[transcription_id].export_url = f"/api/v1/export/{transcription_id}/{format}"
        
    except Exception as e:
        logger.error(f"Transcription failed for {transcription_id}: {str(e)}")
        transcriptions[transcription_id].status = TranscriptionStatus.FAILED
        transcriptions[transcription_id].error_message = str(e)
    
    finally:
        # Clean up temp file
        if os.path.exists(file_path):
            os.remove(file_path)


@router.get(
    "/{transcription_id}",
    response_model=TranscriptionResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Transcription not found"},
    },
    summary="Get transcription status",
    description="Retrieve the current status and results of a transcription",
)
async def get_transcription(transcription_id: str):
    """Get transcription by ID"""
    
    if transcription_id not in transcriptions:
        raise HTTPException(
            status_code=404,
            detail="Transcription not found"
        )
    
    return transcriptions[transcription_id]


@router.get(
    "/",
    response_model=list[TranscriptionResponse],
    summary="List all transcriptions",
    description="Get a list of all transcriptions (for demo purposes)",
)
async def list_transcriptions():
    """List all transcriptions"""
    return list(transcriptions.values())


@router.delete(
    "/{transcription_id}",
    summary="Delete transcription",
    description="Delete a transcription and its associated data",
)
async def delete_transcription(transcription_id: str):
    """Delete transcription by ID"""
    
    if transcription_id not in transcriptions:
        raise HTTPException(
            status_code=404,
            detail="Transcription not found"
        )
    
    del transcriptions[transcription_id]
    return {"message": "Transcription deleted successfully"}


# Import datetime at the top of the file
from datetime import datetime