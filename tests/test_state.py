import os
import tempfile

from ai_avatar.state import ensure_avatar, ensure_voice, load_state


class FakeProvider:
    def __init__(self):
        self.face_calls = 0
        self.voice_calls = 0

    def create_synthetic_face(self, description: str) -> str:
        self.face_calls += 1
        return "fake-avatar-id"

    def clone_voice(self, reference_audio_path: str) -> str:
        self.voice_calls += 1
        return "fake-voice-id"


def test_ensure_avatar_creates_face_only_once():
    provider = FakeProvider()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "state.json")

        state1 = ensure_avatar(provider, path, "a face never seen before")
        state2 = ensure_avatar(provider, path, "a completely different description")

        assert provider.face_calls == 1
        assert state1.avatar_id == state2.avatar_id == "fake-avatar-id"
        assert state1.face_description == "a face never seen before"


def test_ensure_voice_persists_and_is_reused():
    provider = FakeProvider()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "state.json")

        ensure_avatar(provider, path, "a face")
        ensure_voice(provider, path, "/some/reference.wav")
        ensure_voice(provider, path, "/some/other.wav")

        assert provider.voice_calls == 1
        assert load_state(path).voice_id == "fake-voice-id"
