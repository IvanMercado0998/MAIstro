"""Utility functions for logging, time sync, and helper tasks."""
import uuid
from datetime import datetime, timezone
import numpy as np


def now_iso() -> str:
    """Return current UTC time in ISO format."""
    return datetime.now(timezone.utc).isoformat()


def generate_id() -> str:
    """Generate a unique ID."""
    return str(uuid.uuid4())


def freq_to_note_name(frequency: float) -> str:
    """Convert frequency (Hz) to note name (e.g., 'A4')."""
    if frequency <= 0:
        return "---"
    
    # A4 = 440 Hz
    A4_FREQ = 440
    A4_MIDI = 69
    
    # Calculate MIDI note number
    midi_note = A4_MIDI + 12 * np.log2(frequency / A4_FREQ)
    midi_note = int(round(midi_note))
    
    # Map MIDI to note name
    notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    note_name = notes[midi_note % 12]
    octave = (midi_note // 12) - 1
    
    return f"{note_name}{octave}"


def freq_diff_cents(freq1: float, freq2: float) -> float:
    """Calculate frequency difference in cents (1/100 semitone)."""
    if freq1 <= 0 or freq2 <= 0:
        return 0.0
    return 1200 * np.log2(freq2 / freq1)


def get_buffer_stats(buffer: np.ndarray) -> dict:
    """Calculate RMS, peak, and spectral centroid of audio buffer."""
    if buffer is None or len(buffer) == 0:
        return {'rms': 0.0, 'peak': 0.0, 'mean': 0.0}
    
    buffer = np.asarray(buffer, dtype=np.float32)
    
    return {
        'rms': float(np.sqrt(np.mean(buffer ** 2))),
        'peak': float(np.max(np.abs(buffer))),
        'mean': float(np.mean(np.abs(buffer))),
    }


def log_message(tag: str, msg: str):
    """Formatted logging."""
    print(f"[{tag}] {msg}")
