# Quick Backend Testing Guide

## The Fastest Way to Test

### Step 1: Start the Server

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
```

### Step 2: Test Health Endpoint (No Audio File Needed)

Open a **new terminal** window and run:

```bash
curl http://localhost:5000/api/health
```

Or visit in your browser:
```
http://localhost:5000/api/health
```

You should see:
```json
{"status": "healthy"}
```

✅ **If you see this, your backend is working!**

### Step 3: Test with an Audio File

If you have an MP3 file, test the analyze endpoint:

```bash
curl -X POST http://localhost:5000/api/analyze \
  -F "file=@/path/to/your/music.mp3"
```

Replace `/path/to/your/music.mp3` with the actual path to your audio file.

### Step 4: Run the Test Script

For comprehensive testing:

```bash
cd backend
python test_backend.py
```

Or with an audio file:

```bash
python test_backend.py /path/to/your/music.mp3
```

## Quick Troubleshooting

**Server won't start?**
- Make sure port 5000 is free
- Check if virtual environment is activated

**Import errors?**
```bash
pip install -r requirements.txt
```

**FFmpeg errors?**
```bash
brew install ffmpeg  # macOS
```

## That's It!

The backend is working if the health check returns `{"status": "healthy"}`.

For more detailed testing options, see `TESTING.md`.

