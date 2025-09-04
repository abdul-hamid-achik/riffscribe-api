"""Export endpoints"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
from app.models.schemas import ExportFormat, GuitarNote
from app.services.export_service import ExportService
import json
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


def get_export_service() -> ExportService:
    """Dependency to get export service"""
    return ExportService()


@router.get(
    "/{transcription_id}/{format}",
    summary="Export transcription",
    description="Export transcription in specified format"
)
async def export_transcription(
    transcription_id: str,
    format: ExportFormat,
    export_service: ExportService = Depends(get_export_service)
):
    """Export transcription to specified format"""
    
    try:
        # TODO: Retrieve transcription from database/cache
        # For now, use sample data
        sample_notes = [
            GuitarNote(string=0, fret=0, start_time=0.0, duration=0.5, velocity=80),
            GuitarNote(string=0, fret=3, start_time=0.5, duration=0.5, velocity=75),
            GuitarNote(string=1, fret=2, start_time=1.0, duration=0.5, velocity=80),
            GuitarNote(string=1, fret=3, start_time=1.5, duration=0.5, velocity=75),
            GuitarNote(string=2, fret=0, start_time=2.0, duration=0.5, velocity=80),
            GuitarNote(string=2, fret=2, start_time=2.5, duration=0.5, velocity=75),
            GuitarNote(string=2, fret=4, start_time=3.0, duration=0.5, velocity=85),
            GuitarNote(string=2, fret=5, start_time=3.5, duration=0.5, velocity=80),
        ]
        
        metadata = {
            "title": f"Transcription {transcription_id}",
            "artist": "Unknown Artist",
            "created_by": "RiffScribe API"
        }
        
        if format == ExportFormat.MUSICXML:
            content = export_service.export_to_musicxml(sample_notes, metadata)
            return Response(
                content=content,
                media_type="application/xml",
                headers={"Content-Disposition": f"attachment; filename=transcription_{transcription_id}.xml"}
            )
        
        elif format == ExportFormat.GP5:
            content = export_service.export_to_gp5(sample_notes, metadata)
            return Response(
                content=content,
                media_type="application/octet-stream",
                headers={"Content-Disposition": f"attachment; filename=transcription_{transcription_id}.gp5"}
            )
        
        elif format == ExportFormat.MIDI:
            # TODO: Implement MIDI export
            raise HTTPException(status_code=501, detail="MIDI export not yet implemented")
        
        elif format == ExportFormat.JSON:
            # Export as JSON
            json_data = {
                "transcription_id": transcription_id,
                "metadata": metadata,
                "notes": [note.dict() for note in sample_notes]
            }
            return Response(
                content=json.dumps(json_data, indent=2),
                media_type="application/json",
                headers={"Content-Disposition": f"attachment; filename=transcription_{transcription_id}.json"}
            )
        
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")
    
    except Exception as e:
        logger.error(f"Export error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")