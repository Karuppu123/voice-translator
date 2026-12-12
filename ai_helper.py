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

SCRIPT_HINTS = {
    "ta": "வணக்கம், தமிழ் மொழியில் பேசப்படுகிறது.",
    "hi": "नमस्ते, यह हिंदी भाषा में बोला जा रहा है।",
    "te": "నమస్కారం, ఇది తెలుగు భాషలో మాట్లాడబడుతోంది.",
    "ml": "നമസ്കാരം, ഇത് മലയാളം ഭാഷയിലാണ് സംസാരിക്കുന്നത്.",
    "kn": "ನಮಸ್ಕಾರ, ಇದು ಕನ್ನಡ ಭಾಷೆಯಲ್ಲಿ ಮಾತನಾಡಲಾಗುತ್ತಿದೆ.",
    "zh": "你好，正在用中文说话。"
}

def keys_are_loaded():
    return bool(GROQ_API_KEY), bool(GEMINI_API_KEY)

def transcribe_spoken_language(audio_file_path, language="ta"):
    if not GROQ_API_KEY:
        raise RuntimeError("Missing GROQ_API_KEY in Render Environment")

    sub = "api"
    domain = "groq" + ".com"
    url = f"https://{sub}.{domain}/openai/v1/audio/transcriptions"
    logger.info(f"Sending audio for native transcription to: {url} (language={language})")

    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
    data = {"model": "whisper-large-v3"}

    if language and language != "auto":
        data["language"] = language
        if language in SCRIPT_HINTS:
            data["prompt"] = SCRIPT_HINTS[language]

    with open(audio_file_path, "rb") as f:
        files = {"file": ("speech.webm", f, "audio/webm")}
        resp = requests.post(url, headers=headers, files=files, data=data, timeout=30)

    if not resp.ok:
        logger.error(f"Groq API failed [{resp.status_code}]: {resp.text}")
        raise RuntimeError(f"Groq API error ({resp.status_code}): {resp.text}")

    native_text = resp.json().get("text", "").strip()
    logger.info(f"Native spoken transcription: {native_text!r}")
    return native_text

def convert_to_target_language(raw_text, target_lang="English"):
    if not GEMINI_API_KEY or not gemini_client:
        raise RuntimeError("Missing GEMINI_API_KEY in Render Environment")

    if target_lang.lower() == "chinese":
        prompt = (
            "You are an expert translator and Chinese editor. The following text may be in "
            "Tamil, Hindi, Telugu, Malayalam, Kannada, English, or another language. Translate "
            "and rewrite it into clear, natural, grammatically correct Simplified Chinese (简体中文) "
            "with proper punctuation. Remove filler words and preserve the exact original meaning. "
            "Return ONLY the final Chinese text with no pinyin, quotes, labels, or explanations:\n\n"
            f"{raw_text}"
        )
    else:
        prompt = (
            "You are an expert translator and English editor. The following text may be in "
            "Tamil, Hindi, Telugu, Malayalam, Kannada, Chinese, Tanglish, or rough English. "
            "Translate it (if not already in English) and rewrite it into clear, natural, "
            "grammatically correct English following standard grammar, tense, article, and "
            "punctuation rules. Remove filler words and preserve the exact original meaning. "
            "Return ONLY the final English text with no quotes, labels, or explanations:\n\n"
            f"{raw_text}"
        )

    gemini_resp = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    final_output = gemini_resp.text.strip()
    logger.info(f"Converted output ({target_lang}): {final_output!r}")
    return final_output
    
