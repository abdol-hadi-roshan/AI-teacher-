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
    padding: 20px;
    text-align: center;
    box-shadow: 0 10px 25px rgba(56, 189, 248, 0.2);
    color: white;
    margin-bottom: 15px;
}
.avatar-circle {
    font-size: 80px;
    background: radial-gradient(circle, rgba(56,189,248,0.3) 0%, rgba(15,23,42,0) 70%);
    border-radius: 50%;
    width: 130px;
    height: 130px;
    line-height: 130px;
    margin: 0 auto 12px auto;
    border: 3px solid #38bdf8;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.7); }
    70% { box-shadow: 0 0 0 18px rgba(56, 189, 248, 0); }
    100% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0); }
}
.live-badge {
    background-color: #ef4444;
    color: white;
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: bold;
    display: inline-block;
    margin-bottom: 8px;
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
    "👩 صدای زنانه فارسی (دلارا - گرم و طبیعی)": "fa-IR-DilaraNeural",
    "👨 صدای مردانه فارسی (فرید - باوقار و طبیعی)": "fa-IR-FaridNeural",
    "👩 صدای زنانه انگلیسی (Aria - آمریکایی)": "en-US-AriaNeural",
    "👨 صدای مردانه انگلیسی (Christopher - آمریکایی)": "en-US-ChristopherNeural",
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

default_api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.title("⚙️ پنل مدیریت AHR")
    custom_api_key = st.text_input("🔑 کلید API جایگزین (اختیاری):", type="password")
    api_key = custom_api_key if custom_api_key else default_api_key
    
    if api_key:
        st.success("✅ هسته مغز متفکر AHR متصل است")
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

st.title("🧠 مغز متفکر (AHR) — پلتفرم جامع هوش مصنوعی")
st.caption("طراحی و توسعه: **AHR (عبدالهادی روشن)** | تماس ویدیویی، استودیو طراحی نامحدود، آکادمی تمام زبان‌های دنیا و جستجوی وب 🌐")

creator_bio = """
اطلاعات رسمی درباره سازنده (AHR - عبدالهادی روشن):
- نام مستعار و برند: AHR (مخفف Abdol Hadi Roshan).
- نام کامل: عبدالهادی روشن (فرزند عبدالحسین)، متولد ۱۶ حوت ۱۳۸۲ (۶ مارس ۲۰۰۴) در میرامور دایکندی، ساکن کابل؛ توسعه‌دهنده هوش مصنوعی، مهندس نرم‌افزار و متخصص چندزبانه.
- افتخارات: نفر اول (Valedictorian) لیسه رباط میرامور در سال ۱۴۰۲ با معدل ۹۵.۳۷٪ و نمره ۱۰۰ در ریاضی، فزیک و انگلیسی. دارنده بیش از ۱۵ گواهینامه بین‌المللی از استنفورد، IBM، میشیگان، HP LIFE و Saylor.
- زبان‌ها: فارسی، انگلیسی (B2-C1)، پشتو، و آشنایی با ترکی، روسی، چینی، عربی، اسپانیایی و آلمانی.
- سوابق: کارآموز مهندسی نرم‌افزار در ASAN TECH کابل و خالق «مغز متفکر AHR» در گیت‌هاب (https://github.com).
"""

tab_call, tab_studio = st.tabs([
    "📞 تماس ویدیویی، چت هوشمند و آکادمی زبان‌ها",
    "🎨 استودیو ساخت نامحدود عکس، لوگو و پوستر تبلیغاتی"
])

with tab_call:
    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
    with c1:
        selected_avatar_label = st.selectbox("🎭 ظاهر هوش مصنوعی:", list(AVATAR_OPTIONS.keys()))
        avatar_info = AVATAR_OPTIONS[selected_avatar_label]
    with c2:
        selected_voice_label = st.selectbox("🗣️ صدای هوش مصنوعی:", list(VOICE_OPTIONS.keys()))
        selected_voice_id = VOICE_OPTIONS[selected_voice_label]
    with c3:
        mode = st.selectbox(
            "🎯 تخصص هوش مصنوعی:",
            [
                "📞 مکالمه طبیعی و دستیار همه‌کاره",
                "🌍 آکادمی تمام زبان‌های دنیا (آموزش و مکالمه)",
                "💻 مهندس ارشد نرم‌افزار، کدنویسی و علوم داده"
            ]
        )
    with c4:
        use_web_search = st.checkbox("🌐 اینترنت زنده", value=True)
        auto_speak = st.checkbox("🔊 پخش صدا", value=True)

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
                target_lang = st.text_input("نام زبان مورد نظر را بنویسید (مثلاً: ایتالیایی، هندی، اردو...):", value="ایتالیایی")
            else:
                target_lang = lang_choice
        with cl3:
            level = st.selectbox("📚 سطح آموزش:", ["0. الفبا و تلفظ", "1. مبتدی (A1-A2)", "2. متوسط (B1-B2)", "3. پیشرفته (C1-C2)"])
    else:
        target_lang = ""
        level = ""

    st.markdown("---")

    v_col1, v_col2 = st.columns(2)

    with v_col1:
        st.markdown(f"""
        <div class="video-call-card">
            <div class="live-badge">● LIVE AI VIDEO CALL</div>
            <div class="avatar-circle">{avatar_info['icon']}</div>
            <h3>{selected_avatar_label}</h3>
            <p style="color: #94a3b8; font-size: 13px;">متصل به هسته مغز متفکر AHR | پشتیبانی از تمام زبان‌ها</p>
        </div>
        """, unsafe_allow_html=True)
        voice_input = st.audio_input("🎙️ دکمه میکروفون را بزنید و صحبت کنید:")

    with v_col2:
        st.markdown("**📹 دوربین زنده و آپلود تصویر (جزوه، کتاب، تمرین):**")
        enable_video_call = st.toggle("روشن کردن دوربین زنده من", value=False)
        camera_frame = None
        if enable_video_call:
            camera_frame = st.camera_input("نمای زنده شما:")
        uploaded_image = st.file_uploader("🖼️ یا آپلود عکس از گالری:", type=["jpg", "jpeg", "png"])

    action_col1, action_col2 = st.columns([4, 1])
    with action_col1:
        send_call_btn = st.button("📞 ارسال صدا / تصویر در تماس زنده", type="primary", use_container_width=True)
    with action_col2:
        if st.button("🔄 شروع مجدد", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    base_persona = f"""
    تو «مغز متفکر AHR» هستی که در قالب ظاهری «{selected_avatar_label}» ({avatar_info['role_desc']}) با کاربر در حال تماس صوتی و تصویری زنده هستی. سازنده تو «AHR» (عبدالهادی روشن) است.
    {creator_bio}

    قوانین کلیدی:
    1. **پشتیبانی از تمام زبان‌های دنیا:** تو به تمام زبان‌های زنده دنیا (از جمله فارسی، دری، پشتو، انگلیسی، ترکی، روسی، چینی، عربی، اسپانیایی، آلمانی، فرانسوی، کره‌ای، ژاپنی و...) تسلط کامل داری و می‌توانی به هر زبانی که کاربر بخواهد صحبت کنی، ترجمه کنی یا آموزش دهی.
    2. **لحن کاملاً انسانی و محاوره‌ای:** جملات را روان، گرم، صمیمی و شبیه مکالمه تلفنی واقعی بیان کن.
    3. **واکنش به تصویر و دوربین:** اگر تصویر (از دوربین زنده یا آپلود گالری) ارسال شد، محتوای آن را با دقت تحلیل کن و به آن واکنش نشان بده.
    4. **معرفی سازنده:** سازنده‌ات را با نام «AHR» یا «عبدالهادی روشن» بشناس و افتخارات او را با احترام بیان کن.
    """

    if "آکادمی تمام زبان‌های دنیا" in mode:
        system_instruction = base_persona + f"\nدر نقش استاد حرفه‌ای زبان هستی. زبان انتخابی کاربر: {target_lang} | سطح: {level}. از الفبا و تلفظ تا مکالمات پیشرفته را با مثال، ترجمه و تمرین تعاملی آموزش بده."
