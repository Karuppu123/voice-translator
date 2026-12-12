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
    if gemini_client and language in ("ta", "hi", "te", "ml", "kn", "auto"):
        logger.info(f"Transcribing audio with Gemini Flash-Lite (language={language})")
        with open(audio_file_path, "rb") as f:
            audio_bytes = f.read()

        if language == "auto":
            prompt = (
                "You are a highly accurate speech-to-text transcriber. Listen carefully to the "
                "spoken audio and transcribe the exact words in their native script (Tamil in தமிழ், "
                "Hindi in हिन्दी, Telugu in తెలుగు, Malayalam in മലയാളം, Kannada in ಕನ್ನಡ, "
                "Chinese in 中文, or English). Do NOT translate and do NOT guess unrelated words. "
                "Return ONLY the exact spoken words."
            )
        else:
            lang_label = LANG_NAMES.get(language, language)
            prompt = (
                f"You are a native {lang_label} speech-to-text transcriber. Listen carefully to "
                f"every syllable in this audio and write the exact spoken words in {lang_label}. "
                f"If the speaker uses common everyday Tamil words or English loanwords, transcribe "
                f"them accurately as spoken. Do NOT translate and do NOT output random words. "
                f"Return ONLY the exact transcribed text."
            )

        gemini_resp = gemini_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type="audio/webm"),
                prompt
            ],
            config=types.GenerateContentConfig(
                temperature=0.0
            )
        )
        native_text = gemini_resp.text.strip()
        logger.info(f"Gemini transcription result: {native_text!r}")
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
    
