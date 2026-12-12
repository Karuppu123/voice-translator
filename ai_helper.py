import os
import requests
from google import genai
from google.genai import types
from logger_config import get_logger

logger = get_logger()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

if not GROQ_API_KEY:
    logger.warning("GROQ_API_KEY is missing from environment variables!")
if not GEMINI_API_KEY:
    logger.warning("GEMINI_API_KEY is missing from environment variables!")

gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

LANG_NAMES = {
    "ta": "Tamil (தமிழ் script)",
    "hi": "Hindi (Devanagari script)",
    "te": "Telugu (తెలుగు script)",
    "ml": "Malayalam (മലയാളം script)",
    "kn": "Kannada (ಕನ್ನಡ script)",
    "zh": "Chinese (Simplified Chinese script)",
    "en": "English"
}

def keys_are_loaded():
    return bool(GROQ_API_KEY), bool(GEMINI_API_KEY)

def transcribe_spoken_language(audio_file_path, language="ta"):
    if gemini_client and language in ("ta", "hi", "te", "ml", "kn", "auto"):
        logger.info(f"Using Gemini multimodal audio transcription for language={language}")
        with open(audio_file_path, "rb") as f:
            audio_bytes = f.read()

        if language == "auto":
            prompt = (
                "Listen carefully to this audio and transcribe the exact spoken words in their "
                "original native script (for example, Tamil in தமிழ் script, Hindi in हिन्दी script, "
                "Chinese in 中文, or English in English). Do NOT translate. Return ONLY the exact "
                "transcribed words with no explanations or quotes."
            )
        else:
            lang_label = LANG_NAMES.get(language, language)
            prompt = (
                f"Listen carefully to this {lang_label} audio and transcribe the exact spoken words "
                f"in {lang_label}. Do NOT translate into English and do NOT guess unrelated sentences. "
                f"Return ONLY the exact transcribed words with no explanations or quotes."
            )

        gemini_resp = gemini_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type="audio/webm"),
                prompt
            ]
        )
        native_text = gemini_resp.text.strip()
        logger.info(f"Gemini native transcription: {native_text!r}")
        return native_text

    if not GROQ_API_KEY:
        raise RuntimeError("Missing GROQ_API_KEY in Render Environment")

    sub = "api"
    domain = "groq" + ".com"
    url = f"https://{sub}.{domain}/openai/v1/audio/transcriptions"
    logger.info(f"Sending audio to Groq Whisper: {url} (language={language})")

    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
    data = {"model": "whisper-large-v3"}
    if language and language != "auto":
        data["language"] = language

    with open(audio_file_path, "rb") as f:
        files = {"file": ("speech.webm", f, "audio/webm")}
        resp = requests.post(url, headers=headers, files=files, data=data, timeout=30)

    if not resp.ok:
        logger.error(f"Groq API failed [{resp.status_code}]: {resp.text}")
        raise RuntimeError(f"Groq API error ({resp.status_code}): {resp.text}")

    native_text = resp.json().get("text", "").strip()
    logger.info(f"Groq transcription: {native_text!r}")
    return native_text

def convert_to_target_language(raw_text, target_lang="English"):
    if not GEMINI_API_KEY or not gemini_client:
        raise RuntimeError("Missing GEMINI_API_KEY in Render Environment")

    target = target_lang.lower()
    if target == "tamil":
        prompt = (
            "You are an expert translator and Tamil editor. Translate and rewrite the following "
            "text into clear, natural, grammatically correct Tamil (தமிழ் script) with proper "
            "punctuation. Remove filler words and preserve the exact original meaning. "
            "Return ONLY the final Tamil text with no English transliteration, quotes, labels, "
            "or explanations:\n\n"
            f"{raw_text}"
        )
    elif target == "chinese":
        prompt = (
            "You are an expert translator and Chinese editor. Translate and rewrite the following "
            "text into clear, natural, grammatically correct Simplified Chinese (简体中文) "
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
    
