# DJ Assistant - AI-Powered Cue Point Generator

An intelligent DJ assistant that automatically analyzes music tracks and generates cue points at musically significant moments like drops, phrase boundaries, intros, and outros.

## Features

- **Single & Batch Processing**: Upload one or multiple tracks at once
- **AI-Powered Analysis**: Automatically detects:
  - BPM and beat grid
  - Phrase boundaries (8/16/32 bar phrases)
  - Drops and breakdowns
  - Intro and outro sections
  - Energy changes
- **DJ Software Compatible**: Export cue points for:
  - Serato DJ
  - Rekordbox
  - Standard CUE files
- **User-Friendly Interface**: Modern web UI for upload, preview, and download

## Tech Stack

- **Frontend**: Next.js + TypeScript
- **Backend**: Python Flask
- **Audio Processing**: librosa
- **AI/ML**: Audio feature extraction and pattern recognition

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Usage

1. Upload audio file(s) (MP3, WAV, FLAC, etc.)
2. Wait for AI analysis
3. Preview generated cue points
4. Download processed files or cue point data
5. Import into your DJ software

