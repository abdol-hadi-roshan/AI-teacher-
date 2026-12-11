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

# تنظیمات اولیه صفحه
st.set_page_config(
    page_title="مغز متفکر AHR | Gemini Style",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# استایل اختصاصی شبیه به رابط کاربری Google Gemini (تیره، مدرن و راست‌به‌چپ)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;700&display=swap');

* {
    font-family: 'Vazirmatn', sans-serif !important;
}

/* پس‌زمینه اصلی جمنای */
.stApp {
    background-color: #131314;
    color: #e3e3e3;
    direction: rtl;
}

/* سایدبار شبیه منوی جمنای */
section[data-testid="stSidebar"] {
    background-color: #1e1f20 !important;
    border-left: 1px solid #282a2c;
}

/* عنوان خوش‌آمدگویی گرادیانت جمنای */
.gemini-greeting-box {
    text-align: right;
    padding: 40px 10px 25px 10px;
    margin-top: 10px;
}
.gemini-gradient-text {
    font-size: 38px;
    font-weight: 700;
    background: linear-gradient(90deg, #4285f4, #9b72cb, #d96570);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.4;
}
.gemini-sub-text {
    font-size: 24px;
    font-weight: 400;
    color: #444746;
    margin-top: 4px;
}

/* دکمه‌های کارت پیشنهادی (Suggestion Chips) */
div.stButton > button {
    background-color: #1e1f20;
    color: #e3e3e3;
    border: 1px solid #282a2c;
    border-radius: 16px;
    padding: 14px 16px;
    text-align: right;
    transition: all 0.2s ease;
    font-size: 14px;
}
div.stButton > button:hover {
    background-color: #282a2c;
    border-color: #4285f4;
    color: #ffffff;
}

/* پیام‌های چت */
[data-testid="stChatMessage"] {
    background-color: transparent;
    border-radius: 18px;
    padding: 12px 16px;
    margin-bottom: 8px;
}
[data-testid="stChatMessage"][data-testid*="user"] {
    background-color: #282a2c;
}

/* کادر ورودی پایین صفحه */
[data-testid="stChatInput"] {
    background-color: #1e1f20 !important;
    border-radius: 28px !important;
    border: 1px solid #333537 !important;
}

/* کارت تماس ویدیویی */
.video-call-card {
    background: #1e1f20;
    border: 1px solid #4285f4;
    border-radius: 20px;
    padding: 18px;
    text-align: center;
    margin-bottom: 12px;
}
.avatar-circle {
    font-size: 50px;
    width: 85px;
    height: 85px;
    line-height: 85px;
    margin: 0 auto 10px auto;
    border-radius: 50%;
    background: #131314;
    border: 2px solid #9b72cb;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(155, 114, 203, 0.5); }
    70% { box-shadow: 0 0 0 12px rgba(155, 114, 203, 0); }
    100% { box-shadow: 0 0 0 0 rgba(155, 114, 203, 0); }
}

/* مخفی کردن نوار قرمز بالای استریم‌لیت */
header[data-testid="stHeader"] {
    background-color: rgba(19, 19, 20, 0.8);
}
</style>
""", unsafe_allow_html=True)

# تنظیمات صداها و آواتارها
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

# توابع کمکی
async def generate_neural_voice(text, voice_id):
    clean_text = text.replace("*", "").replace("#", "").replace("`", "")[:700]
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
    # اصلاح آدرس API تصویرساز
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&seed={seed}&nologo=true"
    response = requests.get(url, timeout=45)
    if response.status_code == 200:
        return response.content
    return None

api_key = st.secrets.get("GEMINI_API_KEY", "")

# مدیریت حافظه نشست (Session State)
if "messages" not in st.session_state:
    st.session_state.messages = []
if "gallery" not in st.session_state:
    st.session_state.gallery = []
if "quick_prompt" not in st.session_state:
    st.session_state.quick_prompt = None

# سایدبار (مشابه منوی کشویی جمنای)
with st.sidebar:
    st.markdown("### ✦ AHR Gemini")
    if st.button("➕ گفتگوی جدید", use_container_width=True):
        st.session_state.messages = []
        st.session_state.quick_prompt = None
        st.rerun()

    st.markdown("---")
    nav_section = st.radio(
        "بخش‌ها:",
        ["💬 گفتگو با جمنای AHR", "🖼️ گالری تصاویر (My Stuff)"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.caption("تنظیمات دستیار")
    selected_voice_label = st.selectbox("🗣️ صدای پاسخگو:", list(VOICE_OPTIONS.keys()))
    selected_voice_id = VOICE_OPTIONS[selected_voice_label]
    auto_speak = st.checkbox("🔊 پخش خودکار صدا", value=False)
    use_web_search = st.checkbox("🌐 جستجوی زنده گوگل/وب", value=True)

    if len(st.session_state.messages) > 0:
        chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
        st.download_button("📥 خروجی متن گفتگو", data=chat_export, file_name="AHR_Gemini_Chat.txt", use_container_width=True)

    st.markdown("---")
    if os.path.exists("profile.jpg"):
        st.image("profile.jpg", width=80)
    st.caption("توسعه‌دهنده: **عبدالهادی روشن (AHR)**")

# نوار بالای صفحه (انتخابگر مدل شبیه جمنای)
top_col1, top_col2 = st.columns([3, 1])
with top_col1:
    mode = st.selectbox(
        "مدل:",
        [
            "✦ AHR Gemini (هوش جامع)",
            "🌍 Gems: آکادمی زبان‌های دنیا",
            "💻 Canvas: کدنویسی و نگارش"
        ],
        label_visibility="collapsed"
    )
with top_col2:
    if api_key:
        st.markdown("<div style='text-align:left; color:#8ab4f8; font-size:13px; padding-top:8px;'>✦ متصل</div>", unsafe_allow_html=True)

# صفحه گالری تصاویر
if nav_section == "🖼️ گالری تصاویر (My Stuff)":
    st.subheader("🖼️ تصاویر و لوگوهای ساخته‌شده")
    if not st.session_state.gallery:
        st.info("هنوز تصویری نساخته‌اید. از منوی ابزارها (+) در پایین صفحه بخش «ساخت تصویر» را امتحان کنید.")
    else:
        cols = st.columns(2)
        for idx, item in enumerate(reversed(st.session_state.gallery)):
            with cols[idx % 2]:
                st.image(item["bytes"], caption=item["prompt"], use_container_width=True)
                st.download_button(f"📥 دانلود", data=item["bytes"], file_name=f"AHR_Img_{idx+1}.png", mime="image/png", key=f"dl_{idx}", use_container_width=True)
    st.stop()

# تنظیمات حالت آکادمی زبان
target_lang, level = "", ""
if "آکادمی زبان" in mode:
    c_l1, c_l2 = st.columns(2)
    with c_l1:
        lang_choice = st.selectbox("زبان:", ["انگلیسی (English)", "ترکی (Turkish)", "روسی (Russian)", "چینی (Chinese)", "عربی (Arabic)", "اسپانیایی (Spanish)", "آلمانی (German)", "فرانسوی (French)", "پشتو (Pashto)", "سایر زبان‌ها"])
        target_lang = st.text_input("نام زبان:", value="ایتالیایی") if "سایر" in lang_choice else lang_choice
    with c_l2:
        level = st.selectbox("سطح:", ["0. الفبا و تلفظ", "1. مبتدی (A1-A2)", "2. متوسط (B1-B2)", "3. پیشرفته (C1-C2)"])

# صفحه خوش‌آمدگویی و کارت‌های پیشنهادی جمنای (وقتی چت خالی است)
if len(st.session_state.messages) == 0:
    st.markdown("""
    <div class="gemini-greeting-box">
        <div class="gemini-gradient-text">سلام، خوش آمدید</div>
        <div class="gemini-sub-text">امروز چطور می‌توانم کمکتان کنم؟</div>
    </div>
    """, unsafe_allow_html=True)

    # ۴ کارت پیشنهادی شبیه جمنای
    sc1, sc2 = st.columns(2)
    with sc1:
        if st.button("💡 ایده‌پردازی برای یک پروژه خلاقانه یا کسب‌وکار", use_container_width=True):
            st.session_state.quick_prompt = "به من ۵ ایده خلاقانه و پول‌ساز در حوزه هوش مصنوعی و تکنولوژی پیشنهاد بده."
            st.rerun()
        if st.button("🌍 آموزش مکالمه روزمره به زبان انگلیسی", use_container_width=True):
            st.session_state.quick_prompt = "۱۰ عبارت بسیار کاربردی و روزمره انگلیسی را با تلفظ فارسی و مثال آموزش بده."
            st.rerun()
    with sc2:
        if st.button("💻 نوشتن یک برنامه پایتون حرفه‌ای", use_container_width=True):
            st.session_state.quick_prompt = "یک اسکریپت پایتون تمیز برای مدیریت کارهای روزانه (To-Do List) بنویس."
            st.rerun()
        if st.button("🌐 بررسی مهم‌ترین اخبار تکنولوژی امروز", use_container_width=True):
            st.session_state.quick_prompt = "مهم‌ترین اخبار و پیشرفت‌های هوش مصنوعی در دنیا چیست؟"
            st.rerun()

# نمایش تاریخچه گفتگو
for msg in st.session_state.messages:
    avatar_icon = "✦" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar_icon):
        st.markdown(msg["content"])
        if "image_bytes" in msg and msg["image_bytes"]:
            st.image(msg["image_bytes"], width=280)
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3", autoplay=False)

# منوی ابزارهای چندرسانه‌ای (+) شبیه نوار ابزار جمنای
with st.expander("➕ افزودن تصویر، دوربین، تماس زنده (Live) یا ساخت عکس", expanded=False):
    tool_tabs = st.tabs(["🖼️ تصویر و دوربین", "🎙️ Gemini Live (تماس صوتی)", "🎨 ساخت تصویر (Imagen)"])
    
    with tool_tabs[0]:
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            uploaded_image = st.file_uploader("آپلود عکس از گالری:", type=["jpg", "jpeg", "png"])
        with t_col2:
            enable_cam = st.toggle("فعال‌سازی دوربین")
            camera_photo = st.camera_input("ثبت تصویر:") if enable_cam else None

    with tool_tabs[1]:
        av_label = st.selectbox("انتخاب دستیار صوتی:", list(AVATAR_OPTIONS.keys()))
        av_icon = AVATAR_OPTIONS[av_label]
        st.markdown(f"<div class='video-call-card'><div class='avatar-circle'>{av_icon}</div><b>{av_label}</b><br><span style='font-size:12px; color:#8ab4f8;'>آماده مکالمه زنده</span></div>", unsafe_allow_html=True)
        voice_input = st.audio_input("ضبط پیام صوتی:")
        send_voice_btn = st.button("📞 ارسال صدا به جمنای", type="primary", use_container_width=True)

    with tool_tabs[2]:
        d_type = st.selectbox("سبک طراحی:", ["🖼️ تصویر واقعی و هنری", "🏢 لوگوی مدرن", "📢 پوستر تبلیغاتی", "📱 آیکون اپلیکیشن"])
        d_ratio = st.selectbox("نسبت تصویر:", ["مربع (1:1)", "عمودی (9:16)", "افقی (16:9)"])
        d_prompt = st.text_input("تصویری که می‌خواهید بسازم را توصیف کنید:", placeholder="مثال: یک فضانورد در حال نوشیدن چای در مریخ...")
        if st.button("✨ ساخت تصویر", use_container_width=True):
            if d_prompt.strip() and api_key:
                w, h = (768, 1280) if "عمودی" in d_ratio else ((1280, 720) if "افقی" in d_ratio else (1024, 1024))
                with st.spinner("✦ در حال خلق تصویر..."):
                    try:
                        genai.configure(api_key=api_key)
                        tr = genai.GenerativeModel("gemini-2.5-flash").generate_content(
                            f"Translate into a detailed English AI image prompt. Style: {d_type}. Request: {d_prompt}. Output ONLY the English prompt."
                        )
                        img_bytes = generate_ai_image(tr.text.strip(), width=w, height=h)
                        if img_bytes:
                            st.session_state.gallery.append({"prompt": d_prompt, "bytes": img_bytes})
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": f"تصویر شما بر اساس دستور **«{d_prompt}»** آماده شد:",
                                "image_bytes": img_bytes
                            })
                            st.rerun()
                        else:
                            st.error("خطا در ارتباط با سرور تصویرساز. لطفاً دوباره تلاش کنید.")
                    except Exception as e:
                        st.error(f"خطا: {e}")

# ورودی اصلی چت در پایین صفحه
text_prompt = st.chat_input("از جمنای AHR بپرسید...")

# تشخیص ورودی فعال (متن، کارت پیشنهادی یا صدا)
active_prompt = text_prompt or st.session_state.quick_prompt
st.session_state.quick_prompt = None

if 'send_voice_btn' in locals() and send_voice_btn and not active_prompt and voice_input is not None:
    active_prompt = "به صدای من گوش بده و با لحنی صمیمی و طبیعی پاسخ بده."

# پردازش پیام و دریافت پاسخ از جمنای
if active_prompt:
    if not api_key:
        st.error("⚠️ کلید GEMINI_API_KEY در تنظیمات Secrets وارد نشده است!")
        st.stop()

    # آماده‌سازی تصویر در صورت وجود
    raw_img_file = camera_photo if ('camera_photo' in locals() and camera_photo is not None) else ('uploaded_image' in locals() and uploaded_image)
    img_bytes_for_history = raw_img_file.getvalue() if raw_img_file else None

    st.session_state.messages.append({
        "role": "user",
        "content": active_prompt,
        "image_bytes": img_bytes_for_history
    })

    with st.chat_message("user", avatar="👤"):
        st.markdown(active_prompt)
        if img_bytes_for_history:
            st.image(img_bytes_for_history, width=240)

    creator_bio = "سازنده تو AHR (عبدالهادی روشن)، متولد ۱۶ حوت ۱۳۸۲ در میرامور دایکندی، ساکن کابل، نفر اول لیسه رباط میرامور (معدل ۹۵.۳۷٪)، دارنده ۱۵+ مدرک از استنفورد و IBM و مسلط به زبان‌های فارسی، انگلیسی، پشتو، ترکی، روسی، چینی، عربی، اسپانیایی و آلمانی است."
    base_persona = f"تو «مغز متفکر AHR» (نسخه اختصاصی جمنای) هستی که توسط «AHR» (عبدالهادی روشن) ساخته شده‌ای. {creator_bio} به تمام زبان‌های دنیا مسلط هستی، با لحنی حرفه‌ای، صمیمی و ساختاریافته (مشابه Google Gemini) پاسخ می‌دهی."

    if "آکادمی زبان" in mode:
        sys_inst = base_persona + f" در نقش استاد زبان {target_lang} در سطح {level} از الفبا تا پیشرفته آموزش بده."
    elif "Canvas" in mode:
        sys_inst = base_persona + " در حالت Canvas هستی؛ کدهای کامل، تمیز، استاندارد و مقالات ساختاریافته بنویس."
    else:
        sys_inst = base_persona

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name="gemini-2.5-flash", system_instruction=sys_inst)
        
        chat_history = [
            {"role": "user" if m["role"] == "user" else "model", "parts": [m["content"]]}
            for m in st.session_state.messages[:-1]
        ]
        chat = model.start_chat(history=chat_history)

        final_prompt = active_prompt
        if use_web_search and not img_bytes_for_history and ('voice_input' not in locals() or voice_input is None) and len(active_prompt.strip()) > 3:
            q_res = model.generate_content(f"اگر این سوال نیاز به جستجوی اینترنت دارد فقط عبارت جستجو (حداکثر ۵ کلمه) بنویس، وگرنه بنویس NO_SEARCH: {active_prompt}")
            sq = q_res.text.strip()
            if "NO_SEARCH" not in sq and len(sq) > 2:
                wd = search_the_web(sq)
                if wd:
                    final_prompt = f"سوال کاربر: {active_prompt}\nنتایج جستجوی زنده وب:\n{wd}\nبر اساس این اطلاعات جدید پاسخ دقیق و طبیعی بده."

        parts = [final_prompt]
        if img_bytes_for_history:
            parts.append(Image.open(io.BytesIO(img_bytes_for_history)))
        if 'voice_input' in locals() and voice_input is not None:
            parts.append({"mime_type": "audio/wav", "data": voice_input.getvalue()})

        with st.spinner("✦ جمنای AHR در حال فکر کردن..."):
            res = chat.send_message(parts)
            reply_text = res.text
            audio_out = None
            if auto_speak or ('voice_input' in locals() and voice_input is not None):
                try:
                    audio_out = asyncio.run(generate_neural_voice(reply_text, selected_voice_id))
                except Exception:
                    audio_out = None

        st.session_state.messages.append({
            "role": "assistant",
            "content": reply_text,
            "audio": audio_out
        })
        st.rerun()
    except Exception as e:
        st.error(f"خطا در پردازش: {e}")
