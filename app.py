import os
import tempfile
import requests
from flask import Flask, render_template, request, jsonify, send_from_directory
from google import genai

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "YOUR_GROQ_API_KEY")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")

gemini_client = genai.Client(api_key=GEMINI_API_KEY)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/sw.js")
def service_worker():
    return send_from_directory("static", "sw.js", mimetype="application/javascript")

@app.route("/api/translate-voice", methods=["POST"])
def translate_voice():
    if "audio" not in request.files:
        return jsonify({"error": "No audio file uploaded"}), 400

    audio_file = request.files["audio"]
    target_lang = request.form.get("target_lang", "English")
    polish = request.form.get("polish", "true") == "true"

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
            audio_file.save(tmp.name)
            temp_path = tmp.name

        # ---> THIS IS THE EXACT LOCATION (Lines 37-40) <---
        if target_lang.lower() == "english":
            url = "https://groq.com"
        else:
            url = "https://groq.com"

        headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
        with open(temp_path, "rb") as f:
            files = {"file": ("speech.webm", f, "audio/webm")}
            data = {"model": "whisper-large-v3"}
            resp = requests.post(url, headers=headers, files=files, data=data, timeout=30)
        resp.raise_for_status()
        raw_text = resp.json().get("text", "").strip()

        if not raw_text:
            return jsonify({"text": "", "raw_text": ""})

        if target_lang.lower() != "english" or polish:
            prompt = (
                f"Translate and clean up the following spoken transcription into natural, "
                f"grammatically correct {target_lang}. Fix filler words and punctuation, "
                f"and return ONLY the final translated text without quotes or explanations:\n\n{raw_text}"
            )
            gemini_resp = gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            final_text = gemini_resp.text.strip()
        else:
            final_text = raw_text

        return jsonify({"text": final_text, "raw_text": raw_text})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
    
