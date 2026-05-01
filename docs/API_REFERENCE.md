# MAIstro API Reference

Base URL: `http://localhost:8000` (dev) or `https://api.maistro.dev` (prod)

## Health & Status

### `GET /health`
Server health check and system status.

**Response (200 OK):**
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

## Sheet Management

### `POST /upload-sheet`
Upload a music sheet image for optical music recognition (OMR).

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (PNG, JPG, max 10 MB)

**Response (200 OK):**
```json
{
  "sheet_id": "uuid-abc123",
  "filename": "bach_prelude.png",
  "notes_count": 24,
  "difficulty_score": 0.68,
  "musicxml": "<score-partwise><part-list>...</part-list>...</score-partwise>",
  "timestamp": "2026-04-25T12:34:56.789Z"
}
```

**Errors:**
- `400 Bad Request`: Invalid file format or too large
- `413 Payload Too Large`: File exceeds 10 MB

---

### `GET /sheet/{sheet_id}`
Retrieve metadata for a previously uploaded sheet.

**Parameters:**
- `sheet_id` (string, path): The sheet identifier

**Response (200 OK):**
```json
{
  "sheet_id": "uuid-abc123",
  "filename": "bach_prelude.png",
  "notes_count": 24,
  "difficulty_score": 0.68,
  "uploaded_at": "2026-04-25T12:34:56.789Z"
}
```

**Errors:**
- `404 Not Found`: Sheet not found

---

## Sessions

### `POST /session/start`
Start a new practice session.

**Request Body (JSON):**
```json
{
  "tempo": 120,
  "enable_metronome": true,
  "enable_feedback": true
}
```

**Response (200 OK):**
```json
{
  "session_id": "uuid-def456",
  "sheet_id": "uuid-abc123",
  "config": {
    "tempo": 120,
    "enable_metronome": true,
    "enable_feedback": true
  },
  "started_at": "2026-04-25T12:34:56.789Z"
}
```

---

### `POST /session/{session_id}/end`
Finalize a practice session and compute metrics.

**Parameters:**
- `session_id` (string, path): Session identifier

**Response (200 OK):**
```json
{
  "session_id": "uuid-def456",
  "pitch_accuracy": 0.82,
  "timing_drift_ms": 7.3,
  "mistakes_count": 4,
  "ended_at": "2026-04-25T12:45:00.123Z"
}
```

**Errors:**
- `404 Not Found`: Session not found

---

### `GET /stats/{session_id}`
Get detailed statistics for a completed session.

**Parameters:**
- `session_id` (string, path): Session identifier

**Response (200 OK):**
```json
{
  "session_id": "uuid-def456",
  "pitch_frames_count": 1200,
  "pitch_accuracy": 0.82,
  "timing_drift_ms": 7.3,
  "mistakes_count": 4,
  "started_at": "2026-04-25T12:34:56.789Z",
  "ended_at": "2026-04-25T12:45:00.123Z"
}
```

**Errors:**
- `404 Not Found`: Session not found

---

## WebSocket: Real-Time Feedback

### `WS /ws/practice/{session_id}`
Bidirectional WebSocket for real-time practice feedback.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/practice/uuid-def456');
```

#### Client → Server Messages

**Audio Frame:**
```json
{
  "type": "audio_frame",
  "audio": [0.001, -0.002, 0.003, ...]
}
```

**Metronome Click Acknowledgment:**
```json
{
  "type": "metronome_click"
}
```

**End Session:**
```json
{
  "type": "end"
}
```

#### Server → Client Messages

**Pitch Update:**
```json
{
  "type": "pitch_update",
  "frequency": 442.5,
  "note_name": "A4",
  "confidence": 0.95,
  "expected_freq": 440.0,
  "cent_diff": 7.8
}
```

- `frequency`: Estimated frequency in Hz
- `note_name`: Human-readable note name (e.g., "C4", "A#5")
- `confidence`: Model confidence (0–1)
- `expected_freq`: Target frequency for current note
- `cent_diff`: Difference in cents (±100 = ±1 semitone)
  - Positive: pitch too high
  - Negative: pitch too low

**Mistake Detected:**
```json
{
  "type": "mistake",
  "message": "Pitch off by 67 cents",
  "note_index": 5
}
```

**Metronome Acknowledgment:**
```json
{
  "type": "metronome_ack",
  "timestamp": "2026-04-25T12:34:56.789Z"
}
```

**Error:**
```json
{
  "type": "error",
  "code": "PITCH_ESTIMATION_FAILED",
  "message": "Could not estimate pitch from audio frame"
}
```

---

## Data Models

### `PitchFrame`
Single pitch estimation result.

```json
{
  "timestamp": 0.5,
  "frequency": 440.0,
  "confidence": 0.92
}
```

### `SheetMetadata`
Music sheet information.

```json
{
  "sheet_id": "uuid-abc123",
  "filename": "sheet.png",
  "notes_count": 24,
  "duration_seconds": 45.0,
  "difficulty_score": 0.68,
  "uploaded_at": "2026-04-25T12:00:00.000Z"
}
```

### `PracticeSession`
Session record with metrics.

```json
{
  "session_id": "uuid-def456",
  "sheet_id": "uuid-abc123",
  "started_at": "2026-04-25T12:34:56.789Z",
  "ended_at": "2026-04-25T12:45:00.123Z",
  "pitch_accuracy": 0.82,
  "timing_drift_ms": 7.3,
  "mistakes": 4
}
```

### `FeedbackMessage`
Real-time feedback from the system.

```json
{
  "type": "pitch_error",
  "note_index": 5,
  "frequency_expected": 440.0,
  "frequency_actual": 442.5,
  "message": "Pitch high by 7.8 cents",
  "timestamp": 1.23
}
```

---

## Status Codes

| Code | Meaning |
|------|---------|
| `200 OK` | Success |
| `400 Bad Request` | Invalid input (e.g., missing field) |
| `404 Not Found` | Resource not found |
| `413 Payload Too Large` | File upload exceeds limit |
| `500 Internal Server Error` | Backend error (check logs) |

---

## Example Workflows

### 1. Simple Practice Session

```javascript
// 1. Start session
const sessionRes = await fetch('http://localhost:8000/session/start', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ tempo: 120, enable_feedback: true })
});
const { session_id } = await sessionRes.json();

// 2. Connect WebSocket
const ws = new WebSocket(`ws://localhost:8000/ws/practice/${session_id}`);
ws.onmessage = (e) => {
  const msg = JSON.parse(e.data);
  console.log(`Pitch: ${msg.frequency} Hz, Diff: ${msg.cent_diff}¢`);
};

// 3. Send audio frames (from Web Audio API)
ws.send(JSON.stringify({
  type: 'audio_frame',
  audio: audioBuffer
}));

// 4. End session
await fetch(`http://localhost:8000/session/${session_id}/end`, {
  method: 'POST'
});

// 5. Get stats
const statsRes = await fetch(`http://localhost:8000/stats/${session_id}`);
const stats = await statsRes.json();
console.log(`Accuracy: ${stats.pitch_accuracy * 100}%`);
```

### 2. Upload & Analyze Sheet

```javascript
const form = new FormData();
form.append('file', sheetFile);

const uploadRes = await fetch('http://localhost:8000/upload-sheet', {
  method: 'POST',
  body: form
});

const sheet = await uploadRes.json();
console.log(`Difficulty: ${sheet.difficulty_score}`);
console.log(`Notes: ${sheet.notes_count}`);
console.log(`MusicXML:\n${sheet.musicxml}`);
```

---

## Rate Limiting

- **Development**: No rate limiting
- **Production**: 100 requests/minute per IP (configurable)

---

## CORS

### Development
- Allow-Origin: `*`
- Allow-Methods: `*`
- Allow-Headers: `*`

### Production
- Allow-Origin: `https://maistro.dev`
- Allow-Methods: `GET, POST, OPTIONS`
- Allow-Headers: `Content-Type`

---

## Authentication (Future)

Currently, no authentication is required. In production v2, expect:
- JWT bearer tokens
- OAuth 2.0 (Google/GitHub)
- API key authentication

---

## Changelog

### v1.0.0 (2026-04-25)
- Initial release
- Sheet upload (OMR)
- Real-time pitch feedback
- Session management
- Practice analytics

### v1.1.0 (planned)
- User authentication
- Cloud backup
- Progress dashboard
- Ensemble mode

---

For implementation details, see [ARCHITECTURE.md](./ARCHITECTURE.md).
