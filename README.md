# 🎬 Real-Time YouTube Video Translator (English → Tamil)

A web app that provides **real-time Tamil subtitles** for English YouTube live streams and videos.

It works by periodically slicing audio from a YouTube stream using **FFmpeg**, transcribing it with **OpenAI Whisper**, and translating it to Tamil using **Google Translate** — all served through a **FastAPI** backend.

## Tech Stack

| Layer         | Technology                        |
|---------------|-----------------------------------|
| Backend       | Python, FastAPI, uvicorn          |
| Audio         | FFmpeg, yt-dlp                    |
| Transcription | faster-whisper (Whisper base.en)  |
| Translation.  | googletrans (Google Translate)    |
| Frontend      | Vanilla HTML/CSS/JS               |

---

## Prerequisites

1. **Python 3.8+**
2. **FFmpeg** installed on your system:
   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt install ffmpeg`
   - Windows: [Download from ffmpeg.org](https://ffmpeg.org/download.html)

---

## Setup & Running

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/youtube-video-translator.git
cd youtube-video-translator
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate       # macOS/Linux
venv\Scripts\activate          # Windows
```

### 3. Install dependencies

```bash
cd backend
pip install -r requirements.txt
```

> **Note:** `faster-whisper` will automatically download the `base.en` Whisper model on first run (~150 MB).

### 4. Start the backend server

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### 5. Open the frontend

Open `frontend/index.html` directly in any modern web browser (just double-click the file).

---

## Usage

1. Find a **YouTube Live stream** or video URL. Copy the **Video ID** (the part after `?v=`).
   - Example: for `https://www.youtube.com/watch?v=9Auq9mYxFEE`, the ID is `9Auq9mYxFEE`
   - Sky News Live: `9Auq9mYxFEE`
2. Paste the Video ID into the input box and click **Start Translator**.
3. Wait **~10–15 seconds** for the first audio chunk to be transcribed and translated.
4. Tamil subtitles will appear dynamically below the video player.
5. Click **Stop** when done.

---

## How It Works

```
YouTube Stream
      │
      ▼
  yt-dlp (extracts raw audio stream URL)
      │
      ▼
  FFmpeg (slices a ~15s audio chunk)
      │
      ▼
  faster-whisper (transcribes English speech → text)
      │
      ▼
  googletrans (translates English → Tamil)
      │
      ▼
  FastAPI (returns translated text to frontend)
      │
      ▼
  Browser (displays Tamil subtitles)
```

---

## Project Structure

```
youtube-tamil-translator/
├── backend/
│   ├── main.py              # FastAPI app with /translate_segment and /stop endpoints
│   └── requirements.txt     # Python dependencies
├── frontend/
│   └── index.html           # Single-page web UI
├── .gitignore
└── README.md
```