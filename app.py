import streamlit as st
import google.generativeai as genai
import streamlit.components.v1 as components
from duckduckgo_search import DDGS
import edge_tts
import asyncio
import requests
import urllib.parse
import random
from PIL import Image
import io
import os
import json
import base64

st.set_page_config(
    page_title="Gemini AHR",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- PWA Manifest & Service Worker تزریق‌شده برای تبدیل شدن به اپلیکیشن قابل نصب ---
manifest_data = {
    "name": "Gemini AHR",
    "short_name": "Gemini AHR",
    "start_url": ".",
    "display": "standalone",
    "background_color": "#131314",
    "theme_color": "#131314",
    "orientation": "portrait-primary",
    "icons": [
        {
            "src": "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='24' fill='%23131314'/><text y='.9em' font-size='70' x='14'>✦</text></svg>",
            "sizes": "192x192",
            "type": "image/svg+xml"
        }
    ]
}
manifest_b64 = base64.b64encode(json.dumps(manifest_data).encode()).decode()

st.markdown(f"""
<head>
    <link rel="manifest" href="data:application/manifest+json;base64,{manifest_b64}">
    <meta name="theme-color" content="#131314">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="Gemini AHR">
</head>
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;700&display=swap');

* {{
    font-family: 'Vazirmatn', sans-serif !important;
}}

.stApp {{
    background-color: #131314;
    color: #e3e3e3;
    direction: rtl;
}}

section[data-testid="stSidebar"] {{
    background-color: #1e1f20 !important;
    border-left: 1px solid #2c2e30;
}}

/* هدر بالای برنامه شبیه Gemini */
.gemini-top-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 4px 14px 4px;
}}
.gemini-brand {{
    font-size: 20px;
    font-weight: 600;
    color: #e3e3e3;
    display: flex;
    align-items: center;
    gap: 8px;
}}
.gemini-star {{
    background: linear-gradient(135deg, #4285f4, #9b72cb, #d96570);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 22px;
}}

/* صفحه خوش‌آمدگویی Gemini */
.gemini-hero {{
    padding: 36px 8px 20px 8px;
    text-align: right;
}}
.gemini-title {{
    font-size: 40px;
    font-weight: 700;
    background: linear-gradient(90deg, #4285f4, #9b72cb, #d96570);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.35;
}}
.gemini-subtitle {{
    font-size: 26px;
    color: #5f6368;
    font-weight: 400;
    margin-top: 2px;
}}

/* کارت‌های پیشنهادی */
div.stButton > button {{
    background-color: #1e1f20;
    color: #e3e3e3;
    border: 1px solid #2c2e30;
    border-radius: 18px;
    padding: 14px 16px;
    text-align: right;
    font-size: 14px;
    transition: all 0.18s ease;
}}
div.stButton > button:hover {{
    background-color: #282a2c;
    border-color: #8ab4f8;
    color: #ffffff;
}}

/* حباب‌های پیام */
[data-testid="stChatMessage"] {{
    background-color: transparent;
    border-radius: 20px;
    padding: 10px 14px;
}}
[data-testid="stChatMessage"][data-testid*="user"] {{
    background-color: #282a2c;
}}

[data-testid="stChatInput"] {{
    background-color: #1e1f20 !important;
    border-radius: 28px !important;
    border: 1px solid #3c4043 !important;
}}

header[data-testid="stHeader"] {{
    background-color: rgba(19, 19, 20, 0.85);
}}
</style>
""", unsafe_allow_html=True)

VOICE_OPTIONS = {
    "👩 فارسی - دلارا (طبیعی)": "fa-IR-DilaraNeural",
    "👨 فارسی - فرید (مردانه)": "fa-IR-FaridNeural",
    "👩 انگلیسی - Aria": "en-US-AriaNeural",
    "👨 انگلیسی - Christopher": "en-US-ChristopherNeural",
    "👨 عربی - حامد": "ar-SA-HamedNeural",
    "👩 ترکی - Emel": "tr-TR-EmelNeural",
    "👩 فرانسوی - Denise": "fr-FR-DeniseNeural",
    "👨 آلمانی - Conrad": "de-DE-ConradNeural",
    "👩 اسپانیایی - Elvira": "es-ES-ElviraNeural",
    "👩 روسی - Svetlana": "ru-RU-SvetlanaNeural",
    "👩 چینی - Xiaoxiao": "zh-CN-XiaoxiaoNeural"
}

async def generate_neural_voice(text, voice_id):
    clean_text = text.replace("*", "").replace("#", "").replace("`", "").replace("✦", "")[:800]
    communicate = edge_tts.Communicate(clean_text, voice_id)
    audio_data = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data.write(chunk["data"])
    audio_data.seek(0)
    return audio_data.getvalue()

def search_the_web(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            if not results:
                return ""
            return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
    except Exception:
        return ""

def generate_ai_image(prompt_en, width=1024, height=1024):
    seed = random.randint(1, 999999)
    encoded_prompt = urllib.parse.quote(prompt_en)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&seed={seed}&nologo=true"
    response = requests.get(url, timeout=45)
    if response.status_code == 200:
        return response.content
    return None

api_key = st.secrets.get("GEMINI_API_KEY", "")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "gallery" not in st.session_state:
    st.session_state.gallery = []
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# سایدبار
with st.sidebar:
    st.markdown("### ✦ Gemini AHR")
    if st.button("➕ گفتگوی جدید", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.rerun()

    st.markdown("---")
    nav_section = st.radio(
        "بخش‌ها:",
        ["💬 گفتگو", "🖼️ گالری تصاویر", "📲 نصب اپلیکیشن (PWA / APK)"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.caption("تنظیمات صوت و هوش")
    selected_voice_label = st.selectbox("🗣️ صدای پاسخگو:", list(VOICE_OPTIONS.keys()))
    selected_voice_id = VOICE_OPTIONS[selected_voice_label]
    auto_speak = st.checkbox("🔊 پخش خودکار صدا", value=True)
    use_web_search = st.checkbox("🌐 جستجوی زنده اینترنت", value=True)

    if len(st.session_state.messages) > 0:
        chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
        st.download_button("📥 ذخیره گفتگو", data=chat_export, file_name="Gemini_AHR_Chat.txt", use_container_width=True)

    st.markdown("---")
    if os.path.exists("profile.jpg"):
        st.image("profile.jpg", width=72)
    st.caption("معمار: **عبدالهادی روشن (AHR)**")

# نوار بالایی Gemini
st.markdown("""
<div class="gemini-top-bar">
    <div class="gemini-brand"><span class="gemini-star">✦</span> Gemini AHR</div>
</div>
""", unsafe_allow_html=True)

# صفحه گالری
if nav_section == "🖼️ گالری تصاویر":
    st.subheader("🖼️ تصاویر ساخته‌شده")
    if not st.session_state.gallery:
        st.info("هنوز تصویری ساخته نشده است. از بخش ابزارها (+) در صفحه گفتگو تصویر بسازید.")
    else:
        for idx, item in enumerate(reversed(st.session_state.gallery)):
            st.image(item["bytes"], caption=item["prompt"], use_container_width=True)
            st.download_button("📥 دانلود", data=item["bytes"], file_name=f"Gemini_AHR_{idx+1}.png", mime="image/png", key=f"gal_{idx}")
    st.stop()

# صفحه راهنمای تبدیل به اپلیکیشن موبایل / ویندوز
if nav_section == "📲 نصب اپلیکیشن (PWA / APK)":
    st.subheader("📲 تبدیل به اپلیکیشن مستقل")
    st.markdown("""
    این برنامه به صورت **PWA (Progressive Web App)** طراحی شده تا روی گوشی و کامپیوتر مثل یک اپ واقعی اجرا شود:
    - **در اندروید (Chrome):** روی آدرس سایت یا منوی سه نقطه `⋮` بزنید و گزینه **Add to Home screen** یا **Install app** را انتخاب کنید.
    - **در آیفون (Safari):** دکمه **Share** (مربع با فلش بالا) را بزنید و **Add to Home Screen** را انتخاب کنید.
    - **در کامپیوتر (Chrome / Edge):** روی آیکون نصب در نوار آدرس کلیک کنید تا در پنجره جداگانه باز شود.
    """)
    st.code(f"https://your-app-name.streamlit.app", language="text")
    st.stop()

# انتخاب حالت
mode = st.selectbox(
    "حالت:",
    ["✦ Gemini AHR (هوش جامع)", "🌍 آکادمی زبان‌های دنیا", "💻 Canvas (کدنویسی و نگارش)"],
    label_visibility="collapsed"
)

target_lang, level = "", ""
if "آکادمی زبان" in mode:
    c1, c2 = st.columns(2)
    with c1:
        lang_choice = st.selectbox("زبان:", ["انگلیسی", "ترکی", "روسی", "چینی", "عربی", "اسپانیایی", "آلمانی", "فرانسوی", "پشتو", "سایر"])
        target_lang = st.text_input("نام زبان:", value="ایتالیایی") if lang_choice == "سایر" else lang_choice
    with c2:
        level = st.selectbox("سطح:", ["0. الفبا و تلفظ", "1. مبتدی", "2. متوسط", "3. پیشرفته"])

# صفحه شروع شبیه Gemini
if len(st.session_state.messages) == 0:
    st.markdown("""
    <div class="gemini-hero">
        <div class="gemini-title">سلام، عبدالهادی</div>
        <div class="gemini-subtitle">چطور می‌توانم کمکتان کنم؟</div>
    </div>
    """, unsafe_allow_html=True)

    b1, b2 = st.columns(2)
    with b1:
        if st.button("🎙️ تمرین مکالمه صوتی و زبان", use_container_width=True):
            st.session_state.pending_prompt = "یک مکالمه کوتاه و دوستانه به زبان انگلیسی شروع کن و ترجمه فارسی آن را هم بنویس."
            st.rerun()
        if st.button("💡 ایده‌پردازی پروژه و استارتاپ", use_container_width=True):
            st.session_state.pending_prompt = "۳ ایده کاربردی برای ساخت اپلیکیشن با هوش مصنوعی پیشنهاد بده."
            st.rerun()
    with b2:
        if st.button("💻 نوشتن کد تمیز و حرفه‌ای", use_container_width=True):
            st.session_state.pending_prompt = "یک کد پایتون برای دریافت وضعیت آب‌وهوا و خلاصه‌سازی متن بنویس."
            st.rerun()
        if st.button("🎨 خلق یک تصویر خلاقانه", use_container_width=True):
            st.session_state.pending_prompt = "یک تصویر هنری و سینمایی از یک شهر آینده‌نگر در شب توصیف کن تا بسازم."
            st.rerun()

# نمایش پیام‌ها
for idx, msg in enumerate(st.session_state.messages):
    avatar_char = "✦" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar_char):
        st.markdown(msg["content"])
        if msg.get("image_bytes"):
            st.image(msg["image_bytes"], width=260)
        if msg["role"] == "assistant" and msg.get("audio"):
            should_autoplay = auto_speak and (idx == len(st.session_state.messages) - 1)
            st.audio(msg["audio"], format="audio/mp3", autoplay=should_autoplay)

# ابزارهای صوت، تصویر، دوربین و ساخت عکس
with st.expander("➕ صوت، دوربین، فایل و ساخت تصویر", expanded=False):
    tabs = st.tabs(["🎙️ گفتار به متن (زنده)", "🖼️ عکس و دوربین", "🎨 ساخت تصویر"])

    with tabs[0]:
        st.caption("روی دکمه میکروفون بزنید و صحبت کنید؛ متن به صورت خودکار به ورودی چت منتقل می‌شود.")
        speech_lang = st.selectbox("زبان تشخیص گفتار:", ["fa-IR", "en-US", "ar-SA", "tr-TR", "de-DE", "fr-FR", "es-ES", "ru-RU"])
        components.html(f"""
        <div style="display:flex; align-items:center; gap:10px; padding:8px 0;">
            <button id="micBtn" onclick="startSpeech()" style="
                background: linear-gradient(135deg, #4285f4, #9b72cb);
                color: white; border: none; border-radius: 999px;
                padding: 10px 18px; font-size: 14px; cursor: pointer; font-family: Vazirmatn, sans-serif;">
                🎙️ شروع صحبت
            </button>
            <span id="statusTxt" style="color:#9aa0a6; font-size:13px; font-family: Vazirmatn, sans-serif;">آماده شنیدن...</span>
        </div>
        <div id="transcriptBox" style="
            background:#131314; border:1px solid #2c2e30; border-radius:12px;
            padding:10px; color:#e3e3e3; min-height:42px; font-size:14px;
            font-family: Vazirmatn, sans-serif; direction:rtl;"></div>
        <button id="sendVoiceTextBtn" onclick="sendToStreamlit()" style="
            margin-top:8px; background:#282a2c; color:#8ab4f8; border:1px solid #3c4043;
            border-radius:12px; padding:8px 14px; font-size:13px; cursor:pointer; display:none;
            font-family: Vazirmatn, sans-serif;">
            ➤ ارسال متن شنیده‌شده به Gemini AHR
        </button>

        <script>
        let finalTranscript = '';
        function startSpeech() {{
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {{
                document.getElementById('statusTxt').innerText = 'مرورگر شما SpeechRecognition را پشتیبانی نمی‌کند؛ از ضبط صوت پایین استفاده کنید.';
                return;
            }}
            const recognition = new SpeechRecognition();
            recognition.lang = '{speech_lang}';
            recognition.interimResults = true;
            recognition.continuous = false;

            document.getElementById('statusTxt').innerText = '🔴 در حال گوش دادن... صحبت کنید';
            recognition.onresult = function(event) {{
                let interim = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {{
                    if (event.results[i].isFinal) {{
                        finalTranscript += event.results[i][0].transcript + ' ';
                    }} else {{
                        interim += event.results[i][0].transcript;
                    }}
                }}
                document.getElementById('transcriptBox').innerText = (finalTranscript + interim).trim();
                if ((finalTranscript + interim).trim().length > 0) {{
                    document.getElementById('sendVoiceTextBtn').style.display = 'inline-block';
                }}
            }};
            recognition.onerror = function(e) {{
                document.getElementById('statusTxt').innerText = 'خطا در میکروفون: ' + e.error;
            }};
            recognition.onend = function() {{
                document.getElementById('statusTxt').innerText = '✅ شنیدن پایان یافت';
            }};
            recognition.start();
        }}

        function sendToStreamlit() {{
            const txt = document.getElementById('transcriptBox').innerText.trim();
            if (!txt) return;
            const inputs = window.parent.document.querySelectorAll('textarea[data-testid="stChatInputTextArea"]');
            if (inputs.length > 0) {{
                const nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, "value").set;
                nativeInputValueSetter.call(inputs[0], txt);
                inputs[0].dispatchEvent(new Event('input', {{ bubbles: true }}));
                inputs[0].focus();
                document.getElementById('statusTxt').innerText = 'متن در کادر پیام قرار گرفت؛ Enter بزنید یا بفرستید.';
            }}
        }}
        </script>
        """, height=145)

        fallback_audio = st.audio_input("یا فایل صوتی ضبط کنید:")
        send_audio_file = st.button("🎧 تحلیل پیام صوتی ضبط‌شده", use_container_width=True)

    with tabs[1]:
        col_u, col_c = st.columns(2)
        with col_u:
            uploaded_image = st.file_uploader("آپلود عکس:", type=["jpg", "jpeg", "png"])
        with col_c:
            cam_on = st.toggle("دوربین")
            camera_photo = st.camera_input("گرفتن عکس:") if cam_on else None

    with tabs[2]:
        d_type = st.selectbox("نوع:", ["تصویر هنری و واقعی", "لوگوی مدرن", "پوستر", "آیکون"])
        d_ratio = st.selectbox("ابعاد:", ["مربع (1:1)", "عمودی (9:16)", "افقی (16:9)"])
        d_prompt = st.text_input("توضیح تصویر:", placeholder="مثال: یک ربات آینده‌نگر در حال نقاشی کشیدن...")
        if st.button("✨ ساخت تصویر", use_container_width=True):
            if d_prompt.strip() and api_key:
                w, h = (768, 1280) if "عمودی" in d_ratio else ((1280, 720) if "افقی" in d_ratio else (1024, 1024))
                with st.spinner("✦ در حال ساخت تصویر..."):
                    try:
                        genai.configure(api_key=api_key)
                        tr = genai.GenerativeModel("gemini-2.5-flash").generate_content(
                            f"Translate into a detailed English AI image prompt. Style: {d_type}. Request: {d_prompt}. Output ONLY English prompt."
                        )
                        img_bytes = generate_ai_image(tr.text.strip(), width=w, height=h)
                        if img_bytes:
                            st.session_state.gallery.append({"prompt": d_prompt, "bytes": img_bytes})
                            audio_bytes = None
                            if auto_speak:
                                try:
                                    audio_bytes = asyncio.run(generate_neural_voice(f"تصویر {d_prompt} ساخته شد.", selected_voice_id))
                                except Exception:
                                    pass
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": f"تصویر شما ساخته شد: **{d_prompt}**",
                                "image_bytes": img_bytes,
                                "audio": audio_bytes
                            })
                            st.rerun()
                    except Exception as e:
                        st.error(f"خطا: {e}")

# ورودی اصلی پایین صفحه
chat_input_val = st.chat_input("از Gemini AHR بپرسید...")
active_prompt = chat_input_val or st.session_state.pending_prompt
st.session_state.pending_prompt = None

if 'send_audio_file' in locals() and send_audio_file and not active_prompt and fallback_audio is not None:
    active_prompt = "به صدای من گوش بده و پاسخ دقیق و طبیعی بده."

if active_prompt:
    if not api_key:
        st.error("⚠️ کلید GEMINI_API_KEY تنظیم نشده است.")
        st.stop()

    raw_img = camera_photo if ('camera_photo' in locals() and camera_photo is not None) else ('uploaded_image' in locals() and uploaded_image)
    img_bytes = raw_img.getvalue() if raw_img else None

    st.session_state.messages.append({
        "role": "user",
        "content": active_prompt,
        "image_bytes": img_bytes
    })

    with st.chat_message("user", avatar="👤"):
        st.markdown(active_prompt)
        if img_bytes:
            st.image(img_bytes, width=220)

    creator_bio = "سازنده تو AHR (عبدالهادی روشن)، متولد ۱۶ حوت ۱۳۸۲ در میرامور دایکندی، ساکن کابل، نفر اول لیسه رباط میرامور (معدل ۹۵.۳۷٪)، دارنده ۱۵+ مدرک از استنفورد و IBM و مسلط به زبان‌های فارسی، انگلیسی، پشتو، ترکی، روسی، چینی، عربی، اسپانیایی و آلمانی است."
    base_persona = f"تو «Gemini AHR» هستی که توسط «AHR» (عبدالهادی روشن) ساخته شده‌ای. {creator_bio} به تمام زبان‌ها مسلط هستی و پاسخ‌هایی روان، دقیق و ساختاریافته می‌دهی."

    if "آکادمی زبان" in mode:
        sys_inst = base_persona + f" در نقش استاد زبان {target_lang} در سطح {level} آموزش بده."
    elif "Canvas" in mode:
        sys_inst = base_persona + " در حالت Canvas هستی؛ کدهای کامل و مقالات حرفه‌ای بنویس."
    else:
        sys_inst = base_persona

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name="gemini-2.5-flash", system_instruction=sys_inst)
        history = [
            {"role": "user" if m["role"] == "user" else "model", "parts": [m["content"]]}
            for m in st.session_state.messages[:-1]
        ]
        chat = model.start_chat(history=history)

        final_prompt = active_prompt
        if use_web_search and not img_bytes and ('fallback_audio' not in locals() or fallback_audio is None) and len(active_prompt.strip()) > 3:
            q_res = model.generate_content(f"اگر نیاز به جستجوی وب دارد فقط عبارت جستجو (حداکثر ۵ کلمه) بنویس، وگرنه NO_SEARCH: {active_prompt}")
            sq = q_res.text.strip()
            if "NO_SEARCH" not in sq and len(sq) > 2:
                wd = search_the_web(sq)
                if wd:
                    final_prompt = f"سوال: {active_prompt}\nنتایج وب:\n{wd}\nپاسخ دقیق و طبیعی بده."

        parts = [final_prompt]
        if img_bytes:
            parts.append(Image.open(io.BytesIO(img_bytes)))
        if 'fallback_audio' in locals() and fallback_audio is not None:
            parts.append({"mime_type": "audio/wav", "data": fallback_audio.getvalue()})

        with st.spinner("✦ در حال پاسخ‌گویی..."):
            res = chat.send_message(parts)
            reply_text = res.text
            audio_bytes = None
            if auto_speak or ('fallback_audio' in locals() and fallback_audio is not None):
                try:
                    audio_bytes = asyncio.run(generate_neural_voice(reply_text, selected_voice_id))
                except Exception:
                    audio_bytes = None

        st.session_state.messages.append({
            "role": "assistant",
            "content": reply_text,
            "audio": audio_bytes
        })
        st.rerun()
    except Exception as e:
        st.error(f"خطا: {e}")