import asyncio
import os
import subprocess
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp
from pydantic import BaseModel

from faster_whisper import WhisperModel
from googletrans import Translator

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Loading Whisper base.en model...")
whisper_model = WhisperModel("base.en", device="cpu", compute_type="int8")
translator = Translator()

# Cache raw streams so we don't call yt-dlp repeatedly for same video
url_cache = {}

class SegmentRequest(BaseModel):
    video_id: str
    start_time: float
    duration: float

@app.post("/translate_segment")
async def translate_segment(req: SegmentRequest):
    try:
        # Step 1: Get or Cache Stream URL
        if req.video_id not in url_cache:
            print(f"Extracting stream URL for {req.video_id}...")
            ydl_opts = {'format': 'bestaudio/best', 'quiet': True}
            def extract_info():
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    return ydl.extract_info(f"https://www.youtube.com/watch?v={req.video_id}", download=False)
            
            info = await asyncio.to_thread(extract_info)
            url_cache[req.video_id] = info['url']
            
        stream_url = url_cache[req.video_id]
        
        # Ensure a directory exists for temp chunks
        os.makedirs("chunks", exist_ok=True)
        chunk_path = f"chunks/temp_{req.video_id}_{req.start_time}.mp3"
        
        # Step 2: Use ffmpeg to quickly slice the requested segment
        # Using -ss BEFORE -i makes it incredibly fast (input seek)
        command = [
            'ffmpeg',
            '-ss', str(req.start_time),
            '-i', stream_url,
            '-t', str(req.duration),
            '-c:a', 'libmp3lame',
            '-ar', '16000',
            '-ac', '1',
            '-y', # Overwrite if exists
            chunk_path
        ]
        
        def run_ffmpeg():
            subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
        await asyncio.to_thread(run_ffmpeg)
        
        if not os.path.exists(chunk_path):
            return {"text": "[ERROR: Audio extraction failed]"}
            
        # Step 3: Transcribe and Translate
        def run_pipeline():
            segments, info = whisper_model.transcribe(chunk_path, beam_size=5)
            text = " ".join([segment.text for segment in segments]).strip()
            
            if not text:
                return "[NO_SPEECH]"
                
            translated = translator.translate(text, dest='ta').text
            return translated
            
        text = await asyncio.to_thread(run_pipeline)
        
        # Cleanup
        try:
            os.remove(chunk_path)
        except Exception:
            pass
            
        return {"text": text}
        
    except Exception as e:
        print(f"Error in translate_segment: {e}")
        return {"text": f"[Error: {e}]"}

@app.post("/stop")
async def stop_translation():
    return {"status": "stopped"}
