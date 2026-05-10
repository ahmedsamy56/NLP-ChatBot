import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

import joblib

ROOT_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT_DIR / "model"
INTENTS_PATH = MODEL_DIR / "intents_augmented_with_responses.json"
PIPELINE_PATH = MODEL_DIR / "intents_augmented_with_responses_model_for_samy.pkl"


def clean_text_basic(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_responses(intents_path: Path = INTENTS_PATH) -> Dict[str, List[str]]:
    data = json.loads(intents_path.read_text(encoding="utf-8"))
    responses_by_tag: Dict[str, List[str]] = {}

    for intent in data.get("intents", []):
        tag = intent.get("tag")
        if not tag:
            continue
        responses = [
            response.strip()
            for response in intent.get("responses", [])
            if response and response.strip()
        ]
        if responses:
            responses_by_tag[tag] = responses

    return responses_by_tag
