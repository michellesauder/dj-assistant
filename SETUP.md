# Setup Instructions

## Prerequisites

- Python 3.8+ installed
- Node.js 16+ and npm installed
- FFmpeg installed (required for librosa audio processing)

### Installing FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Windows:**
Download from https://ffmpeg.org/download.html and add to PATH

## Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
- **macOS/Linux:**
  ```bash
  source venv/bin/activate
  ```
- **Windows:**
  ```bash
  venv\Scripts\activate
  ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run the backend server:
```bash
python app.py
```

The backend will start on `http://localhost:5000`

## Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will start on `http://localhost:3000`

## Usage

1. Make sure both backend and frontend servers are running
2. Open your browser to `http://localhost:3000`
3. Upload an audio file (or multiple files for batch processing)
4. Wait for analysis to complete
5. Review the generated cue points
6. Export to your preferred DJ software format (CUE, Serato, or Rekordbox)

## Supported Audio Formats

- MP3
- WAV
- FLAC
- M4A
- AAC
- OGG

## Troubleshooting

### Backend Issues

- **Import errors**: Make sure all dependencies are installed: `pip install -r requirements.txt`
- **FFmpeg errors**: Ensure FFmpeg is installed and accessible in your PATH
- **Port already in use**: Change the port in `backend/app.py` (default: 5000)

### Frontend Issues

- **API connection errors**: Ensure the backend is running on `http://localhost:5000`
- **Build errors**: Try deleting `node_modules` and `.next` folders and reinstalling: `rm -rf node_modules .next && npm install`
- **Port conflicts**: Next.js will automatically use the next available port if 3000 is taken
- **Environment variables**: Create a `.env.local` file with `NEXT_PUBLIC_API_URL=http://localhost:5000` if needed

