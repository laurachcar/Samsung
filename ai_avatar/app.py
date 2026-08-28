from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .config import Settings
from .ingest import ingest_reference_video, openai_whisper_transcriber
from .providers.heygen import HeyGenProvider
from .state import AvatarState, ensure_avatar, ensure_voice, load_state, save_state

app = FastAPI(title="AI Avatar")
settings = Settings.from_env()
provider = HeyGenProvider(settings.heygen_api_key)


class SetupRequest(BaseModel):
    face_description: str
    reference_audio_path: str | None = None


class IngestRequest(BaseModel):
    video_path: str


class GenerateRequest(BaseModel):
    script: str


@app.post("/avatar/setup")
def setup(req: SetupRequest) -> AvatarState:
    state = ensure_avatar(provider, settings.state_path, req.face_description)
    if req.reference_audio_path:
        state = ensure_voice(provider, settings.state_path, req.reference_audio_path)
    return state


@app.post("/avatar/ingest")
def ingest(req: IngestRequest) -> AvatarState:
    state = load_state(settings.state_path)
    if state.avatar_id is None:
        raise HTTPException(400, "Run /avatar/setup first — the avatar's face must exist before ingesting reference material.")

    transcriber = openai_whisper_transcriber(settings.transcription_api_key)
    _, transcript = ingest_reference_video(req.video_path, transcriber)
    state.style_corpus.append(transcript)
    save_state(settings.state_path, state)
    return state


@app.post("/avatar/generate")
def generate(req: GenerateRequest) -> dict:
    state = load_state(settings.state_path)
    if state.avatar_id is None:
        raise HTTPException(400, "Run /avatar/setup first — there is no avatar yet.")

    job_id = provider.generate_video(req.script, state.avatar_id, state.voice_id)
    return {"job_id": job_id}


@app.get("/avatar/generate/{job_id}")
def generate_status(job_id: str) -> dict:
    return provider.get_video_status(job_id)


@app.get("/avatar/status")
def status() -> AvatarState:
    return load_state(settings.state_path)
