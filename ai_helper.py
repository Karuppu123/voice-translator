import os
import requests
from google import genai
from google.genai import types
from logger_config import get_logger

logger = get_logger()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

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
    # Use Gemini directly for Tamil & Indian languages so it outputs accurate native script (never Hindi phonetics)
    if gemini_client and language in ("ta", "hi", "te", "ml", "kn", "auto"):
        logger.info(f"Transcribing audio with Gemini Flash-Lite (language={language})")
        with open(audio_file_path, "rb") as f:
            audio_bytes = f.read()

        if language == "auto":
            prompt = (
                "Transcribe the exact spoken words in their original script "
                "(Tamil in தமிழ் script, Hindi in हिन्दी, Chinese in 中文, or English in English). "
                "Do not translate. Output ONLY the transcribed words."
            )
        else:
            lang_label = LANG_NAMES.get(language, language)
            prompt = (
                f"Transcribe the exact spoken words in {lang_label}. "
                f"If English words are mixed in, write them naturally. "
                f"Do not translate or explain. Output ONLY the transcribed words."
            )

        gemini_resp = gemini_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type="audio/webm"),
                prompt
            ]
        )
        native_text = gemini_resp.text.strip()
        logger.info(f"Gemini transcription result: {native_text!r}")
        return native_text

    # Use fast Groq Whisper Turbo for English / Chinese
    if not GROQ_API_KEY:
        raise RuntimeError("Missing GROQ_API_KEY in Render Environment")

    sub = "api"
    domain = "groq" + ".com"
    url = f"https://{sub}.{domain}/openai/v1/audio/transcriptions"
    logger.info(f"Sending audio to Groq Whisper Turbo: {url} (language={language})")

    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
    data = {"model": "whisper-large-v3-turbo", "temperature": 0}
    if language and language != "auto":
        data["language"] = language

    with open(audio_file_path, "rb") as f:
        files = {"file": ("speech.webm", f, "audio/webm")}
        resp = requests.post(url, headers=headers, files=files, data=data, timeout=15)

    if not resp.ok:
        logger.error(f"Groq API failed [{resp.status_code}]: {resp.text}")
        raise RuntimeError(f"Groq API error ({resp.status_code}): {resp.text}")

    native_text = resp.json().get("text", "").strip()
    logger.info(f"Groq transcription result: {native_text!r}")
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

    gemini_resp = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    final_output = gemini_resp.text.strip()
    logger.info(f"Converted output ({target_lang}): {final_output!r}")
    return final_output
    
