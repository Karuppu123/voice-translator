import os
import traceback
import tempfile
import requests
from flask import Flask, render_template, request, jsonify, send_from_directory, Response
from google import genai
from logger_config import get_logger, LOG_BUFFER

logger = get_logger()
app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

if not GROQ_API_KEY:
    logger.warning("GROQ_API_KEY is missing from environment variables!")
if not GEMINI_API_KEY:
    logger.warning("GEMINI_API_KEY is missing from environment variables!")

gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/sw.js")
def service_worker():
    return send_from_directory("static", "sw.js", mimetype="application/javascript")

@app.route("/logs")
def view_logs():
    log_text = "\n".join(LOG_BUFFER) if LOG_BUFFER else "No logs recorded yet."
    return Response(log_text, mimetype="text/plain")

@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "groq_key_loaded": bool(GROQ_API_KEY),
        "gemini_key_loaded": bool(GEMINI_API_KEY)
    })

@app.route("/api/translate-voice", methods=["POST"])
def translate_voice():
    logger.info("Received /api/translate-voice request")

    if "audio" not in request.files:
        logger.error("No 'audio' field found in request.files")
        return jsonify({"error": "No audio file uploaded"}), 400

    if not GROQ_API_KEY or not GEMINI_API_KEY or not gemini_client:
        logger.error("Missing GROQ_API_KEY or GEMINI_API_KEY")
        return jsonify({"error": "Missing GROQ_API_KEY or GEMINI_API_KEY in Render Environment"}), 500

    audio_file = request.files["audio"]
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
            audio_file.save(tmp.name)
            temp_path = tmp.name

        file_size = os.path.getsize(temp_path)
        logger.info(f"Saved audio file ({file_size} bytes)")

        if file_size == 0:
            logger.error("Uploaded audio file is 0 bytes")
            return jsonify({"error": "Recorded audio was empty (0 bytes). Try speaking longer."}), 400

        # 1. Groq Whisper /translations always converts ANY spoken language directly to English
        sub = "api"
        domain = "groq" + ".com"
        url = f"https://{sub}.{domain}/openai/v1/audio/translations"
        logger.info(f"Sending audio to: {url}")

        headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
        with open(temp_path, "rb") as f:
            files = {"file": ("speech.webm", f, "audio/webm")}
            data = {"model": "whisper-large-v3"}
            resp = requests.post(url, headers=headers, files=files, data=data, timeout=30)

        if not resp.ok:
            logger.error(f"Groq API failed [{resp.status_code}]: {resp.text}")
            return jsonify({"error": f"Groq API error ({resp.status_code}): {resp.text}"}), 500

        raw_english = resp.json().get("text", "").strip()
        logger.info(f"Raw English translation: {raw_english!r}")

        if not raw_english:
            return jsonify({"text": "", "raw_text": ""})

        # 2. Gemini Flash rewrites into clean, grammatically proper English
        prompt = (
            "You are an expert English editor. Convert the following translated speech "
            "into clear, natural, grammatically correct English following standard grammar, "
            "tense, article, and punctuation rules. Remove filler words (um, uh, like) and "
            "preserve the exact original meaning. Return ONLY the polished English text "
            "with no quotes, labels, or explanations:\n\n"
            f"{raw_english}"
        )
             gemini_resp = gemini_client.models.generate_content(
         model="gemini-3.5-flash-lite",
         contents=prompt
             )
        
        final_english = gemini_resp.text.strip()
        logger.info(f"Polished English output: {final_english!r}")

        return jsonify({"text": final_english, "raw_text": raw_english})

    except Exception as e:
        full_trace = traceback.format_exc()
        logger.error(f"Unhandled exception in /api/translate-voice:\n{full_trace}")
        return jsonify({"error": f"{type(e).__name__}: {str(e)}"}), 500
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
    
