# 🚀 Getting Started with MAIstro

Welcome! This guide will get you up and running with MAIstro in 5 minutes.

## ⚡ Quick Start (5 minutes)

### Option 1: Docker Compose (Easiest)

```bash
# Clone or extract the project
cd maistro

# Run the one-liner setup
docker-compose up -d --build

# Wait 30 seconds for containers to start
sleep 30

# Open in browser
open http://localhost:3000
# (or https://localhost:3000 on Mac)
```

✅ Done! Frontend is at **http://localhost:3000** and Backend API at **http://localhost:8000**.

### Option 2: Automated Script

```bash
./quickstart.sh
```

Follow the interactive prompts to choose your deployment method.

### Option 3: Local Development (Python + Node)

```bash
# Terminal 1: Backend
cd backend
pip install -r requirements.txt
python main.py
# Backend runs at http://localhost:8000

# Terminal 2: Frontend
cd frontend
npm install
npm run dev
# Frontend runs at http://localhost:5173
```

---

## 📚 What You'll See

### Frontend (http://localhost:3000)

A clean music practice interface with:
- **Score Viewer** – Canvas rendering of music staff + notes
- **Controls** – Upload sheet, start/end practice session
- **Metronome** – Adjustable tempo (40–200 BPM)
- **Feedback Overlay** – Real-time pitch, confidence, mistakes

### Backend Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "ok",
  "timestamp": "2026-04-25T12:34:56.789Z",
  "audio_state": {
    "queue_size": 1024,
    "sample_rate": 44100,
    "is_running": true
  }
}
```

---

## 🎯 First Practice Session

1. **Start Session**
   - Click "▶️ Start Practice" in the Controls panel
   - A session ID is generated

2. **Upload Sheet Music** (Optional)
   - Click "📄 Upload Sheet Music"
   - Select a PNG/JPG of a score
   - System analyzes with OMR (optical music recognition)
   - Difficulty score appears

3. **Practice**
   - Click "▶️ Start" on the Metronome
   - Sing/play into your mic
   - Real-time feedback appears in the Feedback panel:
     - Current frequency
     - Pitch accuracy (confidence meter)
     - Mistakes counted

4. **End Session**
   - Click "⏹️ End Practice"
   - Summary shows: accuracy %, timing drift, mistake count

---

## 🎓 Explore the Code

### Backend Structure
```
backend/
├── main.py           # FastAPI app + routes
├── audio.py          # sounddevice streaming
├── model.py          # CREPE + OMR + classifier
├── db.py             # SQLite wrapper
├── schemas.py        # Pydantic validation
└── utils.py          # Helpers
```

### Frontend Structure
```
frontend/src/
├── App.jsx           # Main layout
├── store.js          # Zustand state
├── components/       # React components
│   ├── Header.jsx
│   ├── Controls.jsx
│   ├── ScoreViewer.jsx
│   ├── Metronome.jsx
│   └── FeedbackOverlay.jsx
└── api/client.js     # HTTP + WebSocket
```

### Key Technologies
- **Backend**: FastAPI, sounddevice, TFLite, SQLite
- **Frontend**: React, Tailwind, Tone.js, Zustand
- **Container**: Docker, Docker Compose
- **Deployment**: systemd, Kubernetes (optional)

---

## 🔍 Common Tasks

### View Logs
```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

### Stop Services
```bash
docker-compose down

# Restart
docker-compose up -d
```

### Open Backend Shell
```bash
docker-compose exec backend bash
python -c "from db import DB; print(DB().get_session('test'))"
```

### Run Tests
```bash
cd backend
python -m pytest tests/ -v
```

### Format Code
```bash
make lint format
# Or manually:
cd backend && python -m black .
cd frontend && npx prettier --write src/
```

---

## 🐛 Troubleshooting

### "Connection refused" error

**Problem**: Cannot connect to backend
```bash
Error: Cannot POST http://localhost:8000/session/start
```

**Solution**:
1. Check backend is running: `docker-compose logs backend`
2. Check port 8000: `lsof -i :8000`
3. Restart: `docker-compose down && docker-compose up -d`

### Frontend won't load

**Problem**: Blank page or 404

**Solution**:
1. Check frontend logs: `docker-compose logs -f frontend`
2. Clear browser cache: Ctrl+Shift+Delete
3. Rebuild: `docker-compose build --no-cache frontend`

### Audio not working

**Problem**: No microphone input detected

**Solution**:
```bash
# Check available audio devices
python -m sounddevice

# List ALSA devices (Linux)
arecord -l

# Test recording
arecord -d 3 /tmp/test.wav && aplay /tmp/test.wav
```

### "Port already in use"

**Problem**: 3000, 8000, or 1883 already in use

**Solution**:
```bash
# Find and kill process
lsof -i :8000
kill -9 <PID>

# Or use different ports in docker-compose.yml
```

---

## 📖 Next Steps

1. **Read the Architecture** → [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
   - Understand data flow, latency budget, database schema

2. **Customize Components** → Edit `frontend/src/components/`
   - Add new feedback visualizations
   - Customize layout and colors

3. **Add Features** → Extend `backend/main.py`
   - New API endpoints
   - Custom WebSocket messages
   - Integration with external services

4. **Deploy to Raspberry Pi** → [docs/HARDWARE_GUIDE.md](docs/HARDWARE_GUIDE.md)
   - Set up Pi 5 with I²S audio
   - Configure real-time scheduling
   - Deploy Docker containers

5. **Production Deployment** → [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
   - Docker Swarm or Kubernetes
   - SSL/HTTPS, monitoring, backups
   - Zero-downtime updates

---

## 🎯 Learning Path

### Beginner
- [ ] Run MAIstro with Docker
- [ ] Upload a sheet and start practice
- [ ] Read README.md
- [ ] Explore the code structure

### Intermediate
- [ ] Modify UI components (colors, layout)
- [ ] Add new API endpoint
- [ ] Deploy locally without Docker
- [ ] Read ARCHITECTURE.md

### Advanced
- [ ] Deploy to Raspberry Pi
- [ ] Configure I²S audio
- [ ] Integrate custom ML model
- [ ] Set up Kubernetes deployment
- [ ] Add user authentication

---

## 🚀 Tips & Tricks

### Faster Rebuilds
```bash
# Rebuild only frontend
docker-compose build frontend

# Or skip building
docker-compose up -d  # Uses cached images
```

### Live Code Reload
Frontend: Vite hot reload (automatic)
Backend: `--reload` flag enables auto-restart

### Database Inspection
```bash
# Open SQLite shell
docker-compose exec backend sqlite3 data/maistro.db

# Useful queries:
sqlite> SELECT COUNT(*) FROM sessions;
sqlite> SELECT * FROM sessions LIMIT 5;
sqlite> SELECT AVG(pitch_accuracy) FROM sessions;
```

### Generate Test Data
```bash
# In backend:
python -c "
from db import DB
from utils import generate_id
db = DB()
db.start_session(generate_id(), generate_id())
"
```

---

## 🎓 Code Examples

### Start a Session (Frontend)
```javascript
const response = await fetch('http://localhost:8000/session/start', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ tempo: 120 })
});
const { session_id } = await response.json();
```

### Upload Sheet (Frontend)
```javascript
const form = new FormData();
form.append('file', imageFile);

const response = await fetch('http://localhost:8000/upload-sheet', {
  method: 'POST',
  body: form
});
const sheet = await response.json();
console.log(`Difficulty: ${sheet.difficulty_score}`);
```

### Connect WebSocket (Frontend)
```javascript
const ws = new WebSocket(`ws://localhost:8000/ws/practice/${sessionId}`);
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  console.log(`Pitch: ${msg.frequency} Hz`);
  console.log(`Difference: ${msg.cent_diff} cents`);
};
```

### Estimate Pitch (Backend)
```python
from model import AIModel
import numpy as np

ai = AIModel()
audio = np.random.randn(44100)  # 1 second @ 44.1 kHz
freq, confidence = ai.estimate_pitch(audio)
print(f"Frequency: {freq} Hz, Confidence: {confidence}")
```

---

## 💬 Getting Help

- **Documentation**: Check `/docs` directory
- **Issues**: Open GitHub issue with error message
- **API Docs**: Visit http://localhost:8000/docs (FastAPI Swagger)
- **Code Comments**: Read inline documentation

---

## 🎉 Ready to Go!

You now have a fully functional MAIstro system running. Next steps:

1. ✅ System is running
2. 🎵 Upload some sheet music
3. 🎼 Start practicing
4. 📊 Check your accuracy stats
5. 🔧 Customize and extend!

**Questions?** Check the [docs](./docs/) folder or open an issue.

**Happy practicing! 🎵**
