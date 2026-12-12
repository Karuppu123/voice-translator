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
