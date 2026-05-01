"""SQLite database management for practice sessions and metrics."""
import sqlite3
import json
from datetime import datetime
from typing import Optional, List
import os


class DB:
    """SQLite wrapper for MAIstro practice data."""

    def __init__(self, db_path: str = "data/maistro.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_db()

    def init_db(self):
        """Initialize database schema."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        # Sheets table
        c.execute("""
            CREATE TABLE IF NOT EXISTS sheets (
                sheet_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                notes_count INTEGER,
                duration_seconds REAL,
                difficulty_score REAL,
                musicxml_data TEXT,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Sessions table
        c.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                sheet_id TEXT NOT NULL,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ended_at TIMESTAMP,
                pitch_accuracy REAL,
                timing_drift_ms REAL,
                mistakes_count INTEGER DEFAULT 0,
                FOREIGN KEY (sheet_id) REFERENCES sheets(sheet_id)
            )
        """)

        # Pitch data table (for streaming)
        c.execute("""
            CREATE TABLE IF NOT EXISTS pitch_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp REAL NOT NULL,
                frequency REAL NOT NULL,
                confidence REAL NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        """)

        # Mistakes log
        c.execute("""
            CREATE TABLE IF NOT EXISTS mistakes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                note_index INTEGER NOT NULL,
                expected_freq REAL,
                actual_freq REAL,
                error_type TEXT,
                timestamp REAL,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        """)

        conn.commit()
        conn.close()

    def save_sheet(self, sheet_id: str, filename: str, notes_count: int,
                   duration: float, difficulty: Optional[float], musicxml: str):
        """Save sheet metadata."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("""
            INSERT INTO sheets (sheet_id, filename, notes_count, duration_seconds,
                               difficulty_score, musicxml_data)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (sheet_id, filename, notes_count, duration, difficulty, musicxml))
        conn.commit()
        conn.close()

    def start_session(self, session_id: str, sheet_id: str):
        """Create a new practice session."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("""
            INSERT INTO sessions (session_id, sheet_id)
            VALUES (?, ?)
        """, (session_id, sheet_id))
        conn.commit()
        conn.close()

    def save_pitch_frame(self, session_id: str, timestamp: float, freq: float, confidence: float):
        """Log a pitch estimation frame."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("""
            INSERT INTO pitch_data (session_id, timestamp, frequency, confidence)
            VALUES (?, ?, ?, ?)
        """, (session_id, timestamp, freq, confidence))
        conn.commit()
        conn.close()

    def log_mistake(self, session_id: str, note_idx: int, expected: float, actual: float, error_type: str, ts: float):
        """Log a mistake."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("""
            INSERT INTO mistakes (session_id, note_index, expected_freq, actual_freq, error_type, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (session_id, note_idx, expected, actual, error_type, ts))
        conn.commit()
        conn.close()

    def end_session(self, session_id: str, pitch_acc: Optional[float], timing_drift: Optional[float], mistakes: int):
        """Finalize a session."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("""
            UPDATE sessions
            SET ended_at = CURRENT_TIMESTAMP, pitch_accuracy = ?, timing_drift_ms = ?, mistakes_count = ?
            WHERE session_id = ?
        """, (pitch_acc, timing_drift, mistakes, session_id))
        conn.commit()
        conn.close()

    def get_session(self, session_id: str) -> Optional[dict]:
        """Retrieve session data."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,))
        row = c.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_pitch_data(self, session_id: str) -> List[dict]:
        """Get all pitch frames for a session."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM pitch_data WHERE session_id = ? ORDER BY timestamp", (session_id,))
        rows = c.fetchall()
        conn.close()
        return [dict(row) for row in rows]
