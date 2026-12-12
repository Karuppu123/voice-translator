# Voice to Text Translator (Web & Android PWA)

A 100% free, mobile-friendly voice-to-text translation web application built with **Python Flask**, **Groq (`whisper-large-v3`)**, and **Google Gemini (`gemini-2.5-flash`)**. Speak in Tamil, Hindi, Telugu, Malayalam, Kannada, or 90+ other languages and get clean, grammatically polished text in English or your chosen target language.

---

## Features
- **All-Language Speech Recognition:** Powered by Groq's free `whisper-large-v3` API.
- **Direct Tamil-to-English Translation:** Converts spoken regional languages directly into English text.
- **AI Grammar & Punctuation Polish:** Uses Google's free `gemini-2.5-flash` API to clean up filler words and translate into multiple target languages.
- **Web & Android Ready:** Works on desktop browsers and can be installed directly onto an Android home screen via Chrome.

---

## Project Structure
```text
voice-translator/
├── app.py
├── requirements.txt
├── Procfile
├── README.md
└── templates/
    └── index.html
```

---

## Free API Keys Required
1. **Groq API Key:** Sign up for free at [https://groq.com](https://groq.com) and generate an API key.
2. **Google Gemini API Key:** Sign up for free at [https://google.com](https://google.com) and generate an API key.

---

## Local Setup (PC)
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd voice-translator
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set your API keys:**
   - **Windows (Command Prompt):**
     ```cmd
     set GROQ_API_KEY=your_groq_api_key
     set GEMINI_API_KEY=your_gemini_api_key
     ```
   - **Linux / macOS:**
     ```bash
     export GROQ_API_KEY="your_groq_api_key"
     export GEMINI_API_KEY="your_gemini_api_key"
     ```

4. **Run the app:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

---

## Free Deployment on Render
1. Push this repository to **GitHub**.
2. Go to [render.com](https://render.com) and click **New +** → **Web Service**.
3. Connect your GitHub repository and configure:
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --timeout 60`
   - **Instance Type:** `Free`
4. Under **Environment Variables**, add:
   - `GROQ_API_KEY` = `your_groq_api_key`
   - `GEMINI_API_KEY` = `your_gemini_api_key`
5. Click **Create Web Service**. Render will automatically provide an `https://` URL required for mobile microphone access.

---

## Install on Android Mobile
1. Open your live `https://*.onrender.com` URL in **Google Chrome** on Android.
2. Tap the **three dots (`⋮`)** in the top-right corner.
3. Select **Add to Home screen** to use it like a native Android app.
4. 
# Voice to Proper English (Web & Android PWA)

A 100% free, mobile-friendly voice-to-text web and Android Progressive Web App (PWA) built with **Python Flask**, **Groq (`whisper-large-v3`)**, and **Google Gemini (`gemini-3.5-flash-lite`)**. Speak in Tamil, Hindi, Telugu, Malayalam, Kannada, or any other language—and get clean, grammatically polished English text in seconds.

---

## Features
- **Any-Language Voice Recognition:** Powered by Groq's free `whisper-large-v3` audio translation API.
- **Strict English Grammar Polish:** Uses Google's free `gemini-3.5-flash-lite` model to fix grammar, tense, articles, filler words, and punctuation.
- **One-Tap Controls:** Includes **Tap to Speak / Stop**, **Copy Text**, and **Clear Text** buttons.
- **Live Web Logs & Health Check:** Built-in `/logs` viewer and `/api/health` endpoint to monitor requests and debug errors directly from a browser.
- **Full-Screen Android App (PWA):** Includes `manifest.json` and a service worker (`sw.js`) so you can install it onto your Android home screen without a browser address bar.

---

## Project Structure
```text
voice-translator/
├── app.py
├── logger_config.py
├── requirements.txt
├── Procfile
├── README.md
├── static/
│   ├── manifest.json
│   └── sw.js
└── templates/
    └── index.html
```

---

## Free API Keys Required
1. **Groq API Key:** Sign up for free at [https://groq.com](https://groq.com) and generate an API key (`gsk_...`).
2. **Google Gemini API Key:** Sign up for free at [https://google.com](https://google.com) and generate an API key (`AIza...`).

---

## Local Setup (PC)
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd voice-translator
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set environment variables:**
   - **Windows (Command Prompt):**
     ```cmd
     set GROQ_API_KEY=your_groq_api_key
     set GEMINI_API_KEY=your_gemini_api_key
     ```
   - **Linux / macOS:**
     ```bash
     export GROQ_API_KEY="your_groq_api_key"
     export GEMINI_API_KEY="your_gemini_api_key"
     ```

4. **Run locally:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

---

## Free Deployment on Render
1. Push this repository to **GitHub**.
2. Log in to [https://render.com](https://render.com) and click **New +** → **Web Service**.
3. Connect your `voice-translator` GitHub repository and configure:
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --timeout 60`
   - **Instance Type:** `Free`
4. Open **Environment** and add:
   - `GROQ_API_KEY` = `your_groq_api_key`
   - `GEMINI_API_KEY` = `your_gemini_api_key`
5. Click **Create Web Service** (or **Save, rebuild, and deploy**). Render automatically provides an `https://` URL required for mobile microphone access.

---

## Install on Android Mobile (Full-Screen PWA)
1. Open your live `https://*.onrender.com` link in **Google Chrome** on Android.
2. Tap the **three dots (`⋮`)** in the top-right corner.
3. Select **Add to Home screen** → **Install** to launch it as a full-screen Android app.

---

## Monitoring & Troubleshooting Endpoints
- **`/`** — Main voice-to-proper-English translator interface.
- **`/logs`** — View live in-memory server logs and error tracebacks in your browser.
- **`/api/health`** — Verify whether `GROQ_API_KEY` and `GEMINI_API_KEY` are loaded properly.
- 
