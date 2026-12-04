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

st.set_page_config(page_title="مغز متفکر AHR | پلتفرم جامع هوش مصنوعی", page_icon="🧠", layout="wide")

st.markdown("""
<style>
.video-call-card {
    background: linear-gradient(145deg, #0f172a, #1e293b);
    border: 2px solid #38bdf8;
    border-radius: 20px;
    padding: 15px;
    text-align: center;
    box-shadow: 0 8px 20px rgba(56, 189, 248, 0.2);
    color: white;
    margin-bottom: 10px;
}
.avatar-circle {
    font-size: 65px;
    background: radial-gradient(circle, rgba(56,189,248,0.3) 0%, rgba(15,23,42,0) 70%);
    border-radius: 50%;
    width: 100px;
    height: 100px;
    line-height: 100px;
    margin: 0 auto 8px auto;
    border: 2px solid #38bdf8;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.7); }
    70% { box-shadow: 0 0 0 14px rgba(56, 189, 248, 0); }
    100% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0); }
}
.live-badge {
    background-color: #ef4444;
    color: white;
    padding: 3px 10px;
    border-radius: 10px;
    font-size: 11px;
    font-weight: bold;
    display: inline-block;
    margin-bottom: 6px;
}
</style>
""", unsafe_allow_html=True)

AVATAR_OPTIONS = {
    "👩‍💼 سارا (مشاور هوشمند و صمیمی)": {"icon": "👩‍💼", "role_desc": "دستیار بانوی خوش‌برخورد و صمیمی"},
    "👨‍🏫 استاد آریا (دانشمند و معلم باوقار)": {"icon": "👨‍🏫", "role_desc": "استاد دانا، آرام و باوقار"},
    "🤖 سایبر AHR (ربات انسان‌نمای پیشرفته)": {"icon": "🤖", "role_desc": "هوش مصنوعی پیشرفته با تحلیل سریع"},
    "🌌 هسته کوانتومی (هولوگرام مغز متفکر)": {"icon": "🧠", "role_desc": "هسته مرکزی هوش مصنوعی AHR"}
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
    audio_data.seek(0)
    return audio_data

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
    response = requests.get(url, timeout=45)
    if response.status_code == 200:
        return response.content
    return None

api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.title("⚙️ پنل مدیریت AHR")
    if api_key:
        st.success("✅ هسته مغز متفکر AHR فعال است")
    else:
        st.error("⚠️ کلید API تنظیم نشده است")

    st.markdown("---")
    if "messages" in st.session_state and len(st.session_state.messages) > 1:
        chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
        st.download_button("📥 دانلود آرشیو مکالمات", data=chat_export, file_name="AHR_Mind_Archive.txt")

    st.markdown("---")
    st.markdown("👨‍💻 **معمار و خالق سیستم:**")
    if os.path.exists("profile.jpg"):
        st.image("profile.jpg", width=130)
    st.info("AHR | عبدالهادی روشن (Abdol Hadi Roshan)")
    st.markdown("[🌐 پروفایل گیت‌هاب AHR](https://github.com)")

st.title("🧠 مغز متفکر (AHR)")
st.caption("طراحی و توسعه: **AHR (عبدالهادی روشن)** | دستیار هوشمند چندرسانه‌ای، تماس زنده و استودیو طراحی 🌐")

creator_bio = """
اطلاعات رسمی درباره سازنده (AHR - عبدالهادی روشن):
- نام مستعار و برند: AHR (مخفف Abdol Hadi Roshan).
- نام کامل: عبدالهادی روشن (فرزند عبدالحسین)، متولد ۱۶ حوت ۱۳۸۲ (۶ مارس ۲۰۰۴) در میرامور دایکندی، ساکن کابل؛ توسعه‌دهنده هوش مصنوعی، مهندس نرم‌افزار و متخصص چندزبانه.
- افتخارات: نفر اول (Valedictorian) لیسه رباط میرامور در سال ۱۴۰۲ با معدل ۹۵.۳۷٪ و نمره ۱۰۰ در ریاضی، فزیک و انگلیسی. دارنده بیش از ۱۵ گواهینامه بین‌المللی از استنفورد، IBM، میشیگان، HP LIFE و Saylor.
- زبان‌ها: فارسی، انگلیسی (B2-C1)، پشتو، و آشنایی با ترکی، روسی، چینی، عربی، اسپانیایی و آلمانی.
- سوابق: کارآموز مهندسی نرم‌افزار در ASAN TECH کابل و خالق «مغز متفکر AHR» در گیت‌هاب (https://github.com).
"""

tab_chat, tab_call, tab_studio = st.tabs([
    "💬 چت هوشمند و آکادمی زبان",
    "📞 تماس ویدیویی و صوتی زنده",
    "🎨 استودیو ساخت عکس و لوگو"
])

with tab_chat:
    c1, c2, c3 = st.columns([2, 2, 1])
    with c1:
        mode = st.selectbox(
            "🎯 تخصص هوش مصنوعی:",
            [
                "🧠 دستیار همه‌کاره و متفکر (پیش‌فرض)",
                "🌍 آکادمی تمام زبان‌های دنیا (آموزش و مکالمه)",
                "💻 مهندس ارشد نرم‌افزار، کدنویسی و علوم داده"
            ]
        )
    with c2:
        selected_voice_label = st.selectbox("🗣️ صدای پاسخگو:", list(VOICE_OPTIONS.keys()))
        selected_voice_id = VOICE_OPTIONS[selected_voice_label]
    with c3:
        use_web_search = st.checkbox("🌐 اینترنت زنده", value=True)
        auto_speak = st.checkbox("🔊 پخش صدا", value=False)

    if "آکادمی تمام زبان‌های دنیا" in mode:
        cl1, cl2, cl3 = st.columns([2, 2, 2])
        with cl1:
            lang_choice = st.selectbox(
                "🗣️ زبان را انتخاب کنید:",
                [
                    "انگلیسی (English)", "ترکی (Turkish)", "روسی (Russian)", 
                    "چینی (Chinese)", "عربی (Arabic)", "اسپانیایی (Spanish)", 
                    "آلمانی (German)", "فرانسوی (French)", "پشتو (Pashto)",
                    "کره‌ای (Korean)", "ژاپنی (Japanese)", "سایر زبان‌های دنیا (تایپ کنید)"
                ]
            )
        with cl2:
            if "سایر زبان‌های دنیا" in lang_choice:
                target_lang = st.text_input("نام زبان مورد نظر را بنویسید:", value="ایتالیایی")
            else:
                target_lang = lang_choice
        with cl3:
            level = st.selectbox("📚 سطح آموزش:", ["0. الفبا و تلفظ", "1. مبتدی (A1-A2)", "2. متوسط (B1-B2)", "3. پیشرفته (C1-C2)"])
    else:
        target_lang = ""
        level = ""

    uploaded_image = st.file_uploader("🖼️ آپلود عکس یا جزوه برای بررسی در چت:", type=["jpg", "jpeg", "png"])

with tab_call:
    selected_avatar_label = st.selectbox("🎭 ظاهر هوش مصنوعی در تماس:", list(AVATAR_OPTIONS.keys()))
    avatar_info = AVATAR_OPTIONS[selected_avatar_label]

    v_col1, v_col2 = st.columns(2)
    with v_col1:
        st.markdown(f"""
        <div class="video-call-card">
            <div class="live-badge">● LIVE AI VIDEO CALL</div>
            <div class="avatar-circle">{avatar_info['icon']}</div>
            <h4>{selected_avatar_label}</h4>
        </div>
        """, unsafe_allow_html=True)
        voice_input = st.audio_input("🎙️ دکمه میکروفون را بزنید و صحبت کنید:")

    with v_col2:
        enable_video_call = st.toggle("📹 روشن کردن دوربین زنده من", value=False)
        camera_frame = None
        if enable_video_call:
            camera_frame = st.camera_input("نمای زنده شما:")

    btn_c1, btn_c2 = st.columns([3, 1])
    with btn_c1:
        send_call_btn = st.button("📞 ارسال صدا / تصویر در تماس", type="primary", use_container_width=True)
    with btn_c2:
        if st.button("🔄 پاک کردن چت", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

with tab_studio:
    st.subheader("🎨 استودیو طراحی نامحدود عکس، لوگو و پوستر")
    st_col1, st_col2 = st.columns([2, 1])
    with st_col1:
        design_type = st.selectbox(
            "🖌️ نوع طراحی:",
            [
                "🏢 لوگوی حرفه‌ای و مدرن (Logo)",
                "📢 پوستر تبلیغاتی و بنر (Poster)",
                "🖼️ تصویر هنری و واقعی (Image)",
                "📱 آیکون اپلیکیشن موبایل (App Icon)"
            ]
        )
    with st_col2:
        aspect_ratio = st.selectbox(
            "📐 ابعاد:",
            ["مربع (1024x1024)", "عمودی (768x1280)", "افقی (1280x720)"]
        )

    img_description = st.text_area(
        "✍️ توضیح دهید چه تصویری بسازم؟ (به فارسی یا انگلیسی):",
        placeholder="مثال: یک لوگوی مدرن و لوکس با رنگ آبی و طلایی برای برند AHR..."
    )

    if st.button("✨ ساخت تصویر / لوگو (نامحدود)", type="primary", use_container_width=True):
        if not img_description.strip():
            st.warning("⚠️ لطفاً ابتدا توضیحی بنویسید.")
        elif not api_key:
            st.error("⚠️ کلید API تنظیم نشده است!")
        else:
            w, h = (768, 1280) if "عمودی" in aspect_ratio else ((1280, 720) if "افقی" in aspect_ratio else (1024, 1024))
            with st.spinner("🎨 در حال طراحی..."):
                try:
                    genai.configure(api_key=api_key)
                    prompt_translator = genai.GenerativeModel("gemini-3.5-flash-lite")
                    en_prompt_res = prompt_translator.generate_content(f"Translate and enhance this image generation request into a detailed English prompt. Style: {design_type}. Request: {img_description}. Output ONLY the English prompt.")
