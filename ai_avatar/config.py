import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    heygen_api_key: str
    transcription_api_key: str
    state_path: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            heygen_api_key=os.environ.get("HEYGEN_API_KEY", ""),
            transcription_api_key=os.environ.get("TRANSCRIPTION_API_KEY", ""),
            state_path=os.environ.get("AVATAR_STATE_PATH", ".avatar_state.json"),
        )
