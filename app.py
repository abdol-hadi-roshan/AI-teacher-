import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
import edge_tts
import asyncio
import requests
import urllib.parse
import random
from PIL import Image
import io
import os

st.set_page_config(page_title="مغز متفکر AHR", page_icon="✦", layout="centered")

st.markdown("""
<style>
.stApp { background-color: #0b0d13; color: #f1f5f9; }
.hero-box {
    text-align: center;
    padding: 45px 15px 25px 15px;
    background: radial-gradient(circle at bottom, rgba(30, 58, 138, 0.35) 0%, rgba(11, 13, 19, 0) 70%);
    border-radius: 24px;
    margin-bottom: 15px;
}
.sparkle-icon {
    font-size: 52px;
    background: linear-gradient(135deg, #38bdf8, #818cf8, #f472b6, #fbbf24);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    display: inline-block;
    animation: glow 3s infinite alternate;
}
@keyframes glow {
    0% { transform: scale(0.95); filter: brightness(0.9); }
    100% { transform: scale(1.08); filter: brightness(1.2); }
}
.hero-title {
    font-size: 28px;
    font-weight: 600;
    color: #e2e8f0;
    margin-top: 8px;
}
.hero-sub {
    font-size: 13px;
    color: #94a3b8;
    margin-top: 4px;
}
.video-call-card {
    background: linear-gradient(145deg, #131722, #1e2536);
    border: 1px solid #38bdf8;
    border-radius: 20px;
    padding: 15px;
    text-align: center;
    margin-bottom: 10px;
}
.avatar-circle {
    font-size: 55px;
    width: 90px;
    height: 90px;
    line-height: 90px;
    margin: 0 auto 8px auto;
    border-radius: 50%;
    border: 2px solid #38bdf8;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.6); }
    70% { box-shadow: 0 0 0 12px rgba(56, 189, 248, 0); }
    100% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0); }
}
</style>
""", unsafe_allow_html=True)

AVATAR_OPTIONS = {
    "👩‍💼 سارا (مشاور هوشمند)": "👩‍💼",
    "👨‍🏫 استاد آریا (دانشمند باوقار)": "👨‍🏫",
    "🤖 سایبر AHR (ربات انسان‌نما)": "🤖",
    "✦ هسته کوانتومی AHR": "🧠"
}

VOICE_OPTIONS = {
    "👩 صدای زنانه فارسی (دلارا)": "fa-IR-DilaraNeural",
    "👨 صدای مردانه فارسی (فرید)": "fa-IR-FaridNeural",
    "👩 صدای زنانه انگلیسی (Aria)": "en-US-AriaNeural",
    "👨 صدای مردانه انگلیسی (Christopher)": "en-US-ChristopherNeural",
    "👨 صدای مردانه عربی (حامد)": "ar-SA-HamedNeural",
    "👩 صدای زنانه ترکی (Emel)": "tr-TR-EmelNeural",
    "👩 صدای زنانه فرانسوی (Denise)": "fr-FR-DeniseNeural",
    "👨 صدای مردانه آلمانی (Conrad)": "de-DE-ConradNeural",
    "👩 صدای زنانه اسپانیایی (Elvira)": "es-ES-ElviraNeural",
    "👩 صدای زنانه روسی (Svetlana)": "ru-RU-SvetlanaNeural",
    "👩 صدای زنانه چینی (Xiaoxiao)": "zh-CN-XiaoxiaoNeural"
}

async def generate_neural_voice(text, voice_id):
    clean_text = text.replace("*", "").replace("#", "").replace("`", "")[:600]
    communicate = edge_tts.Communicate(clean_text, voice_id)
    audio_data = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data.write(chunk["data"])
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
    url = f"https://pollinations.ai{encoded_prompt}?width={width}&height={height}&seed={seed}&nologo=true"
    response = requests.get(url, timeout=60)
    if response.status_code == 200:
        return response.content
    return None

api_key = st.secrets.get("GEMINI_API_KEY", "")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "gallery" not in st.session_state:
    st.session_state.gallery = []

with st.sidebar:
    st.markdown("### ✦ مغز متفکر AHR")
    if st.button("✏️ گفتگوی جدید (New chat)", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    nav_section = st.radio(
        "📌 منوی اصلی:",
        ["💬 گفتگو و دستیار هوشمند", "🖼️ گالری تصاویر ساخته‌شده (Library)", "⚙️ تنظیمات پیشرفته و زبان‌ها"]
    )

    st.markdown("---")
    selected_voice_label = st.selectbox("🗣️ صدای پاسخگو:", list(VOICE_OPTIONS.keys()))
    selected_voice_id = VOICE_OPTIONS[selected_voice_label]
    auto_speak = st.checkbox("🔊 پخش خودکار صدا", value=False)
    use_web_search = st.checkbox("🌐 جستجوی زنده اینترنت", value=True)

    if len(st.session_state.messages) > 0:
        chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
        st.download_button("📥 ذخیره گفتگو (Notebook)", data=chat_export, file_name="AHR_Notebook.txt", use_container_width=True)

    st.markdown("---")
    if os.path.exists("profile.jpg"):
        st.image("profile.jpg", width=110)
    st.caption("معمار سیستم: **AHR (عبدالهادی روشن)**")
    st.markdown("[🌐 پروفایل گیت‌هاب AHR](https://github.com)")

top_col1, top_col2 = st.columns([3, 1])
with top_col1:
    mode = st.selectbox(
        "حالت پردازش:",
        [
            "✦ مغز متفکر AHR (هوش جامع)",
            "🌍 آکادمی تمام زبان‌های دنیا",
            "💻 Canvas (برنامه‌نویسی و نگارش حرفه‌ای)"
        ],
        label_visibility="collapsed"
    )
with top_col2:
    if api_key:
        st.markdown("<div style='text-align:left; color:#38bdf8; font-size:13px; padding-top:8px;'>● متصل</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div style='text-align:left; color:#f87171; font-size:13px; padding-top:8px;'>● کلید ناموجود</div>", unsafe_allow_html=True)

if nav_section == "🖼️ گالری تصاویر ساخته‌شده (Library)":
    st.subheader("🖼️ گالری تصاویر و لوگوهای ساخته‌شده")
    if not st.session_state.gallery:
        st.info("هنوز تصویری نساخته‌اید. از منوی ابزارها (+) در پایین صفحه وارد بخش «ساخت تصویر و لوگو» شوید.")
    else:
        for idx, item in enumerate(reversed(st.session_state.gallery)):
            st.image(item["bytes"], caption=item["prompt"])
            st.download_button(f"📥 دانلود تصویر {idx+1}", data=item["bytes"], file_name=f"AHR_Art_{idx+1}.png", mime="image/png", key=f"dl_{idx}")
    st.stop()

target_lang = ""
level = ""
if "آکادمی تمام زبان‌های دنیا" in mode:
    c_l1, c_l2 = st.columns(2)
    with c_l1:
        lang_choice = st.selectbox("🗣️ انتخاب زبان:", ["انگلیسی (English)", "ترکی (Turkish)", "روسی (Russian)", "چینی (Chinese)", "عربی (Arabic)", "اسپانیایی (Spanish)", "آلمانی (German)", "فرانسوی (French)", "پشتو (Pashto)", "سایر زبان‌ها (تایپ کنید)"])
        target_lang = st.text_input("نام زبان را بنویسید:", value="ایتالیایی") if "سایر زبان‌ها" in lang_choice else lang_choice
    with c_l2:
        level = st.selectbox("📚 سطح آموزش:", ["0. الفبا و تلفظ", "1. مبتدی (A1-A2)", "2. متوسط (B1-B2)", "3. پیشرفته (C1-C2)"])

if len(st.session_state.messages) == 0:
    st.markdown("""
    <div class="hero-box">
        <div class="sparkle-icon">✦</div>
        <div class="hero-title">چطور می‌توانم کمکتان کنم؟</div>
        <div class="hero-sub">مغز متفکر AHR | طراحی و توسعه: عبدالهادی روشن</div>
    </div>
    """, unsafe_allow_html=True)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "image" in msg and msg["image"] is not None:
            st.image(msg["image"], width=260)
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"] is not None:
            st.audio(msg["audio"], format="audio/mp3")

uploaded_image = None
camera_photo = None
voice_input = None
send_voice_btn = False

with st.expander("➕ ابزارهای هوشمند (دوربین، عکس، فایل، تماس ویدیویی، ساخت لوگو و تصویر)", expanded=False):
    tool_tabs = st.tabs(["📷 عکس و فایل", "📹 تماس ویدیویی و صوتی", "🎨 ساخت نامحدود عکس و لوگو"])
    
    with tool_tabs[0]:
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            uploaded_image = st.file_uploader("🖼️ Photos / Files (آپلود عکس یا سند):", type=["jpg", "jpeg", "png"])
        with t_col2:
            enable_cam = st.toggle("📷 روشن کردن دوربین")
            camera_photo = st.camera_input("گرفتن عکس:") if enable_cam else None

    with tool_tabs[1]:
        av_label = st.selectbox("🎭 انتخاب چهره هوش مصنوعی:", list(AVATAR_OPTIONS.keys()))
        av_icon = AVATAR_OPTIONS[av_label]
        st.markdown(f"<div class='video-call-card'><div class='avatar-circle'>{av_icon}</div><b>{av_label}</b></div>", unsafe_allow_html=True)
        voice_input = st.audio_input("🎙️ میکروفون تماس تلفنی (صحبت کنید):")
        send_voice_btn = st.button("📞 ارسال صدا در تماس", type="primary", use_container_width=True)

    with tool_tabs[2]:
        d_type = st.selectbox("نوع طراحی:", ["🏢 لوگوی حرفه‌ای (Logo)", "📢 پوستر تبلیغاتی (Poster)", "🖼️ تصویر هنری و واقعی (Image)", "📱 آیکون اپلیکیشن (Icon)"])
        d_ratio = st.selectbox("ابعاد:", ["مربع (1024x1024)", "عمودی (768x1280)", "افقی (1280x720)"])
        d_prompt = st.text_input("توضیح تصویر یا لوگو (به فارسی یا انگلیسی):", placeholder="مثال: یک لوگوی مدرن آبی و طلایی برای برند AHR...")
        if st.button("✨ تولید تصویر / لوگو (نامحدود)", use_container_width=True):
            if not api_key:
                st.error("⚠️ کلید GEMINI_API_KEY در بخش Secrets تنظیم نشده است!")
            elif d_prompt.strip():
                w, h = (768, 1280) if "عمودی" in d_ratio else ((1280, 720) if "افقی" in d_ratio else (1024, 1024))
                with st.spinner("🎨 در حال خلق اثر..."):
                    try:
                        genai.configure(api_key=api_key)
                        tr = genai.GenerativeModel("gemini-2.5-flash").generate_content(
                            f"Translate into a detailed English AI image prompt. Style: {d_type}. Request: {d_prompt}. Output ONLY English prompt."
