"""Export service for various guitar tab formats"""

import struct
import xml.etree.ElementTree as ET
from typing import List, Optional
from datetime import datetime
import logging

from app.models.schemas import GuitarNote

logger = logging.getLogger(__name__)


class ExportService:
    """Service for exporting guitar tabs to various formats"""
    
    def export_to_musicxml(self, guitar_notes: List[GuitarNote], metadata: dict = None) -> str:
        """
        Export guitar notes to MusicXML format
        
        Args:
            guitar_notes: List of guitar notes with string, fret, timing
            metadata: Optional metadata (title, artist, etc.)
        
        Returns:
            MusicXML string
        """
        
        # Create MusicXML structure
        score = ET.Element("score-partwise", version="3.1")
        
        # Add identification
        identification = ET.SubElement(score, "identification")
        encoding = ET.SubElement(identification, "encoding")
        ET.SubElement(encoding, "software").text = "RiffScribe API"
        ET.SubElement(encoding, "encoding-date").text = datetime.now().strftime("%Y-%m-%d")
        
        # Add part list
        part_list = ET.SubElement(score, "part-list")
        score_part = ET.SubElement(part_list, "score-part", id="P1")
        ET.SubElement(score_part, "part-name").text = "Electric Guitar"
        
        # Add instrument
        score_instrument = ET.SubElement(score_part, "score-instrument", id="P1-I1")
        ET.SubElement(score_instrument, "instrument-name").text = "Electric Guitar"
        
        # Add MIDI instrument
        midi_instrument = ET.SubElement(score_part, "midi-instrument", id="P1-I1")
        ET.SubElement(midi_instrument, "midi-channel").text = "1"
        ET.SubElement(midi_instrument, "midi-program").text = "30"  # Overdriven guitar
        ET.SubElement(midi_instrument, "volume").text = "80"
        
        # Create part
        part = ET.SubElement(score, "part", id="P1")
        
        # Create measures and add notes
        measure = ET.SubElement(part, "measure", number="1")
        
        # Add attributes
        attributes = ET.SubElement(measure, "attributes")
        ET.SubElement(attributes, "divisions").text = "4"  # Quarter note = 4 divisions
        
        # Add key
        key = ET.SubElement(attributes, "key")
        ET.SubElement(key, "fifths").text = "0"  # C major
        
        # Add time signature
        time = ET.SubElement(attributes, "time")
        ET.SubElement(time, "beats").text = "4"
        ET.SubElement(time, "beat-type").text = "4"
        
        # Add clef
        clef = ET.SubElement(attributes, "clef")
        ET.SubElement(clef, "sign").text = "TAB"
        ET.SubElement(clef, "line").text = "5"
        
        # Add staff details for guitar
        staff_details = ET.SubElement(attributes, "staff-details")
        ET.SubElement(staff_details, "staff-lines").text = "6"
        
        # Add tuning for each string
        tunings = ["E", "A", "D", "G", "B", "E"]
        octaves = [2, 2, 3, 3, 3, 4]
        for i, (tuning_note, octave) in enumerate(zip(tunings, octaves)):
            staff_tuning = ET.SubElement(staff_details, "staff-tuning", line=str(i + 1))
            ET.SubElement(staff_tuning, "tuning-step").text = tuning_note
            ET.SubElement(staff_tuning, "tuning-octave").text = str(octave)
        
        # Add notes
        for guitar_note in guitar_notes:
            note = ET.SubElement(measure, "note")
            
            # Add pitch (not needed for TAB but included for completeness)
            pitch = ET.SubElement(note, "pitch")
            # Calculate actual pitch from string and fret
            midi_note = self._calculate_midi_note(guitar_note.string, guitar_note.fret)
            note_name, octave = self._midi_to_note_name(midi_note)
            ET.SubElement(pitch, "step").text = note_name[0]
            if len(note_name) > 1:
                ET.SubElement(pitch, "alter").text = "1" if "#" in note_name else "-1"
            ET.SubElement(pitch, "octave").text = str(octave)
            
            # Duration based on note duration
            duration_divisions = int(guitar_note.duration * 4)  # Convert to divisions
            ET.SubElement(note, "duration").text = str(duration_divisions)
            
            # Add type
            ET.SubElement(note, "type").text = self._get_note_type(duration_divisions)
            
            # Add notations for guitar
            notations = ET.SubElement(note, "notations")
            technical = ET.SubElement(notations, "technical")
            ET.SubElement(technical, "string").text = str(6 - guitar_note.string)  # MusicXML counts from high E
            ET.SubElement(technical, "fret").text = str(guitar_note.fret)
        
        # Convert to string
        return ET.tostring(score, encoding="unicode", method="xml")
    
    def export_to_gp5(self, guitar_notes: List[GuitarNote], metadata: dict = None) -> bytes:
        """
        Export guitar notes to Guitar Pro 5 format
        
        Args:
            guitar_notes: List of guitar notes
            metadata: Optional metadata
        
        Returns:
            Binary GP5 data
        """
        
        # GP5 file structure (simplified)
        gp5_data = bytearray()
        
        # File header
        gp5_data.extend(b"FICHIER GUITAR PRO v5.10")
        gp5_data.extend(b"\x00" * 7)  # Padding
        
        # Version info
        self._write_int(gp5_data, 510)  # Version 5.10
        
        # Song info
        title = metadata.get("title", "Untitled") if metadata else "Untitled"
        self._write_string(gp5_data, title)
        self._write_string(gp5_data, "")  # Subtitle
        self._write_string(gp5_data, metadata.get("artist", "") if metadata else "")  # Artist
        self._write_string(gp5_data, "")  # Album
        self._write_string(gp5_data, "")  # Author
        self._write_string(gp5_data, "")  # Copyright
        self._write_string(gp5_data, "Transcribed by RiffScribe")  # Tab author
        self._write_string(gp5_data, "")  # Instructions
        
        # Notice lines (empty)
        notice_lines = 0
        self._write_int(gp5_data, notice_lines)
        
        # Lyrics (empty)
        self._write_int(gp5_data, 0)  # Lyrics track
        
        # Page setup (default)
        self._write_int(gp5_data, 210)  # Page width (mm)
        self._write_int(gp5_data, 297)  # Page height (mm)
        self._write_int(gp5_data, 10)  # Left margin
        self._write_int(gp5_data, 10)  # Right margin
        self._write_int(gp5_data, 15)  # Top margin
        self._write_int(gp5_data, 10)  # Bottom margin
        self._write_int(gp5_data, 100)  # Score size percent
        
        # Header and footer
        self._write_string(gp5_data, "%title%")
        self._write_string(gp5_data, "%subtitle%")
        self._write_string(gp5_data, "%artist%")
        self._write_string(gp5_data, "%album%")
        self._write_string(gp5_data, "Page %page%/%pages%")
        self._write_string(gp5_data, "")
        
        # Tempo
        self._write_string(gp5_data, "Moderate")  # Tempo name
        self._write_int(gp5_data, 120)  # BPM
        
        # Key signature
        gp5_data.append(0)  # C major
        
        # Octave
        gp5_data.append(0)
        
        # Channels (simplified - 1 channel)
        channels = [{"instrument": 29, "volume": 127, "pan": 64, "chorus": 0, "reverb": 0, "phaser": 0, "tremolo": 0}]
        
        for channel in channels * 64:  # GP5 has 64 channels
            self._write_int(gp5_data, channel["instrument"])
            gp5_data.append(channel["volume"])
            gp5_data.append(channel["pan"])
            gp5_data.append(channel["chorus"])
            gp5_data.append(channel["reverb"])
            gp5_data.append(channel["phaser"])
            gp5_data.append(channel["tremolo"])
            gp5_data.extend(b"\x00\x00")  # Padding
        
        # Musical directions
        self._write_int(gp5_data, 0)  # No directions
        
        # Master reverb
        self._write_int(gp5_data, 0)
        
        # Number of measures and tracks
        num_measures = 1  # Simplified: put all notes in one measure
        num_tracks = 1
        self._write_int(gp5_data, num_measures)
        self._write_int(gp5_data, num_tracks)
        
        # Measure headers
        for i in range(num_measures):
            gp5_data.append(0x01)  # Flags: numerator follows
            gp5_data.append(4)  # Time signature numerator
            gp5_data.append(4)  # Time signature denominator
            gp5_data.append(0)  # No repeat start
            gp5_data.append(0)  # No alternate endings
            gp5_data.append(0)  # No marker
            gp5_data.append(0)  # No key signature change
            gp5_data.append(0)  # No double bar
        
        # Tracks
        for i in range(num_tracks):
            gp5_data.append(0x08)  # Flags
            self._write_string(gp5_data, "Electric Guitar")
            
            # Strings (6-string guitar)
            self._write_int(gp5_data, 6)
            
            # String tunings (MIDI notes)
            for tuning in [64, 59, 55, 50, 45, 40]:  # E4, B3, G3, D3, A2, E2
                self._write_int(gp5_data, tuning)
            
            # MIDI settings
            self._write_int(gp5_data, 1)  # MIDI port
            self._write_int(gp5_data, 1)  # MIDI channel
            self._write_int(gp5_data, 2)  # MIDI channel for effects
            self._write_int(gp5_data, 24)  # Fret count
            self._write_int(gp5_data, 0)  # Capo position
            
            # Track color (RGB)
            gp5_data.extend([255, 0, 0])  # Red
            
            # Flags and properties
            gp5_data.append(0x00)  # No special flags
            self._write_int(gp5_data, 0)  # No offset
            
        # Measures (beats)
        for measure in range(num_measures):
            for track in range(num_tracks):
                # Voice count
                gp5_data.append(1)  # One voice
                
                # Add beats for this measure
                # Group notes by start time (simplified)
                beats = []
                current_beat = []
                current_time = 0
                
                for note in guitar_notes:
                    if note.start_time > current_time + 0.25:  # New beat every quarter note
                        if current_beat:
                            beats.append(current_beat)
                        current_beat = [note]
                        current_time = note.start_time
                    else:
                        current_beat.append(note)
                
                if current_beat:
                    beats.append(current_beat)
                
                # Write beat count
                self._write_int(gp5_data, len(beats) if beats else 1)
                
                if beats:
                    for beat_notes in beats:
                        self._write_beat(gp5_data, beat_notes)
                else:
                    # Empty beat
                    self._write_beat(gp5_data, [])
        
        return bytes(gp5_data)
    
    def _write_beat(self, data: bytearray, notes: List[GuitarNote]):
        """Write a beat to GP5 data"""
        
        # Beat flags
        flags = 0x40 if notes else 0x02  # Has notes or is rest
        data.append(flags)
        
        # Beat status
        data.append(0x00)  # Normal beat
        
        # Duration
        data.append(0x02)  # Quarter note
        
        # Chord diagram (none)
        
        if notes:
            # Note count
            self._write_int(data, len(notes))
            
            for note in notes:
                # Note flags
                data.append(0x20)  # Normal note
                
                # Note type
                data.append(0x02)  # Normal note
                
                # Dynamic
                data.append(note.velocity)
                
                # Fret number
                data.append(note.fret)
                
                # String number (0-based, high to low)
                data.append(5 - note.string)
                
                # Effects (none)
                data.append(0x00)
    
    def _write_string(self, data: bytearray, text: str):
        """Write a string to GP5 format"""
        
        # String length (4 bytes)
        self._write_int(data, len(text))
        
        # String data
        data.extend(text.encode("utf-8"))
    
    def _write_int(self, data: bytearray, value: int):
        """Write a 4-byte integer to GP5 format"""
        data.extend(struct.pack("<I", value))
    
    def _calculate_midi_note(self, string: int, fret: int) -> int:
        """Calculate MIDI note from string and fret"""
        
        # Standard tuning
        tuning = [40, 45, 50, 55, 59, 64]  # E2, A2, D3, G3, B3, E4
        return tuning[string] + fret
    
    def _midi_to_note_name(self, midi: int) -> tuple[str, int]:
        """Convert MIDI note to note name and octave"""
        
        notes = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
        octave = (midi // 12) - 1
        note = notes[midi % 12]
        return note, octave
    
    def _get_note_type(self, divisions: int) -> str:
        """Get note type from duration in divisions"""
        
        if divisions >= 16:
            return "whole"
        elif divisions >= 8:
            return "half"
        elif divisions >= 4:
            return "quarter"
        elif divisions >= 2:
            return "eighth"
        else:
            return "16th"