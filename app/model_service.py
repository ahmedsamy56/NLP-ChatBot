import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import joblib
from pydantic import BaseModel

from .modeling import INTENTS_PATH, PIPELINE_PATH, clean_text_basic, load_responses


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    score: float
    tag: str


@dataclass
class ChatbotService:
    pipeline: Optional[object] = None
    responses_by_tag: Optional[Dict[str, List[str]]] = None

    def load(self) -> None:
        if not PIPELINE_PATH.exists():
            raise FileNotFoundError(f"Model file not found at {PIPELINE_PATH}. Please ensure the trained model is present.")
        
        self.pipeline = joblib.load(PIPELINE_PATH)
        self.responses_by_tag = load_responses(INTENTS_PATH)

    def reply(self, text: str) -> Tuple[str, float, str]:
        if not text or not text.strip():
            raise ValueError("Empty message")
        if self.pipeline is None or self.responses_by_tag is None:
            self.load()

        cleaned = clean_text_basic(text)
        if not cleaned:
            return "I didn't understand that.", 0.0, "unknown"

        probas = self.pipeline.predict_proba([cleaned])[0]
        best_idx = int(probas.argmax())
        svc = self.pipeline.named_steps["svc"]
        tag = str(svc.classes_[best_idx])
        score = float(probas[best_idx])

        responses = self.responses_by_tag.get(tag)
        if responses:
            return random.choice(responses), score, tag
        return "No response available for this intent yet.", score, tag
