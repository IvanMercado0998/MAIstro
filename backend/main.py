"""FastAPI backend for MAIstro music practice assistant."""
import asyncio
import json
import uuid
from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
from typing import Set
import os

from audio import AudioStreamer
from model import AIModel
from db import DB
from schemas import PitchFrame, SheetMetadata, FeedbackMessage, ConfigPayload
from utils import now_iso, generate_id, freq_to_note_name, freq_diff_cents, log_message

# Initialize FastAPI app
app = FastAPI(
    title="MAIstro Backend",
    version="1.0.0",
    description="AI-powered music practice assistant backend"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
db = DB("data/maistro.db")
ai_model = AIModel()
audio_streamer = AudioStreamer(sample_rate=44100, buffer_size=256)

active_sessions: Set[str] = set()
active_websockets = {}  # session_id -> websocket


@app.on_event("startup")
async def startup_event():
    """Initialize on app startup."""
    log_message("startup", "MAIstro backend initialized")
    audio_streamer.start()


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on app shutdown."""
    audio_streamer.stop()
    log_message("shutdown", "MAIstro backend shut down")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "timestamp": now_iso(),
        "audio_state": audio_streamer.get_buffer_state(),
    }


@app.post("/upload-sheet")
async def upload_sheet(file: UploadFile = File(...)):
    """Upload a music sheet image for OMR."""
    try:
        # Generate sheet ID
        sheet_id = generate_id()
        
        # Read uploaded file
        contents = await file.read()
        image_array = np.frombuffer(contents, dtype=np.uint8)
        
        # Run OMR
        omr_result = ai_model.recognize_sheet(image_array)
        
        # Get difficulty
        musicxml_str = omr_result.get("musicxml", "")
        difficulty = ai_model.classify_difficulty(musicxml_str)
        
        # Save to database
        notes_count = len(omr_result.get("notes", []))
        duration = notes_count * 0.5  # Rough estimate: 0.5 sec per note
        
        db.save_sheet(
            sheet_id=sheet_id,
            filename=file.filename,
            notes_count=notes_count,
            duration=duration,
            difficulty=difficulty,
            musicxml=musicxml_str,
        )
        
        log_message("upload", f"Sheet {sheet_id} processed: {file.filename}")
        
        return {
            "sheet_id": sheet_id,
            "filename": file.filename,
            "notes_count": notes_count,
            "difficulty_score": difficulty,
            "musicxml": musicxml_str,
            "timestamp": now_iso(),
        }
    except Exception as e:
        log_message("error", f"Upload failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/sheet/{sheet_id}")
async def get_sheet(sheet_id: str):
    """Retrieve sheet metadata."""
    # In a real app, query database
    return {
        "sheet_id": sheet_id,
        "status": "mock_data",
    }


@app.post("/session/start")
async def start_session(config: ConfigPayload):
    """Start a new practice session."""
    session_id = generate_id()
    sheet_id = generate_id()  # Mock sheet
    
    # Initialize session in DB
    db.start_session(session_id, sheet_id)
    
    # Track active session
    active_sessions.add(session_id)
    
    log_message("session", f"Started session {session_id}")
    
    return {
        "session_id": session_id,
        "sheet_id": sheet_id,
        "config": config.dict(),
        "started_at": now_iso(),
    }


@app.post("/session/{session_id}/end")
async def end_session(session_id: str):
    """End a practice session."""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get session data from DB
    session_data = db.get_session(session_id)
    
    # Finalize
    db.end_session(session_id, pitch_acc=0.85, timing_drift=5.0, mistakes=3)
    active_sessions.discard(session_id)
    
    log_message("session", f"Ended session {session_id}")
    
    return {
        "session_id": session_id,
        "pitch_accuracy": 0.85,
        "timing_drift_ms": 5.0,
        "mistakes_count": 3,
        "ended_at": now_iso(),
    }


@app.websocket("/ws/practice/{session_id}")
async def websocket_practice(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time practice feedback."""
    await websocket.accept()
    
    if session_id not in active_sessions:
        await websocket.close(code=1008, reason="Invalid session")
        return
    
    active_websockets[session_id] = websocket
    log_message("websocket", f"Connected {session_id}")
    
    pitch_count = 0
    mistake_count = 0
    
    try:
        while True:
            # Receive audio or commands
            data = await websocket.receive_text()
            command = json.loads(data)
            
            if command.get("type") == "audio_frame":
                # Process audio frame for pitch estimation
                audio_bytes = command.get("audio")
                if audio_bytes:
                    audio_array = np.frombuffer(bytes(audio_bytes), dtype=np.float32)
                    freq, confidence = ai_model.estimate_pitch(audio_array)
                    
                    pitch_count += 1
                    
                    # Store pitch data
                    db.save_pitch_frame(session_id, pitch_count * 0.01, freq, confidence)
                    
                    # Simulate feedback
                    expected_freq = 440.0  # Mock A4
                    cent_diff = freq_diff_cents(expected_freq, freq)
                    
                    feedback = {
                        "type": "pitch_update",
                        "frequency": freq,
                        "note_name": freq_to_note_name(freq),
                        "confidence": confidence,
                        "expected_freq": expected_freq,
                        "cent_diff": cent_diff,
                    }
                    
                    # Send feedback
                    await websocket.send_json(feedback)
                    
                    # Log mistakes if cents off > 50
                    if abs(cent_diff) > 50:
                        mistake_count += 1
                        db.log_mistake(session_id, pitch_count, expected_freq, freq, "pitch_error", pitch_count * 0.01)
                        await websocket.send_json({
                            "type": "mistake",
                            "message": f"Pitch off by {abs(cent_diff):.0f} cents",
                            "note_index": pitch_count,
                        })
            
            elif command.get("type") == "metronome_click":
                # Echo metronome click
                await websocket.send_json({
                    "type": "metronome_ack",
                    "timestamp": now_iso(),
                })
            
            elif command.get("type") == "end":
                break
    
    except WebSocketDisconnect:
        log_message("websocket", f"Disconnected {session_id}")
    except Exception as e:
        log_message("error", f"WebSocket error: {e}")
    finally:
        active_websockets.pop(session_id, None)


@app.get("/stats/{session_id}")
async def get_session_stats(session_id: str):
    """Get practice statistics for a session."""
    session = db.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    pitch_data = db.get_pitch_data(session_id)
    
    return {
        "session_id": session_id,
        "pitch_frames_count": len(pitch_data),
        "pitch_accuracy": session.get("pitch_accuracy"),
        "timing_drift_ms": session.get("timing_drift_ms"),
        "mistakes_count": session.get("mistakes_count"),
        "started_at": session.get("started_at"),
        "ended_at": session.get("ended_at"),
    }


# Serve React frontend (if available)
frontend_dir = "frontend/dist"
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
