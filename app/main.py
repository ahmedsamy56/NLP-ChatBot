from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from groq import Groq
import os
import shutil
import tempfile

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

from .model_service import ChatRequest, ChatResponse, ChatbotService

# Groq Client Initialization
GROQ_API_KEY = "Groq Key"
groq_client = Groq(api_key=GROQ_API_KEY)

app = FastAPI(title="First Aid Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

service = ChatbotService()


@app.on_event("startup")
def _startup() -> None:
    service.load()


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html = (TEMPLATES_DIR / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(html)


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        reply, score, tag = service.reply(request.message)
        return ChatResponse(reply=reply, score=score, tag=tag)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/voice-chat")
async def voice_chat(audio: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
        shutil.copyfileobj(audio.file, temp_audio)
        temp_path = temp_audio.name

    try:
        with open(temp_path, "rb") as file:
            transcription = groq_client.audio.transcriptions.create(
                file=(temp_path, file.read()),
                model="whisper-large-v3-turbo",
                response_format="json",
                language="en",
            )
        
        user_text = transcription.text
        if not user_text:
            raise HTTPException(status_code=400, detail="Could not transcribe audio")

        reply, score, tag = service.reply(user_text)
        return {
            "transcription": user_text,
            "reply": reply,
            "score": score,
            "tag": tag
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
