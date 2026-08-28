from abc import ABC, abstractmethod


class AvatarProvider(ABC):
    """Common interface for a synthetic-avatar video generation provider.

    Implementations must never accept a real photo of the user as input for
    face creation — `create_synthetic_face` only takes a text description.
    """

    @abstractmethod
    def create_synthetic_face(self, description: str) -> str:
        """Generates a brand-new synthetic face from a text description and
        returns a stable avatar_id to reuse in every future video."""

    @abstractmethod
    def clone_voice(self, reference_audio_path: str) -> str:
        """Clones a voice from a reference audio sample and returns a
        stable voice_id to reuse in every future video."""

    @abstractmethod
    def generate_video(self, script: str, avatar_id: str, voice_id: str | None) -> str:
        """Starts a video generation job and returns a job id."""

    @abstractmethod
    def get_video_status(self, job_id: str) -> dict:
        """Returns {"status": "pending"|"completed"|"failed", "video_url": str | None}."""
