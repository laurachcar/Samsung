import subprocess
import tempfile
from typing import Callable

Transcriber = Callable[[str], str]


def extract_audio(video_path: str) -> str:
    audio_path = tempfile.mktemp(suffix=".wav")
    subprocess.run(
        ["ffmpeg", "-y", "-i", video_path, "-vn", "-ac", "1", "-ar", "16000", audio_path],
        check=True,
        capture_output=True,
    )
    return audio_path


def openai_whisper_transcriber(api_key: str) -> Transcriber:
    def transcribe(audio_path: str) -> str:
        import requests

        with open(audio_path, "rb") as f:
            resp = requests.post(
                "https://api.openai.com/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {api_key}"},
                files={"file": f},
                data={"model": "whisper-1"},
                timeout=120,
            )
        resp.raise_for_status()
        return resp.json()["text"]

    return transcribe


def ingest_reference_video(video_path: str, transcriber: Transcriber) -> tuple[str, str]:
    """Extracts the reference audio + its transcript from a video the user
    provides, for voice cloning and style reference — never for training a
    face model. Returns (audio_path, transcript)."""
    audio_path = extract_audio(video_path)
    transcript = transcriber(audio_path)
    return audio_path, transcript
