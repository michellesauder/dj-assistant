import os
import shutil
import json
from typing import List, Dict, Optional
from datetime import timedelta

class ExportHandler:
    """Handle export of cue points to various DJ software formats"""
    
    def export_to_cue(self, filename: str, cue_points: List[Dict], output_dir: str) -> str:
        """Export to standard CUE file format"""
        cue_filename = os.path.splitext(filename)[0] + '.cue'
        cue_path = os.path.join(output_dir, cue_filename)
        
        audio_filename = filename  # Assume audio file is in same directory
        
        with open(cue_path, 'w', encoding='utf-8') as f:
            f.write(f'FILE "{audio_filename}" WAVE\n')
            
            for i, cue_point in enumerate(cue_points, start=1):
                position = cue_point['position']
                minutes = int(position // 60)
                seconds = int(position % 60)
                frames = int((position % 1) * 75)  # CUE files use 75 frames per second
                
                cue_type = '01'  # Default to index 01
                label = cue_point.get('label', f'Cue {i}')
                
                f.write(f'  TRACK {i:02d} AUDIO\n')
                f.write(f'    INDEX {cue_type} {minutes:02d}:{seconds:02d}:{frames:02d}\n')
                f.write(f'    REM COMMENT "{label}"\n')
        
        return cue_path
    
    def export_to_serato(self, filename: str, cue_points: List[Dict], output_dir: str) -> str:
        """
        Export to Serato crate format
        Note: Serato uses a proprietary binary format, but we can create a CSV
        that can be imported, or generate metadata files
        """
        # For now, export as CSV that can be imported into Serato
        csv_filename = os.path.splitext(filename)[0] + '_serato_cues.csv'
        csv_path = os.path.join(output_dir, csv_filename)
        
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write('Track,Cue Point,Position,Type,Label\n')
            
            for i, cue_point in enumerate(cue_points, start=1):
                position = cue_point['position']
                cue_type = cue_point.get('type', 'hotcue')
                label = cue_point.get('label', f'Cue {i}')
                
                f.write(f'"{filename}",{i},{position:.3f},{cue_type},"{label}"\n')
        
        return csv_path
    
    def export_to_rekordbox(self, filename: str, cue_points: List[Dict], output_dir: str) -> str:
        """
        Export to Rekordbox XML format
        Note: Full Rekordbox library format is complex, but we can create a simplified version
        """
        xml_filename = os.path.splitext(filename)[0] + '_rekordbox.xml'
        xml_path = os.path.join(output_dir, xml_filename)
        
        with open(xml_path, 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write('<DJ_PLAYLISTS Version="1.0.0">\n')
            f.write('  <PRODUCT Name="DJ Assistant" Version="1.0"/>\n')
            f.write('  <COLLECTION Entries="1">\n')
            f.write('    <TRACK TrackID="1" Name="' + filename + '">\n')
            
            for i, cue_point in enumerate(cue_points, start=1):
                position = cue_point['position']
                cue_type = cue_point.get('type', 'CUE')
                label = cue_point.get('label', f'Cue {i}')
                position_ms = int(position * 1000)
                
                f.write(f'      <POSITION_MARK Name="{label}" Type="{cue_type}" Start="{position_ms}"/>\n')
            
            f.write('    </TRACK>\n')
            f.write('  </COLLECTION>\n')
            f.write('</DJ_PLAYLISTS>\n')
        
        return xml_path
    
    def _format_time_for_cue(self, seconds: float) -> str:
        """Format seconds to CUE file time format (MM:SS:FF)"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        frames = int((seconds % 1) * 75)
        return f'{minutes:02d}:{secs:02d}:{frames:02d}'
    
    def embed_cue_points_in_mp3(self, source_file: str, cue_points: List[Dict], output_dir: str) -> str:
        """
        Embed cue points directly into an MP3 file using ID3 tags.
        Creates a copy of the original file with embedded cue point metadata.
        
        Args:
            source_file: Path to the original MP3 file
            cue_points: List of cue point dictionaries
            output_dir: Directory to save the modified MP3
            
        Returns:
            Path to the modified MP3 file with embedded cue points
        """
        
        # Get base filename
        base_filename = os.path.basename(source_file)
        name, ext = os.path.splitext(base_filename)
        
        # Create output filename
        output_filename = f"{name}_with_cues{ext}"
        output_path = os.path.join(output_dir, output_filename)
        
        # Copy the original file
        shutil.copy2(source_file, output_path)
        
        try:
            from mutagen.mp3 import MP3
            from mutagen.id3 import ID3, ID3NoHeaderError, TXXX, COMM
            
            # Try to load existing ID3 tags, or create new ones
            try:
                audio = MP3(output_path, ID3=ID3)
            except ID3NoHeaderError:
                audio = MP3(output_path)
                audio.add_tags()
            
            # Ensure ID3v2.4 tags exist
            if audio.tags is None:
                audio.add_tags()
            
            # Convert to ID3v2.4 if needed
            audio.tags.version = (2, 4, 0)
            
            # Add cue points as custom ID3 frames
            # We'll use TXXX frames (user-defined text) for maximum compatibility
            # Format: "index:position:type:label"
            for i, cue_point in enumerate(cue_points, start=1):
                position = cue_point['position']
                cue_type = cue_point.get('type', 'cue')
                label = cue_point.get('label', f'Cue {i}')
                
                # Create a custom TXXX frame for each cue point
                # Some DJ software can read these
                cue_data = f"{i}:{position:.3f}:{cue_type}:{label}"
                frame = TXXX(encoding=3, desc=f"CUE_POINT_{i}", text=[cue_data])
                audio.tags.add(frame)
            
            # Also add a summary frame with all cue points (JSON format for easy parsing)
            cue_summary = json.dumps(cue_points)
            summary_frame = TXXX(encoding=3, desc="CUE_POINTS_SUMMARY", text=[cue_summary])
            audio.tags.add(summary_frame)
            
            # Add a comment indicating cue points are embedded
            comment = COMM(encoding=3, lang='eng', desc='', text=[f'Cue points embedded by DJ Assistant ({len(cue_points)} points)'])
            audio.tags.add(comment)
            
            # Save the tags
            audio.save()
            
            return output_path
            
        except Exception as e:
            # If embedding fails, still return the copied file
            # (at least they get the original back)
            print(f"Warning: Could not embed cue points in MP3: {e}")
            return output_path

