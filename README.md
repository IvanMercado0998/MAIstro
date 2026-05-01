# MAIstro – AI-Powered Music Practice Assistant

> A self-contained, real-time music practice system that runs on Raspberry Pi 5, with live pitch estimation, optical music recognition (OMR), visual feedback, and practice analytics.

## Overview

MAIstro** helps musicians practice with AI-powered feedback:
- Sheet Music Recognition** – Upload PNG/JPG images, automatic OMR converts to MusicXML
- Real-Time Pitch Detection** – CREPE pitch estimator (< 30 ms latency)
- Visual Feedback** – Mistakes highlighted on live score viewer
- Metronome & Sync** – Tone.js + MQTT for hardware metronome
- Practice Analytics** – Session logs, accuracy tracking, difficulty scores
- All-in-One** – FastAPI backend + React frontend + SQLite, dockerized

## Quick Start (Development)

### Prerequisites
- Docker & Docker Compose** (or Python 3.12 + Node 20 locally)
- 4GB+ RAM (8GB recommended)

### Option 1: Docker (Recommended)

```bash
# Clone or extract the repo
cd maistro

# Start all services
docker-compose up --build

# Wait 30 seconds for containers to stabilize
# Open browser:
#   Frontend:  http://localhost:3000
#   Backend:   http://localhost:8000
#   Health:    http://localhost:8000/health
```

### Option 2: Local Development

#### Backend
```bash
cd backend
pip install -r requirements.txt
python main.py
# FastAPI runs at http://localhost:8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
# Vite dev server at http://localhost:5173
```

## Project Structure

```
maistro/
├── backend/
│   ├── main.py               # FastAPI app (routes, WebSocket)
│   ├── audio.py              # sounddevice streaming
│   ├── model.py              # CREPE, OMR, difficulty classifier
│   ├── db.py                 # SQLite wrapper
│   ├── schemas.py            # Pydantic models
│   ├── utils.py              # Helper functions
│   ├── requirements.txt
│   ├── Dockerfile
│   └── models/               # Pre-trained models (tflite, onnx, pkl)
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── store.js          # Zustand state management
│   │   ├── index.css         # Tailwind
│   │   ├── components/
│   │   │   ├── Header.jsx
│   │   │   ├── Controls.jsx
│   │   │   ├── ScoreViewer.jsx
│   │   │   ├── Metronome.jsx
│   │   │   └── FeedbackOverlay.jsx
│   │   └── api/
│   │       └── client.js     # Axios + WebSocket client
│   ├── public/
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
│
├── .vscode/
│   ├── launch.json           # Debug configs
│   ├── settings.json
│   └── extensions.json
│
├── .devcontainer/
│   └── devcontainer.json     # Remote Container setup
│
├── config/
│   └── mosquitto.conf        # MQTT broker
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 🛠 Key Technologies

| Layer | Tech | Version | Purpose |
|-------|------|---------|---------|
| **Backend** | FastAPI | 0.111 | REST + WebSocket API |
| **Audio** | sounddevice | 0.5 | Low-latency PCM capture |
| **Pitch** | CREPE (TFLite) | 2.0 | Real-time monophonic pitch |
| **OMR** | Oemer | 0.3 | Sheet music → MusicXML |
| **ML** | scikit-learn | 1.5 | Difficulty classification |
| **Database** | SQLite | 3.46 | Local session storage |
| **Frontend** | React | 18.2 | UI components |
| **Bundler** | Vite | 5.0 | Fast hot reload |
| **Styling** | Tailwind CSS | 3.4 | Utility-first design |
| **Audio/Music** | Tone.js | 14.8 | Metronome playback |
| **State** | Zustand | 4.4 | Global state management |
| **Server** | Uvicorn | 0.30 | ASGI server |
| **Proxy** | nginx | alpine | Static files + reverse proxy |
| **Messaging** | MQTT | 2.0 | Hardware sync (optional) |

## Features

### 1. Sheet Music Upload
- Upload PNG/JPG of sheet music
- Automatic OMR (optical music recognition)
- Difficulty score (0–1)
- Notes count and estimated duration

### 2. Real-Time Practice
- Start a session with custom tempo (40–200 BPM)
- Metronome click (Tone.js synth)
- Pitch captured from mic/I²S input
- Live feedback on score viewer

### 3. Feedback System
- **Pitch accuracy**: Real-time frequency display
- **Cent difference**: How many cents off target
- **Confidence**: Model confidence in pitch estimation
- **Mistakes**: Logged and highlighted

### 4. Analytics
- Per-session metrics (accuracy, drift, mistakes)
- Pitch data logged to SQLite
- Export ready for progress tracking

## API Endpoints

### REST
- `GET /health` – Server health check
- `POST /upload-sheet` – Upload sheet image (returns sheet_id)
- `POST /session/start` – Start new session
- `POST /session/{session_id}/end` – End session + get summary
- `GET /stats/{session_id}` – Session statistics
- `GET /sheet/{sheet_id}` – Retrieve sheet metadata

### WebSocket
- `WS /ws/practice/{session_id}` – Real-time pitch feedback
  - Send: `{"type": "audio_frame", "audio": [...]}`
  - Receive: `{"type": "pitch_update", "frequency": 440, ...}`

## Latency Targets

| Component | Target | Typical |
|-----------|--------|---------|
| Audio capture | ≤ 5 ms | ~2.5 ms (ALSA, 256-sample buffer) |
| Pitch estimation | ≤ 30 ms | ~25 ms (CREPE TFLite on Pi 5) |
| Visual update | ≤ 20 ms | ~18 ms (WebSocket + React) |
| **Total round-trip** | **≤ 70 ms** | **~50 ms** |

## Hardware Notes

### Recommended: Raspberry Pi 5 (8 GB)
- CPU: Quad-core 2.4 GHz Cortex-A76
- RAM: 8 GiB LPDDR4
- GPU: VideoCore VII
- Cost: ~$85
- **Inference speed**: CREPE ~25 ms (CPU), ~5 ms (Edge TPU)

### Budget: Raspberry Pi 4 (8 GB)
- CPU: Quad-core 1.5 GHz Cortex-A72
- RAM: 8 GiB
- Cost: ~$75
- **Inference speed**: CREPE ~30 ms (CPU)

### Bill of Materials (BOM)
| Item | Cost | Notes |
|------|------|-------|
| Raspberry Pi 5 (8 GB) | $85 | Main SBC |
| USB-C Power (5V 4A) | $30 | GaN charger recommended |
| MEMS Mic (ICS-43434) | $12 | I²S digital output |
| MAX98357A DAC | $8 | I²S audio output |
| 7" Touchscreen | $80 | Official Pi display |
| 64 GB microSD (A2) | $12 | OS + models + logs |
| Google Coral Edge-TPU | $70 | *Optional* – 5× speedup |
| **Total (no TPU)** | **~$312** | |
| **With Edge-TPU** | **~$382** | |

## Configuration

### Environment Variables
Create a `.env` file in the root:
```bash
# Backend
PYTHONUNBUFFERED=1
ENVIRONMENT=development

# Audio (if using custom mic/speaker)
AUDIO_DEVICE_ID=0
SAMPLE_RATE=44100

# Frontend
VITE_API_BASE=http://localhost:8000
```

### I²S Audio on Raspberry Pi
Edit `/boot/config.txt`:
```ini
dtoverlay=i2s-mic,bitclock=24,frameclock=48
dtoverlay=max98357a
```

Then restart:
```bash
sudo reboot
```

## 🧪 Testing

### Backend (pytest)
```bash
cd backend
pip install pytest pytest-asyncio
pytest tests/
```

### Frontend (Vitest)
```bash
cd frontend
npm run test
```

## 📚 Documentation

- **[ARCHITECTURE.md](./docs/ARCHITECTURE.md)** – System design, data flow, latency strategy
- **[DEPLOYMENT.md](./docs/DEPLOYMENT.md)** – Production deployment, OTA updates
- **[API_REFERENCE.md](./docs/API_REFERENCE.md)** – Detailed endpoint docs
- **[HARDWARE_GUIDE.md](./docs/HARDWARE_GUIDE.md)** – Pi setup, wiring, kernel tuning

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.12+

# Reinstall dependencies
pip install --upgrade -r backend/requirements.txt

# Check if port 8000 is in use
lsof -i :8000
```

### Frontend won't load
```bash
# Clear node_modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### No audio input
```bash
# List audio devices (Linux)
python -m sounddevice

# Check ALSA config
aplay -l

# Check I²S overlay (Pi)
vcgencmd get_config int | grep i2s
```

### Metronome not synced
- Ensure NTP is running: `timedatectl status`
- Check MQTT broker: `mosquitto_pub -h localhost -t test -m "hello"`

## 🚀 Deployment

### Docker Swarm / Production
```bash
docker stack deploy -c docker-compose.yml maistro
```

### Kubernetes (Helm)
```bash
helm install maistro ./helm/
```

See [DEPLOYMENT.md](./docs/DEPLOYMENT.md) for details.

## 🎓 Future Enhancements

- [ ] Polyphonic instrument support (Demucs source separation)
- [ ] Ensemble mode (multiple Pi nodes + shared clock)
- [ ] Student progress dashboard (Flask Admin)
- [ ] Voice-based feedback (Coqui TTS)
- [ ] Battery operation (Pi UPS HAT)
- [ ] MEI / Kern notation support
- [ ] Mobile app (React Native)

## 📄 License

MIT License – See LICENSE file.

## 🙋 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit: `git commit -m "Add amazing feature"`
4. Push: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📞 Support

- **Issues**: Open a GitHub issue
- **Discussions**: GitHub Discussions
- **Docs**: See `/docs` directory
- **Email**: contact@maistro.dev

---

**Made with ❤️ for music educators and practice enthusiasts.**
