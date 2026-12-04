import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
import edge_tts
import asyncio
from PIL import Image
import io
import os

st.set_page_config(page_title="مغز متفکر AHR | تماس ویدیویی و صوتی", page_icon="🧠", layout="wide")

st.markdown("""
<style>
.video-call-card {
    background: linear-gradient(145deg, #0f172a, #1e293b);
    border: 2px solid #38bdf8;
    border-radius: 20px;
    padding: 25px;
    text-align: center;
    box-shadow: 0 10px 25px rgba(56, 189, 248, 0.2);
    color: white;
    margin-bottom: 15px;
}
.avatar-circle {
    font-size: 85px;
    background: radial-gradient(circle, rgba(56,189,248,0.3) 0%, rgba(15,23,42,0) 70%);
    border-radius: 50%;
    width: 140px;
    height: 140px;
    line-height: 140px;
    margin: 0 auto 15px auto;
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
    margin-bottom: 10px;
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
    "👩 صدای زنانه ترکی (Emel)": "tr-TR-EmelNeural"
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

default_api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.title("⚙️ تنظیمات سیستم AHR")
    custom_api_key = st.text_input("🔑 کلید API جایگزین (اختیاری):", type="password")
    api_key = custom_api_key if custom_api_key else default_api_key
    
    if api_key:
        st.success("✅ هسته مغز متفکر AHR متصل است")
    else:
        st.error("⚠️ کلید API تنظیم نشده است")

    st.markdown("---")
    if "messages" in st.session_state and len(st.session_state.messages) > 1:
        chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
        st.download_button("📥 دانلود آرشیو مکالمات", data=chat_export, file_name="AHR_Call_Archive.txt")

    st.markdown("---")
    st.markdown("👨‍💻 **معمار و خالق سیستم:**")
    if os.path.exists("profile.jpg"):
        st.image("profile.jpg", width=130)
    st.info("AHR | عبدالهادی روشن (Abdol Hadi Roshan)")
    st.markdown("[🌐 پروفایل گیت‌هاب AHR](https://github.com)")

st.title("🧠 مغز متفکر (AHR) — تماس ویدیویی و صوتی زنده")
st.caption("طراحی و توسعه: **AHR (عبدالهادی روشن)** | گفتگو با هوش مصنوعی به صورت صوتی و تصویری 🌐")

c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
with c1:
    selected_avatar_label = st.selectbox("🎭 ظاهر هوش مصنوعی (ویدیو کال):", list(AVATAR_OPTIONS.keys()))
    avatar_info = AVATAR_OPTIONS[selected_avatar_label]
with c2:
    selected_voice_label = st.selectbox("🗣️ صدای هوش مصنوعی:", list(VOICE_OPTIONS.keys()))
    selected_voice_id = VOICE_OPTIONS[selected_voice_label]
with c3:
    mode = st.selectbox(
        "🎯 تخصص هوش مصنوعی:",
        [
            "📞 مکالمه طبیعی و انسانی (دوستانه)",
            "🎓 آکادمی چندزبانه (۷ زبان زنده دنیا)",
            "💻 مهندس ارشد نرم‌افزار و علوم داده"
        ]
    )
with c4:
    use_web_search = st.checkbox("🌐 اینترنت زنده", value=True)
    auto_speak = st.checkbox("🔊 پخش صدا", value=True)

if "آکادمی چندزبانه" in mode:
    cl1, cl2 = st.columns(2)
    with cl1:
        target_lang = st.selectbox("زبان آموزش:", ["انگلیسی (English)", "ترکی (Turkish)", "روسی (Russian)", "چینی (Chinese)", "عربی (Arabic)", "اسپانیایی (Spanish)", "آلمانی (German)"])
    with cl2:
        level = st.selectbox("سطح:", ["0. الفبا و تلفظ", "1. مبتدی (A1-A2)", "2. متوسط (B1-B2)", "3. پیشرفته (C1-C2)"])
else:
    target_lang = ""
    level = ""

st.markdown("---")

v_col1, v_col2 = st.columns(2)

with v_col1:
    st.markdown(f"""
    <div class="video-call-card">
        <div class="live-badge">● LIVE AI VIDEO</div>
        <div class="avatar-circle">{avatar_info['icon']}</div>
        <h3>{selected_avatar_label}</h3>
        <p style="color: #94a3b8; font-size: 14px;">متصل به هسته مغز متفکر AHR | آماده گفتگو</p>
    </div>
    """, unsafe_allow_html=True)
    voice_input = st.audio_input("🎙️ دکمه میکروفون را بزنید و مثل تماس تلفنی صحبت کنید:")

with v_col2:
    st.markdown("**📹 دوربین شما (برای تماس تصویری روشن کنید):**")
    enable_video_call = st.toggle("روشن کردن دوربین من", value=False)
    camera_frame = None
    if enable_video_call:
        camera_frame = st.camera_input("نمای زنده شما:")
    else:
        st.info("برای اینکه هوش مصنوعی چهره شما یا محیط اطرافتان را ببیند، دکمه «روشن کردن دوربین من» را بزنید.")

action_col1, action_col2 = st.columns([4, 1])
with action_col1:
    send_call_btn = st.button("📞 ارسال صدا / تصویر در تماس زنده", type="primary", use_container_width=True)
with action_col2:
    if st.button("🔴 قطع و تماس جدید", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

creator_bio = """
اطلاعات رسمی درباره سازنده (AHR - عبدالهادی روشن):
- نام مستعار و برند: AHR (مخفف Abdol Hadi Roshan).
- نام کامل: عبدالهادی روشن (فرزند عبدالحسین)، متولد ۱۶ حوت ۱۳۸۲ (۶ مارس ۲۰۰۴) در میرامور دایکندی، ساکن کابل؛ توسعه‌دهنده هوش مصنوعی، مهندس نرم‌افزار و متخصص چندزبانه.
- افتخارات: نفر اول (Valedictorian) لیسه رباط میرامور در سال ۱۴۰۲ با معدل ۹۵.۳۷٪ و نمره ۱۰۰ در ریاضی، فزیک و انگلیسی. دارنده بیش از ۱۵ گواهینامه بین‌المللی از استنفورد، IBM، میشیگان، HP LIFE و Saylor.
- زبان‌ها: فارسی، انگلیسی (B2-C1)، پشتو، و آشنایی با ترکی، روسی، چینی، عربی، اسپانیایی و آلمانی.
- سوابق: کارآموز مهندسی نرم‌افزار در ASAN TECH کابل و خالق «مغز متفکر AHR» در گیت‌هاب (https://github.com).
"""

base_persona = f"""
تو «مغز متفکر AHR» هستی که در قالب ظاهری «{selected_avatar_label}» ({avatar_info['role_desc']}) با کاربر در حال تماس صوتی و تصویری زنده هستی. سازنده تو «AHR» (عبدالهادی روشن) است.
{creator_bio}

قوانین تماس تلفنی و ویدیویی:
1. **لحن کاملاً انسانی و محاوره‌ای:** جملات را کوتاه، گرم، صمیمی و دقیقاً شبیه مکالمه تلفنی دو انسان واقعی بیان کن تا هنگام تبدیل به صدا بسیار طبیعی شنیده شود.
2. **واکنش به تماس تصویری:** اگر تصویر دوربین کاربر ارسال شد، به ظاهر کاربر، حالت چهره یا محیط اطرافش با ادب و صمیمیت واکنش نشان بده.
3. **معرفی سازنده:** هر زمان درباره سازنده پرسیده شد، AHR (عبدالهادی روشن) را با افتخار معرفی کن.
"""

if "آکادمی چندزبانه" in mode:
    system_instruction = base_persona + f"\nدر نقش معلم زبان هستی. زبان: {target_lang} | سطح: {level}. محاوره‌ای و گام‌به‌گام آموزش بده."
elif "مهندس ارشد" in mode:
    system_instruction = base_persona + "\nدر نقش مهندس ارشد نرم‌افزار هستی. دقیق و فنی پاسخ بده."
else:
    system_instruction = base_persona

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": f"سلام! من {selected_avatar_label} از تیم مغز متفکر AHR هستم. الان روی خط تماس هستم؛ دکمه میکروفون رو بزن و باهام حرف بزن، یا دوربینت رو روشن کن تا تصویری گفتگو کنیم!"
        }
    ]

st.markdown("### 💬 جریان مکالمه زنده")
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3", autoplay=False)

text_prompt = st.chat_input("یا پیام متنی خود را اینجا بنویسید...")

active_prompt = text_prompt
if send_call_btn and not active_prompt:
    if voice_input is not None and camera_frame is not None:
        active_prompt = "به صدای من گوش بده و به تصویر دوربین من نگاه کن و مثل یک تماس تصویری زنده جواب بده."
    elif voice_input is not None:
        active_prompt = "به صدای من گوش بده و مثل یک تماس تلفنی زنده جواب بده."
    elif camera_frame is not None:
        active_prompt = "به تصویر زنده دوربین من نگاه کن و واکنش نشان بده."

if active_prompt:
    if not api_key:
        st.error("⚠️ کلید API تنظیم نشده است!")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": active_prompt})
    with st.chat_message("user"):
        st.markdown(active_prompt)
        if camera_frame:
            st.image(camera_frame, width=220)
        if voice_input:
            st.audio(voice_input)

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(
            model_name="gemini-3.5-flash-lite",
            system_instruction=system_instruction
        )
        
        chat_history = [
