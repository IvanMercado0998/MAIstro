"""ML model loading and inference for CREPE, OMR, and difficulty classification."""
import numpy as np
import tensorflow as tf
from pathlib import Path
import pickle
import onnxruntime as ort
from music21 import converter
import os


class AIModel:
    """Wrapper for all AI models used by MAIstro."""

    def __init__(self, model_dir: str = "backend/models"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.crepe_interpreter = None
        self.omer_session = None
        self.difficulty_classifier = None
        
        self._load_models()

    def _load_models(self):
        """Load or create placeholder models."""
        # CREPE TFLite
        crepe_path = self.model_dir / "crepe.tflite"
        if crepe_path.exists():
            try:
                self.crepe_interpreter = tf.lite.Interpreter(str(crepe_path))
                self.crepe_interpreter.allocate_tensors()
                print("[model] CREPE TFLite loaded")
            except Exception as e:
                print(f"[model] Warning: CREPE load failed: {e}")
        else:
            print(f"[model] CREPE model not found at {crepe_path}. Using mock inference.")

        # ONNX Runtime (Oemer OMR)
        omer_path = self.model_dir / "oemer.onnx"
        if omer_path.exists():
            try:
                self.omer_session = ort.InferenceSession(str(omer_path))
                print("[model] Oemer OMR loaded")
            except Exception as e:
                print(f"[model] Warning: Oemer load failed: {e}")
        else:
            print(f"[model] Oemer model not found at {omer_path}. Using mock inference.")

        # Difficulty classifier (Pickle)
        diff_path = self.model_dir / "diff_clf.pkl"
        if diff_path.exists():
            try:
                with open(diff_path, "rb") as f:
                    self.difficulty_classifier = pickle.load(f)
                print("[model] Difficulty classifier loaded")
            except Exception as e:
                print(f"[model] Warning: Classifier load failed: {e}")
        else:
            print(f"[model] Classifier not found at {diff_path}. Using mock inference.")

    def estimate_pitch(self, audio_frame: np.ndarray, sample_rate: int = 44100) -> tuple:
        """
        Estimate pitch from audio frame.
        Returns (frequency, confidence).
        """
        if audio_frame is None or len(audio_frame) == 0:
            return 0.0, 0.0

        # Normalize audio
        audio_frame = audio_frame.astype(np.float32)
        if np.max(np.abs(audio_frame)) > 0:
            audio_frame = audio_frame / np.max(np.abs(audio_frame))

        if self.crepe_interpreter is not None:
            try:
                # Get input and output details
                input_details = self.crepe_interpreter.get_input_details()
                output_details = self.crepe_interpreter.get_output_details()

                # Reshape audio to expected input shape (e.g., 1, num_samples)
                audio_reshaped = audio_frame.reshape(1, -1).astype(np.float32)
                
                self.crepe_interpreter.set_tensor(input_details[0]['index'], audio_reshaped)
                self.crepe_interpreter.invoke()

                # Mock output parsing (actual CREPE returns frequency bins)
                output = self.crepe_interpreter.get_tensor(output_details[0]['index'])
                
                # Simulate frequency extraction (in real use, CREPE outputs frequency bins)
                freq = float(np.argmax(output) * 10)  # Mock: scale to rough freq range
                confidence = float(np.max(output))
                
                return freq, confidence
            except Exception as e:
                print(f"[model] CREPE inference error: {e}")

        # Mock inference (no model loaded)
        return float(np.random.randint(100, 500)), float(np.random.random())

    def recognize_sheet(self, image_data: np.ndarray) -> dict:
        """
        Recognize music sheet from image.
        Returns {'notes': [...], 'difficulty': float, 'musicxml': str}
        """
        if image_data is None:
            return {'notes': [], 'difficulty': 0.0, 'musicxml': ''}

        result = {
            'notes': [],
            'difficulty': 0.5,
            'musicxml': '<score-partwise></score-partwise>',
        }

        if self.omer_session is not None:
            try:
                # Placeholder: in real use, Oemer processes the image
                # For now, return mock result
                print("[model] OMR mock inference")
            except Exception as e:
                print(f"[model] OMR inference error: {e}")

        return result

    def classify_difficulty(self, musicxml_str: str) -> float:
        """
        Classify difficulty of a score.
        Returns score between 0 and 1.
        """
        if not musicxml_str or self.difficulty_classifier is None:
            return 0.5

        try:
            # Mock: extract simple features and classify
            note_count = musicxml_str.count("<note>")
            feature = np.array([[note_count / 100.0]])  # Normalize
            
            if hasattr(self.difficulty_classifier, 'predict'):
                pred = self.difficulty_classifier.predict(feature)[0]
                return float(pred)
        except Exception as e:
            print(f"[model] Difficulty classification error: {e}")

        return 0.5
