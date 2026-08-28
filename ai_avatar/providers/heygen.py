import time

import requests

from .base import AvatarProvider

# NOTE: paths/payloads below follow HeyGen's v2 API shape as of last
# training data. Not verified live in this environment (no network egress
# to docs.heygen.com). Confirm against https://docs.heygen.com before
# using this in production.
BASE_URL = "https://api.heygen.com"


class HeyGenProvider(AvatarProvider):
    def __init__(self, api_key: str):
        self._headers = {"X-Api-Key": api_key, "Content-Type": "application/json"}

    def create_synthetic_face(self, description: str) -> str:
        resp = requests.post(
            f"{BASE_URL}/v2/photo_avatar/photo/generate",
            headers=self._headers,
            json={"appearance": description, "orientation": "square"},
            timeout=30,
        )
        resp.raise_for_status()
        generation_id = resp.json()["data"]["generation_id"]

        photo_id = self._poll(
            f"{BASE_URL}/v2/photo_avatar/generation/{generation_id}",
            result_key="image_key_list",
        )[0]

        resp = requests.post(
            f"{BASE_URL}/v2/photo_avatar/avatar_group/create",
            headers=self._headers,
            json={"name": "personal-avatar", "image_key": photo_id},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["data"]["group_id"]

    def clone_voice(self, reference_audio_path: str) -> str:
        with open(reference_audio_path, "rb") as f:
            resp = requests.post(
                f"{BASE_URL}/v2/voice/clone",
                headers={k: v for k, v in self._headers.items() if k != "Content-Type"},
                files={"audio": f},
                timeout=60,
            )
        resp.raise_for_status()
        return resp.json()["data"]["voice_id"]

    def generate_video(self, script: str, avatar_id: str, voice_id: str | None) -> str:
        voice_payload = {"type": "text", "input_text": script}
        if voice_id:
            voice_payload["voice_id"] = voice_id

        resp = requests.post(
            f"{BASE_URL}/v2/video/generate",
            headers=self._headers,
            json={
                "video_inputs": [
                    {
                        "character": {"type": "avatar", "avatar_id": avatar_id},
                        "voice": voice_payload,
                    }
                ]
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["data"]["video_id"]

    def get_video_status(self, job_id: str) -> dict:
        resp = requests.get(
            f"{BASE_URL}/v1/video_status.get",
            headers=self._headers,
            params={"video_id": job_id},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()["data"]
        return {"status": data["status"], "video_url": data.get("video_url")}

    def _poll(self, url: str, result_key: str, attempts: int = 30, delay: float = 2.0):
        for _ in range(attempts):
            resp = requests.get(url, headers=self._headers, timeout=30)
            resp.raise_for_status()
            data = resp.json()["data"]
            if data.get("status") == "success":
                return data[result_key]
            if data.get("status") == "failed":
                raise RuntimeError(f"HeyGen generation failed: {data}")
            time.sleep(delay)
        raise TimeoutError(f"Timed out waiting on {url}")
