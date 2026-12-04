# 🧠 Multimodal AI Assistant & Polyglot Academy
### Developed by **Abdol Hadi Roshan (عبدالهادی روشن)**

An interactive, multimodal Artificial Intelligence web application built with **Python**, **Streamlit**, and **Google Gemini API**. This platform combines real-time web search, audio/visual understanding, and structured multilingual education into a single modular system.

🔗 **Live Web App:** [Launch AI Assistant](https://streamlit.app)

---

## ✨ Key Features

* **🎙️ Voice Interaction (Audio Input):** Record voice messages directly via microphone for natural speech-to-AI processing.
* **👁️ Live Computer Vision:** Capture real-time photos using your device's camera or upload images (notes, exercises, documents) for instant analysis and problem-solving.
* **🌐 Real-Time Web Grounding:** Integrated with DuckDuckGo Search to retrieve and synthesize up-to-date information from across the web.
* **🌍 Polyglot Language Academy:** Structured step-by-step tutoring from Alphabet & Phonics (A0) to Advanced levels (C2) across multiple languages (English, Turkish, Russian, Chinese, Arabic, Spanish, and German).
* **🔊 Text-to-Speech (TTS):** Generates clear English audio pronunciations with adjustable playback speed.
* **📥 Session Export:** Download complete study notes and chat histories as text files.

---

## 🛠️ Tech Stack

* **Frontend & UI:** Streamlit
* **AI Engine:** Google Generative AI (`gemini-3.5-flash-lite`)
* **Web Search:** DuckDuckGo Search (`duckduckgo-search`)
* **Audio & Vision Processing:** `gTTS`, `Pillow`

---

## 🚀 Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd AI-teacher-
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Key:**
   Create a `.streamlit/secrets.toml` file (or add to Streamlit Cloud Secrets):
   ```toml
   GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
   ```

4. **Run the application:**
   ```bash
   streamlit run app.py
   ```

---

## 👨‍💻 About the Developer

**Abdol Hadi Roshan** is a software developer, AI/ML researcher, and multilingual specialist based in Kabul, Afghanistan. 
* **GitHub:** [@abdol-hadi-roshan](https://github.com)
