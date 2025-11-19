# Backend Testing Guide

This guide shows you how to test the DJ Assistant backend API.

## Quick Start

### 1. Set Up the Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Important:** Make sure FFmpeg is installed (required for librosa):
```bash
brew install ffmpeg  # macOS
# or
sudo apt-get install ffmpeg  # Linux
```

### 2. Start the Server

```bash
python app.py
```

The server will start on `http://localhost:5000`

## Testing Methods

### Method 1: Health Check (No Audio File Needed)

Test if the server is running:

```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{"status": "healthy"}
```

### Method 2: Using cURL

#### Test Single File Analysis

```bash
curl -X POST http://localhost:5000/api/analyze \
  -F "file=@/path/to/your/audio.mp3"
```

#### Test Batch Analysis

```bash
curl -X POST http://localhost:5000/api/analyze/batch \
  -F "files=@/path/to/track1.mp3" \
  -F "files=@/path/to/track2.mp3"
```

#### Test Export

First, analyze a file and save the response. Then:

```bash
curl -X POST http://localhost:5000/api/export \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "test.mp3",
    "cue_points": [
      {"position": 0.0, "type": "intro", "label": "Intro"},
      {"position": 64.5, "type": "drop", "label": "Drop"}
    ],
    "format": "cue"
  }' \
  --output test_cues.cue
```

### Method 3: Using Python Script

See `test_backend.py` for a complete testing script.

Run it with:
```bash
python test_backend.py
```

### Method 4: Using Postman or Thunder Client (VS Code)

1. **Health Check:**
   - Method: GET
   - URL: `http://localhost:5000/api/health`

2. **Analyze Single File:**
   - Method: POST
   - URL: `http://localhost:5000/api/analyze`
   - Body: form-data
   - Key: `file` (type: File)
   - Value: Select an audio file

3. **Batch Analysis:**
   - Method: POST
   - URL: `http://localhost:5000/api/analyze/batch`
   - Body: form-data
   - Key: `files` (type: File, repeat for multiple files)

4. **Export:**
   - Method: POST
   - URL: `http://localhost:5000/api/export`
   - Headers: `Content-Type: application/json`
   - Body (JSON):
   ```json
   {
     "filename": "test.mp3",
     "cue_points": [
       {"position": 0.0, "type": "intro", "label": "Intro"},
       {"position": 64.5, "type": "drop", "label": "Drop"}
     ],
     "format": "cue"
   }
   ```

### Method 5: Browser Testing (Health Check Only)

Open in browser:
```
http://localhost:5000/api/health
```

## Expected Responses

### Health Check Response
```json
{
  "status": "healthy"
}
```

### Analysis Response
```json
{
  "filename": "track.mp3",
  "duration": 245.5,
  "bpm": 128.0,
  "cue_points": [
    {
      "position": 0.0,
      "type": "intro",
      "label": "Intro"
    },
    {
      "position": 64.2,
      "type": "phrase",
      "label": "16 Bar Phrase"
    },
    {
      "position": 128.5,
      "type": "drop",
      "label": "Drop"
    }
  ]
}
```

### Batch Analysis Response
```json
{
  "results": [
    {
      "filename": "track1.mp3",
      "duration": 245.5,
      "bpm": 128.0,
      "cue_points": [...]
    },
    {
      "filename": "track2.mp3",
      "duration": 320.1,
      "bpm": 132.0,
      "cue_points": [...]
    }
  ],
  "errors": [],
  "total_processed": 2,
  "total_errors": 0
}
```

## Troubleshooting

### Server won't start
- Check if port 5000 is already in use: `lsof -i :5000` (macOS/Linux)
- Change port in `app.py`: `app.run(debug=True, port=5001)`

### Import errors
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### FFmpeg errors
- Install FFmpeg (see Quick Start section)
- Verify installation: `ffmpeg -version`

### Audio file errors
- Supported formats: MP3, WAV, FLAC, M4A, AAC, OGG
- Check file isn't corrupted
- Try a different audio file

## Test Audio Files

You can use any of your own music files, or download test audio files from:
- Free Music Archive: https://freemusicarchive.org/
- Incompetech (royalty-free): https://incompetech.com/music/

