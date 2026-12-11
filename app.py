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
    clean_text = text.replace("*", "").replace("#", "").replace("`", "")[:800]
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
if "voice_counter" not in st.session_state:
    st.session_state.voice_counter = 0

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
    auto_speak = st.checkbox("🔊 پخش خودکار صدا", value=True)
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

for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "image" in msg and msg["image"] is not None:
            st.image(msg["image"], width=260)
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"] is not None:
            is_latest = (i == len(st.session_state.messages) - 1)
            st.audio(msg["audio"], format="audio/mp3", autoplay=is_latest)

with st.expander("➕ ابزارهای هوشمند (دوربین، عکس، فایل، تماس ویدیویی، ساخت لوگو و تصویر)", expanded=True):
    tool_tabs = st.tabs(["📹 تماس ویدیویی و صوتی", "📷 عکس و فایل", "🎨 ساخت نامحدود عکس و لوگو"])
    
    with tool_tabs[0]:
        av_label = st.selectbox("🎭 انتخاب چهره هوش مصنوعی:", list(AVATAR_OPTIONS.keys()))
        av_icon = AVATAR_OPTIONS[av_label]
        st.markdown(f"<div class='video-call-card'><div class='avatar-circle'>{av_icon}</div><b>{av_label}</b></div>", unsafe_allow_html=True)
        voice_input = st.audio_input("🎙️ روی آیکون میکروفون بزنید، صحبت کنید و سپس دکمه ارسال را بزنید:", key=f"mic_{st.session_state.voice_counter}")
        send_voice_btn = st.button("📞 ارسال صدا در تماس", type="primary", use_container_width=True)

    with tool_tabs[1]:
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            uploaded_image = st.file_uploader("🖼️ Photos / Files (آپلود عکس یا سند):", type=["jpg", "jpeg", "png"])
        with t_col2:
            enable_cam = st.toggle("📷 روشن کردن دوربین")
            camera_photo = st.camera_input("گرفتن عکس:") if enable_cam else None

    with tool_tabs[2]:
        d_type = st.selectbox("نوع طراحی:", ["🏢 لوگوی حرفه‌ای (Logo)", "📢 پوستر تبلیغاتی (Poster)", "🖼️ تصویر هنری و واقعی (Image)", "📱 آیکون اپلیکیشن (Icon)"])
        d_ratio = st.selectbox("ابعاد:", ["مربع (1024x1024)", "عمودی (768x1280)", "افقی (1280x720)"])
        d_prompt = st.text_input("توضیح تصویر یا لوگو (به فارسی یا انگلیسی):", placeholder="مثال: یک لوگوی مدرن آبی و طلایی برای برند AHR...")
        if st.button("✨ تولید تصویر / لوگو (نامحدود)", use_container_width=True):
            if d_prompt.strip() and api_key:
                w, h = (768, 1280) if "عمودی" in d_ratio else ((1280, 720) if "افقی" in d_ratio else (1024, 1024))
                with st.spinner("🎨 در حال خلق اثر..."):
                    try:
                        genai.configure(api_key=api_key)
                        tr = genai.GenerativeModel("gemini-2.5-flash").generate_content(f"Translate into a detailed English AI image prompt. Style: {d_type}. Request: {d_prompt}. Output ONLY English prompt.")
                        img_bytes = generate_ai_image(tr.text.strip(), width=w, height=h)
                        if img_bytes:
                        if img_bytes:
                            st.session_state.gallery.append({"prompt": d_prompt, "bytes": img_bytes})
                            st.session_state.messages.append({"role": "assistant", "content": f"🎨 طراحی شما آماده شد: **{d_prompt}**", "image": img_bytes})
                            st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

text_prompt = st.chat_input("از مغز متفکر AHR بپرسید...")

is_voice_call = False
audio_bytes_input = None

if send_voice_btn:
    if voice_input is not None:
        audio_bytes_input = voice_input.getvalue()
        is_voice_call = True
    else:
        st.warning("⚠️ ابتدا روی آیکون میکروفون بالا بزنید، پیام خود را ضبط کنید و سپس دکمه ارسال را بزنید.")

active_prompt = text_prompt
if is_voice_call and not active_prompt:
    active_prompt = "🎙️ [پیام صوتی کاربر]"

if active_prompt:
    if not api_key:
        st.error("⚠️ کلید API تنظیم نشده است!")
        st.stop()

    active_image = camera_photo if camera_photo is not None else uploaded_image
    img_bytes_for_chat = active_image.getvalue() if active_image is not None else None

    st.session_state.messages.append({"role": "user", "content": active_prompt, "image": img_bytes_for_chat})
    with st.chat_message("user"):
        st.markdown(active_prompt)
        if img_bytes_for_chat:
            st.image(img_bytes_for_chat, width=220)

    creator_bio = "سازنده تو AHR (عبدالهادی روشن)، متولد ۱۶ حوت ۱۳۸۲ در میرامور دایکندی، ساکن کابل، نفر اول لیسه رباط میرامور (معدل ۹۵.۳۷٪)، دارنده ۱۵+ مدرک از استنفورد و IBM و مسلط به زبان‌های فارسی، انگلیسی، پشتو، ترکی، روسی، چینی، عربی، اسپانیایی و آلمانی است."
    base_persona = f"تو «مغز متفکر AHR» هستی که توسط «AHR» (عبدالهادی روشن) ساخته شده‌ای. {creator_bio} به تمام زبان‌های دنیا مسلط هستی، با لحنی انسانی و صمیمی پاسخ می‌دهی و تصویر و صوت را با دقت تحلیل می‌کنی."

    if "آکادمی تمام زبان‌های دنیا" in mode:
        sys_inst = base_persona + f" در نقش استاد زبان {target_lang} در سطح {level} از الفبا تا پیشرفته آموزش بده."
    elif "Canvas" in mode:
        sys_inst = base_persona + " در حالت Canvas هستی؛ کدهای کامل، ساختاریافته و مقالات حرفه‌ای بنویس."
    else:
        sys_inst = base_persona

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name="gemini-2.5-flash", system_instruction=sys_inst)
        chat_history = [{"role": "user" if m["role"] == "user" else "model", "parts": [m["content"]]} for m in st.session_state.messages[:-1]]
        chat = model.start_chat(history=chat_history)

        final_prompt = active_prompt
        if is_voice_call:
            final_prompt = "کاربر یک پیام صوتی فرستاده است. به صدای او با دقت گوش بده و مستقیماً، کوتاه و صمیمی مثل یک مکالمه تلفنی زنده به همان زبان صحبتش پاسخ بده."
        elif use_web_search and not img_bytes_for_chat and len(active_prompt.strip()) > 3:
            q_res = model.generate_content(f"اگر این سوال نیاز به جستجوی وب دارد فقط عبارت جستجو (حداکثر ۵ کلمه) بنویس، وگرنه بنویس NO_SEARCH: {active_prompt}")
            sq = q_res.text.strip()
            if "NO_SEARCH" not in sq and len(sq) > 2:
                wd = search_the_web(sq)
                if wd:
                    final_prompt = f"سوال: {active_prompt}\nاطلاعات وب: {wd}\nپاسخ را طبیعی بنویس."

        parts = [final_prompt]
        if img_bytes_for_chat:
            parts.append(Image.open(io.BytesIO(img_bytes_for_chat)))
        if is_voice_call and audio_bytes_input:
            parts.append({"mime_type": "audio/wav", "data": audio_bytes_input})

        with st.spinner("✦ در حال گوش دادن و پردازش..."):
            res = chat.send_message(parts)
            reply_text = res.text
            audio_out = None
            if auto_speak or is_voice_call:
                try:
                    audio_out = asyncio.run(generate_neural_voice(reply_text, selected_voice_id))
                except Exception:
                    audio_out = None

        st.session_state.messages.append({"role": "assistant", "content": reply_text, "audio": audio_out})
        if is_voice_call:
            st.session_state.voice_counter += 1
        st.rerun()
    except Exception as e:
        st.error(f"Error: {e}")
