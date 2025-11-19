#!/usr/bin/env python3
"""
Backend Testing Script for DJ Assistant

This script tests all backend API endpoints.
Run it with: python test_backend.py
"""

import requests
import json
import os
import sys
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:5000/api"

def test_health_check():
    """Test the health check endpoint"""
    print("\n" + "="*50)
    print("1. Testing Health Check Endpoint")
    print("="*50)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            print("✅ Health check passed!")
            return True
        else:
            print("❌ Health check failed!")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed! Is the server running on http://localhost:5000?")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_analyze_endpoint(audio_file_path=None):
    """Test the single file analysis endpoint"""
    print("\n" + "="*50)
    print("2. Testing Analyze Endpoint (Single File)")
    print("="*50)
    
    if not audio_file_path:
        print("⚠️  Skipping - no audio file provided")
        print("   To test this, provide an audio file path:")
        print("   python test_backend.py /path/to/audio.mp3")
        return None
    
    if not os.path.exists(audio_file_path):
        print(f"❌ Audio file not found: {audio_file_path}")
        return False
    
    try:
        with open(audio_file_path, 'rb') as f:
            files = {'file': (os.path.basename(audio_file_path), f, 'audio/mpeg')}
            response = requests.post(f"{BASE_URL}/analyze", files=files)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Analysis successful!")
            print(f"   Filename: {data.get('filename')}")
            print(f"   Duration: {data.get('duration'):.2f} seconds")
            print(f"   BPM: {data.get('bpm', 'N/A')}")
            print(f"   Cue Points: {len(data.get('cue_points', []))}")
            
            # Show first few cue points
            cue_points = data.get('cue_points', [])[:5]
            if cue_points:
                print("\n   First few cue points:")
                for cp in cue_points:
                    print(f"     - {cp['label']} at {cp['position']:.2f}s ({cp['type']})")
            
            return data
        else:
            error_data = response.json()
            print(f"❌ Analysis failed: {error_data.get('error', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_batch_analyze_endpoint(audio_files=None):
    """Test the batch analysis endpoint"""
    print("\n" + "="*50)
    print("3. Testing Batch Analyze Endpoint")
    print("="*50)
    
    if not audio_files or len(audio_files) == 0:
        print("⚠️  Skipping - no audio files provided")
        return None
    
    # Check all files exist
    missing_files = [f for f in audio_files if not os.path.exists(f)]
    if missing_files:
        print(f"❌ Some files not found: {missing_files}")
        return False
    
    try:
        files = []
        for file_path in audio_files:
            with open(file_path, 'rb') as f:
                files.append(('files', (os.path.basename(file_path), f.read(), 'audio/mpeg')))
        
        # Reset file pointers for actual request
        files_for_request = []
        for file_path in audio_files:
            with open(file_path, 'rb') as f:
                files_for_request.append(('files', (os.path.basename(file_path), f, 'audio/mpeg')))
        
        response = requests.post(f"{BASE_URL}/analyze/batch", files=files_for_request)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Batch analysis successful!")
            print(f"   Total Processed: {data.get('total_processed', 0)}")
            print(f"   Total Errors: {data.get('total_errors', 0)}")
            
            results = data.get('results', [])
            for result in results:
                print(f"\n   - {result.get('filename')}: {len(result.get('cue_points', []))} cue points")
            
            errors = data.get('errors', [])
            if errors:
                print("\n   Errors:")
                for error in errors:
                    print(f"     - {error.get('filename')}: {error.get('error')}")
            
            return data
        else:
            error_data = response.json()
            print(f"❌ Batch analysis failed: {error_data.get('error', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_export_endpoint(analysis_result=None, format_type='cue'):
    """Test the export endpoint"""
    print("\n" + "="*50)
    print(f"4. Testing Export Endpoint ({format_type.upper()})")
    print("="*50)
    
    if not analysis_result:
        # Create sample data for testing
        analysis_result = {
            'filename': 'test_track.mp3',
            'cue_points': [
                {'position': 0.0, 'type': 'intro', 'label': 'Intro'},
                {'position': 32.5, 'type': 'phrase', 'label': '16 Bar Phrase'},
                {'position': 64.2, 'type': 'drop', 'label': 'Drop'},
                {'position': 128.0, 'type': 'breakdown', 'label': 'Breakdown'},
                {'position': 192.5, 'type': 'outro', 'label': 'Outro'},
            ]
        }
        print("⚠️  Using sample data for export test")
    
    try:
        payload = {
            'filename': analysis_result.get('filename', 'test_track.mp3'),
            'cue_points': analysis_result.get('cue_points', []),
            'format': format_type
        }
        
        response = requests.post(
            f"{BASE_URL}/export",
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            # Determine file extension
            extensions = {'cue': 'cue', 'serato': 'csv', 'rekordbox': 'xml'}
            ext = extensions.get(format_type, 'txt')
            output_file = f"test_export.{ext}"
            
            # Save the file
            with open(output_file, 'wb') as f:
                f.write(response.content)
            
            print(f"✅ Export successful!")
            print(f"   File saved as: {output_file}")
            print(f"   Format: {format_type}")
            
            return output_file
        else:
            error_data = response.json()
            print(f"❌ Export failed: {error_data.get('error', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main testing function"""
    print("\n" + "="*50)
    print("DJ Assistant Backend Testing")
    print("="*50)
    
    # Parse command line arguments
    audio_files = [arg for arg in sys.argv[1:] if os.path.isfile(arg)]
    
    # Test health check first
    if not test_health_check():
        print("\n❌ Server is not running or not accessible!")
        print("   Please start the server with: python app.py")
        return
    
    # Test analyze endpoint
    analysis_result = None
    if len(audio_files) >= 1:
        analysis_result = test_analyze_endpoint(audio_files[0])
        
        # Test batch if multiple files
        if len(audio_files) > 1:
            test_batch_analyze_endpoint(audio_files)
    else:
        test_analyze_endpoint()
    
    # Test export endpoints
    if analysis_result:
        test_export_endpoint(analysis_result, 'cue')
        test_export_endpoint(analysis_result, 'serato')
        test_export_endpoint(analysis_result, 'rekordbox')
    else:
        test_export_endpoint()
    
    print("\n" + "="*50)
    print("Testing Complete!")
    print("="*50)
    print("\nNext steps:")
    print("- Check the generated export files in the current directory")
    print("- Review the backend/uploads folder for uploaded files")
    print("- Review the backend/processed folder for exported files")

if __name__ == "__main__":
    main()

