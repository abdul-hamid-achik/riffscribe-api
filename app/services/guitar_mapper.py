"""Guitar mapping service"""

from typing import List, Dict
import logging
from app.models.schemas import GuitarNote

logger = logging.getLogger(__name__)


class GuitarMapper:
    """Service for mapping notes to guitar strings and frets"""
    
    # Standard guitar tuning (MIDI notes)
    STANDARD_TUNING = [40, 45, 50, 55, 59, 64]  # E2, A2, D3, G3, B3, E4
    
    async def map_to_guitar(self, notes: List[Dict]) -> List[GuitarNote]:
        """
        Map detected notes to guitar strings and frets
        
        Args:
            notes: List of detected notes with pitch, timing
        
        Returns:
            List of GuitarNote objects
        """
        
        guitar_notes = []
        
        for note in notes:
            pitch = note["pitch"]
            
            # Find best string and fret for this pitch
            best_string, best_fret = self._find_best_position(pitch)
            
            if best_string >= 0 and best_fret >= 0:
                guitar_notes.append(GuitarNote(
                    string=best_string,
                    fret=best_fret,
                    start_time=note["start_time"],
                    duration=note["duration"],
                    velocity=note.get("velocity", 80)
                ))
        
        return guitar_notes
    
    def _find_best_position(self, midi_pitch: int) -> tuple[int, int]:
        """
        Find the best string and fret for a given MIDI pitch
        
        Returns:
            (string_index, fret_number) or (-1, -1) if not playable
        """
        
        # Check if pitch is in guitar range
        min_pitch = self.STANDARD_TUNING[0]  # Lowest string open
        max_pitch = self.STANDARD_TUNING[-1] + 24  # Highest string 24th fret
        
        if midi_pitch < min_pitch or midi_pitch > max_pitch:
            return -1, -1
        
        # Find all possible positions
        possible_positions = []
        
        for string_idx, open_string_pitch in enumerate(self.STANDARD_TUNING):
            fret = midi_pitch - open_string_pitch
            
            if 0 <= fret <= 24:  # Playable range
                possible_positions.append((string_idx, fret))
        
        if not possible_positions:
            return -1, -1
        
        # Choose position with lowest fret (easier to play)
        best_position = min(possible_positions, key=lambda x: x[1])
        
        return best_position