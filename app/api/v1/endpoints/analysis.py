"""Audio analysis endpoints"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.schemas import AudioAnalysisResponse, ErrorResponse
from app.services.audio_analyzer import AudioAnalyzer
import librosa
import tempfile
import os

router = APIRouter()


@router.post(
    "/",
    response_model=AudioAnalysisResponse,
    summary="Analyze audio file",
    description="Analyze audio file without transcription"
)
async def analyze_audio(
    file: UploadFile = File(..., description="Audio file to analyze")
):
    """Analyze audio file characteristics"""
    
    analyzer = AudioAnalyzer()
    
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        # Load and analyze audio
        audio, sr = librosa.load(tmp_path, sr=44100, mono=True)
        analysis = await analyzer.analyze(audio, sr)
        return analysis
    
    finally:
        # Clean up
        if os.path.exists(tmp_path):
            os.remove(tmp_path)