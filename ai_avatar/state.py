import json
import os
from dataclasses import asdict, dataclass, field
from typing import List, Optional


@dataclass
class AvatarState:
    avatar_id: Optional[str] = None
    face_description: Optional[str] = None
    voice_id: Optional[str] = None
    style_corpus: List[str] = field(default_factory=list)


def load_state(path: str) -> AvatarState:
    if not os.path.exists(path):
        return AvatarState()
    with open(path, "r", encoding="utf-8") as f:
        return AvatarState(**json.load(f))


def save_state(path: str, state: AvatarState) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(asdict(state), f, indent=2, ensure_ascii=False)


def ensure_avatar(provider, path: str, face_description: str) -> AvatarState:
    """Creates the synthetic face only once; every later call reuses the
    persisted avatar_id so the avatar's face never changes."""
    state = load_state(path)
    if state.avatar_id is None:
        state.avatar_id = provider.create_synthetic_face(face_description)
        state.face_description = face_description
        save_state(path, state)
    return state


def ensure_voice(provider, path: str, reference_audio_path: str) -> AvatarState:
    state = load_state(path)
    if state.voice_id is None:
        state.voice_id = provider.clone_voice(reference_audio_path)
        save_state(path, state)
    return state
