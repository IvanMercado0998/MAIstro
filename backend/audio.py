"""Audio capture and streaming module for real-time pitch estimation."""
import asyncio
import numpy as np
import sounddevice as sd
from collections import deque
from typing import Callable, Optional
import threading


class AudioStreamer:
    """Manages low-latency audio capture via sounddevice."""

    def __init__(self, sample_rate: int = 44100, buffer_size: int = 256):
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        self.audio_queue = deque(maxlen=sample_rate)  # 1 second buffer
        self.stream = None
        self.is_running = False
        self.callback_fn: Optional[Callable] = None
        self._lock = threading.Lock()

    def audio_callback(self, indata: np.ndarray, frames: int, time_info, status):
        """Callback for sounddevice stream."""
        if status:
            print(f"[audio] Status warning: {status}")

        with self._lock:
            # Add incoming audio frames to queue
            for sample in indata.flatten():
                self.audio_queue.append(sample)

        # Call external callback if registered
        if self.callback_fn:
            self.callback_fn(indata.copy(), frames)

    def start(self, callback_fn: Optional[Callable] = None):
        """Start audio capture stream."""
        self.callback_fn = callback_fn
        self.is_running = True

        try:
            self.stream = sd.InputStream(
                channels=1,
                samplerate=self.sample_rate,
                blocksize=self.buffer_size,
                callback=self.audio_callback,
            )
            self.stream.start()
            print(f"[audio] Stream started: {self.sample_rate} Hz, {self.buffer_size} block size")
        except Exception as e:
            print(f"[audio] Error starting stream: {e}")
            self.is_running = False

    def stop(self):
        """Stop audio capture stream."""
        self.is_running = False
        if self.stream:
            self.stream.stop()
            self.stream.close()
            print("[audio] Stream stopped")

    def get_frame(self, frame_size: int = 2048) -> Optional[np.ndarray]:
        """Get a frame of audio from the buffer."""
        with self._lock:
            if len(self.audio_queue) >= frame_size:
                frame = np.array(list(self.audio_queue)[-frame_size:])
                return frame.astype(np.float32)
        return None

    def get_buffer_state(self) -> dict:
        """Return current buffer occupancy."""
        with self._lock:
            return {
                "queue_size": len(self.audio_queue),
                "sample_rate": self.sample_rate,
                "is_running": self.is_running,
            }
