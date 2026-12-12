import os
import traceback
import tempfile
from flask import Flask, render_template, request, jsonify, send_from_directory, Response
from logger_config import get_logger, LOG_BUFFER
from ai_helper import keys_are_loaded, transcribe_spoken_language, convert_to_target_language
from pwa_helper import generate_app_icon_png

logger = get_logger()
app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/sw.js")
def service_worker():
    return send_from_directory("static", "sw.js", mimetype="application/javascript")

@app.route("/icon-<int:size>.png")
def app_icon(size):
    png_bytes = generate_app_icon_png(size)
    return Response(png_bytes, mimetype="image/png")

@app.route("/api/logs")
def view_logs():
    log_text = "\n".join(LOG_BUFFER) if LOG_BUFFER else "No logs recorded yet."
    return Response(log_text, mimetype="text/plain")

@app.route("/api/health")
def health():
    groq_ok, gemini_ok = keys_are_loaded()
    return jsonify({
        "status": "ok",
        "groq_key_loaded": groq_ok,
        "gemini_key_loaded": gemini_ok
    })

@app.route("/api/translate-voice", methods=["POST"])
def translate_voice():
    logger.info("Received /api/translate-voice request")

    if "audio" not in request.files:
        logger.error("No 'audio' field found in request.files")
        return jsonify({"error": "No audio file uploaded"}), 400

    audio_file = request.files["audio"]
    language = request.form.get("language", "ta").strip()
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
            audio_file.save(tmp.name)
            temp_path = tmp.name

        file_size = os.path.getsize(temp_path)
        logger.info(f"Saved audio file ({file_size} bytes), language={language}")

        if file_size == 0:
            logger.error("Uploaded audio file is 0 bytes")
            return jsonify({"error": "Recorded audio was empty (0 bytes). Try speaking longer."}), 400

        native_text = transcribe_spoken_language(temp_path, language=language)
        return jsonify({"text": native_text})

    except Exception as e:
        full_trace = traceback.format_exc()
        logger.error(f"Unhandled exception in /api/translate-voice:\n{full_trace}")
        return jsonify({"error": f"{type(e).__name__}: {str(e)}"}), 500
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

@app.route("/api/fix-text", methods=["POST"])
def fix_text():
    logger.info("Received /api/fix-text request")
    data = request.get_json(silent=True) or {}
    raw_text = data.get("text", "").strip()
    target_lang = data.get("target_lang", "English").strip()

    if not raw_text:
        return jsonify({"error": "First box is empty. Speak or type something first!"}), 400

    try:
        final_output = convert_to_target_language(raw_text, target_lang=target_lang)
        return jsonify({"text": final_output})
    except Exception as e:
        full_trace = traceback.format_exc()
        logger.error(f"Unhandled exception in /api/fix-text:\n{full_trace}")
        return jsonify({"error": f"{type(e).__name__}: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
    
