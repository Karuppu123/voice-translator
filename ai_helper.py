import os
import requests
from google import genai
from google.genai import types
from logger_config import get_logger

logger = get_logger()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

SCRIPT_HINTS = {
    "ta": "வணக்கம், எப்படி இருக்கிறீர்கள்? நான் தமிழ் பேசுகிறேன்.",
    "hi": "नमस्ते, आप कैसे हैं? मैं हिंदी बोल रहा हूँ।",
    "te": "నమస్కారం, మీరు ఎలా ఉన్నారు? నేను తెలుగు మాట్లాడుతున్నాను.",
    "ml": "നമസ്കാരം, സുഖമാണോ? ഞാൻ മലയാളം സംസാരിക്കുന്നു.",
    "kn": "ನಮಸ್ಕಾರ, ಹೇಗಿದ್ದೀರಿ? ನಾನು ಕನ್ನಡ ಮಾತನಾಡುತ್ತಿದ್ದೇನೆ.",
    "zh": "你好，你好吗？我在说中文。"
}

def keys_are_loaded():
    return bool(GROQ_API_KEY), bool(GEMINI_API_KEY)

def transcribe_spoken_language(audio_file_path, language="ta"):
    if not GROQ_API_KEY:
        raise RuntimeError("Missing GROQ_API_KEY in Render Environment")

    sub = "api"
    domain = "groq" + ".com"
    url = f"https://{sub}.{domain}/openai/v1/audio/transcriptions"
    logger.info(f"Sending audio to fast Groq Whisper Turbo: {url} (language={language})")

    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
    # whisper-large-v3-turbo is ~4x faster than whisper-large-v3 (~0.8s response)
    data = {"model": "whisper-large-v3-turbo", "temperature": 0}

    if language and language != "auto":
        data["language"] = language
        if language in SCRIPT_HINTS:
            data["prompt"] = SCRIPT_HINTS[language]

    with open(audio_file_path, "rb") as f:
        files = {"file": ("speech.webm", f, "audio/webm")}
        resp = requests.post(url, headers=headers, files=files, data=data, timeout=15)

    if not resp.ok:
        logger.error(f"Groq API failed [{resp.status_code}]: {resp.text}")
        raise RuntimeError(f"Groq API error ({resp.status_code}): {resp.text}")

    native_text = resp.json().get("text", "").strip()
    logger.info(f"Fast transcription result: {native_text!r}")
    return native_text

def convert_to_target_language(raw_text, target_lang="English"):
    if not GEMINI_API_KEY or not gemini_client:
        raise RuntimeError("Missing GEMINI_API_KEY in Render Environment")

    target = target_lang.lower()
    if target == "tamil":
        prompt = (
            "Translate and rewrite the following text into clear, natural, grammatically "
            "correct Tamil (தமிழ் script) with proper punctuation. Return ONLY the final "
            "Tamil text with no explanations:\n\n"
            f"{raw_text}"
        )
    elif target == "chinese":
        prompt = (
            "Translate and rewrite the following text into clear, natural, grammatically "
            "correct Simplified Chinese (简体中文) with proper punctuation. Return ONLY the "
            "final Chinese text with no pinyin or explanations:\n\n"
            f"{raw_text}"
        )
    else:
        prompt = (
            "Translate (if not already English) and rewrite the following text into clear, "
            "natural, grammatically correct English following standard grammar, tense, article, "
            "and punctuation rules. Remove filler words. Return ONLY the final English text "
            "with no explanations:\n\n"
            f"{raw_text}"
        )

    # thinking_budget=0 disables slow reasoning so response returns in <1 second
    gemini_resp = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_budget=0)
        )
    )
    final_output = gemini_resp.text.strip()
    logger.info(f"Converted output ({target_lang}): {final_output!r}")
    return final_output
    
