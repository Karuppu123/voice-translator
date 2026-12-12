import os
import requests
from google import genai
from logger_config import get_logger

logger = get_logger()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

if not GROQ_API_KEY:
    logger.warning("GROQ_API_KEY is missing from environment variables!")
if not GEMINI_API_KEY:
    logger.warning("GEMINI_API_KEY is missing from environment variables!")

gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


def keys_are_loaded():
    return bool(GROQ_API_KEY), bool(GEMINI_API_KEY)


def transcribe_audio_to_english(audio_file_path):
    if not GROQ_API_KEY:
        raise RuntimeError("Missing GROQ_API_KEY in Render Environment")

    sub = "api"
    domain = "groq" + ".com"
    url = f"https://{sub}.{domain}/openai/v1/audio/translations"
    logger.info(f"Sending audio to: {url}")

    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
    with open(audio_file_path, "rb") as f:
        files = {"file": ("speech.webm", f, "audio/webm")}
        data = {"model": "whisper-large-v3"}
        resp = requests.post(url, headers=headers, files=files, data=data, timeout=30)

    if not resp.ok:
        logger.error(f"Groq API failed [{resp.status_code}]: {resp.text}")
        raise RuntimeError(f"Groq API error ({resp.status_code}): {resp.text}")

    raw_english = resp.json().get("text", "").strip()
    logger.info(f"Raw English translation: {raw_english!r}")
    return raw_english


def polish_to_proper_english(raw_text):
    if not GEMINI_API_KEY or not gemini_client:
        raise RuntimeError("Missing GEMINI_API_KEY in Render Environment")

    prompt = (
        "You are an expert English editor. Convert the following text "
        "into clear, natural, grammatically correct English following standard grammar, "
        "tense, article, and punctuation rules. Remove filler words (um, uh, like) and "
        "preserve the exact original meaning. Return ONLY the polished English text "
        "with no quotes, labels, or explanations:\n\n"
        f"{raw_text}"
    )
    gemini_resp = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    final_english = gemini_resp.text.strip()
    logger.info(f"Polished English output: {final_english!r}")
    return final_english
  
