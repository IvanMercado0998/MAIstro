# MAIstro System Architecture

## Overview Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    User (Touchscreen)                        │
│                   React UI + OSMD                            │
└────────────────────┬────────────────────────────────────────┘
                     │ WebSocket
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │   Audio I/O  │  │ AI Models    │  │ SQLite DB    │       │
│  │ (sounddevice)│  │(CREPE, OMR)  │  │ (sessions)   │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└────────────────────┬────────────────────────────────────────┘
                     │ I²S + GPIO
                     ▼
┌─────────────────────────────────────────────────────────────┐
│           Raspberry Pi 5 Hardware                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ ICS-43434    │  │   ALSA PCM   │  │ MAX98357A    │       │
│  │  MEMS Mic    │  │   Kernel     │  │  I²S DAC     │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow: Practice Session

### 1. Initialize Session
```
User clicks "Start Practice"
  ↓
Frontend: POST /session/start (tempo, config)
  ↓
Backend: Create session record in SQLite
  ↓
Return: session_id, sheet_id
  ↓
Frontend: Open WebSocket /ws/practice/{session_id}
```

### 2. Real-Time Audio Processing
```
Audio Input (ICS-43434 mic via I²S)
  ↓
ALSA (kernel PCM driver)
  ↓
sounddevice (Python read buffer)
  ↓
FastAPI audio_callback() [high-priority thread]
  ↓
Split into 10 ms frames
  ↓
CREPE TFLite inference (25 ms)
  ↓
Frequency + confidence output
  ↓
WebSocket send to frontend
  ↓
React state update → visual feedback
  ↓
SQLite log pitch frame + detect mistakes
```

### 3. Mistake Detection
```
Pitch estimate: 440 Hz
Expected: 442 Hz
Cent difference: abs(1200 * log₂(440/442)) ≈ -7.9¢

if |cent_diff| > 50:
  ↓
  Log to mistakes table
  ↓
  Send "mistake" message over WebSocket
  ↓
  Frontend highlight note on score
```

### 4. End Session
```
User clicks "End Practice"
  ↓
Frontend: POST /session/{session_id}/end
  ↓
Backend:
  - Calculate pitch_accuracy (% frames within ±50¢)
  - Calculate timing_drift (std dev of note onset times)
  - Count mistakes
  - Update session record
  ↓
Frontend: Display summary (accuracy, mistakes, stats)
  ↓
SQLite: Session finalized, data persisted
```

## Component Responsibilities

### Backend

#### `main.py` (FastAPI)
- REST endpoints for sheet upload, session management
- WebSocket handler for real-time pitch feedback
- Request/response serialization
- CORS middleware, health checks

#### `audio.py` (AudioStreamer)
- Manages sounddevice input stream
- Buffering (1 second circular buffer)
- Callback-based frame extraction
- Real-time scheduler integration

#### `model.py` (AIModel)
- Loads CREPE TFLite, Oemer ONNX, difficulty classifier
- Wraps inference functions
- Handles model versioning (Git LFS)
- Fallback to mock inference if model not found

#### `db.py` (SQLite Wrapper)
- Schema: sheets, sessions, pitch_data, mistakes
- CRUD operations for sessions and metrics
- Efficient querying for analytics

#### `schemas.py` (Pydantic)
- Request/response validation
- Type hints for IDE autocomplete
- Automatic OpenAPI documentation

#### `utils.py`
- Time sync (NTP, ISO formatting)
- Frequency ↔ note name conversion
- Cent calculation
- Audio statistics

### Frontend

#### `App.jsx`
- Layout: header, score viewer, controls, metronome, feedback
- Session lifecycle management
- Error handling

#### `store.js` (Zustand)
- Global state: session, audio, feedback, UI toggles
- No Redux/Redux Thunk boilerplate
- Reactive updates to all components

#### `components/Header.jsx`
- Title, session status badge
- Connection indicator

#### `components/Controls.jsx`
- Start/end session buttons
- Sheet upload
- Settings (toggles for metronome, feedback)

#### `components/ScoreViewer.jsx`
- Canvas rendering of music staff + notes
- Cursor position (current note)
- Mistake highlighting (red overlay)

#### `components/Metronome.jsx`
- Tone.js synth for click sound
- BPM slider (40–200)
- Play/stop toggle

#### `components/FeedbackOverlay.jsx`
- Current frequency display
- Pitch accuracy bar (green ✓ → yellow ⚠ → red ✗)
- Confidence meter
- Mistake count
- Recent issues list

#### `api/client.js`
- Axios HTTP client
- WebSocket factory function
- API endpoint URLs (dev vs. prod)

## Latency Budget

| Stage | Target | Typical | Notes |
|-------|--------|---------|-------|
| Audio input → buffer | 2.5 ms | 256 samples @ 44.1 kHz |
| Buffer read | 1 ms | Frame extraction |
| CREPE inference | 25 ms | TFLite on Pi 5 CPU (single core) |
| Pitch processing | 2 ms | Freq extraction + DB update |
| WebSocket send | 3 ms | Network round-trip |
| React render | 8 ms | State update + requestAnimationFrame |
| Browser audio playback | 20 ms | AudioContext scheduling |
| **Total** | **~70 ms** | Below human perception threshold (~150 ms) |

With Edge TPU: CREPE → 5 ms, Total → 45 ms ✨

## Thread Model

### Backend Threads
```
Main (Uvicorn)
  ├─ FastAPI request handler (thread pool)
  │   ├─ POST /upload-sheet
  │   ├─ POST /session/start
  │   └─ GET /stats/{session_id}
  ├─ WebSocket handler (async)
  │   └─ /ws/practice/{session_id}
  └─ Audio thread (high-priority rt)
      └─ sounddevice callback (rtprio=99)
          ├─ CREPE inference
          └─ SQLite write (async)
```

### Frontend Threads
```
Main (Browser)
  ├─ React event loop
  │   ├─ State updates (Zustand)
  │   └─ Re-renders
  ├─ WebSocket listener
  │   └─ Message receive → state update
  ├─ Canvas render loop
  │   └─ requestAnimationFrame
  └─ Audio (Web Audio API)
      └─ Tone.js synth + scheduling
```

## Database Schema

### `sheets` table
```sql
sheet_id TEXT PRIMARY KEY
filename TEXT
notes_count INTEGER
duration_seconds REAL
difficulty_score REAL (0-1)
musicxml_data TEXT
uploaded_at TIMESTAMP
```

### `sessions` table
```sql
session_id TEXT PRIMARY KEY
sheet_id TEXT FOREIGN KEY
started_at TIMESTAMP
ended_at TIMESTAMP
pitch_accuracy REAL (0-1)
timing_drift_ms REAL
mistakes_count INTEGER
```

### `pitch_data` table
```sql
id INTEGER PRIMARY KEY
session_id TEXT FOREIGN KEY
timestamp REAL
frequency REAL (Hz)
confidence REAL (0-1)
```

### `mistakes` table
```sql
id INTEGER PRIMARY KEY
session_id TEXT FOREIGN KEY
note_index INTEGER
expected_freq REAL
actual_freq REAL
error_type TEXT ('pitch_error', 'timing_error')
timestamp REAL
```

## Model Pipeline

### CREPE (Pitch Estimation)
- **Input**: 16 kHz mono audio (512 samples = ~32 ms window)
- **Output**: Frequency (Hz) + confidence (0–1)
- **Format**: TensorFlow Lite (quantized int8)
- **Size**: ~2 MB
- **Latency**: 25 ms (Pi 5 CPU) or 5 ms (Edge TPU)

### Oemer (OMR)
- **Input**: Sheet music PNG/JPG
- **Output**: MusicXML with recognized notes
- **Format**: ONNX (OpenCV DNN)
- **Size**: ~12 MB
- **Latency**: 120 ms per page (CPU)

### Difficulty Classifier
- **Input**: MusicXML feature vector (note density, intervals, etc.)
- **Output**: Difficulty score (0–1)
- **Format**: scikit-learn RandomForest pickle
- **Size**: ~0.5 MB
- **Latency**: < 5 ms

## Deployment Topology

### Docker Compose (Development)
```
Host
├─ backend:8000 (FastAPI + CREPE)
├─ frontend:3000 (nginx + React)
└─ mqtt:1883 (Mosquitto)
```

### Kubernetes (Production)
```
Namespace: maistro
├─ Deployment: backend (3 replicas)
├─ Deployment: frontend (2 replicas)
├─ StatefulSet: mqtt (1 replica)
├─ Service: backend-svc (ClusterIP)
├─ Service: frontend-svc (LoadBalancer)
└─ PersistentVolumeClaim: data
```

### Raspberry Pi (Edge)
```
Systemd services:
├─ maistro-backend.service (FastAPI)
├─ maistro-audio.service (ALSA tuning)
└─ maistro-frontend.service (nginx)

Or Docker:
docker run --privileged -p 8000:8000 maistro-backend
```

## Security Considerations

- **No authentication** in v1 (classroom/personal use)
- **CORS enabled** for local dev only (restrict in prod)
- **Input validation** via Pydantic schemas
- **Database**: SQLite (file-based, no network exposure)
- **WebSocket**: Same-origin policy (browser enforced)
- **Audio**: No cloud upload (local processing only)

## Extensibility Points

### Add Custom Model
1. Place `.tflite` / `.onnx` / `.pkl` in `backend/models/`
2. Load in `model.py` init
3. Call in appropriate endpoint

### Add Audio Effect
1. Subclass `AudioStreamer` in `audio.py`
2. Override `audio_callback()`
3. Chain with existing logic

### Add Frontend Component
1. Create `.jsx` in `frontend/src/components/`
2. Import in `App.jsx`
3. Connect to Zustand store for state

### Add Endpoint
1. Define Pydantic schema in `schemas.py`
2. Add route in `main.py`
3. Document in OpenAPI (auto-generated)

## Monitoring & Observability

### Prometheus Metrics (Optional)
```
maistro_pitch_accuracy
maistro_inference_latency_ms
maistro_mistakes_per_session
maistro_websocket_connections_active
```

### Logging
```
[tag] message format
[audio] Stream started: 44100 Hz
[model] CREPE inference: 25 ms
[session] Started session abc123
[error] Upload failed: invalid format
```

### Health Checks
- `GET /health` – Backend alive?
- `docker-compose ps` – All containers running?
- `lsof -i :8000` – Port available?

---

See [API_REFERENCE.md](./API_REFERENCE.md) for endpoint details.
