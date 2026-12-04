import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
from gtts import gTTS
from PIL import Image
import io
import os

st.set_page_config(page_title="هوش مصنوعی چندرسانه‌ای عبدالهادی روشن", page_icon="🧠", layout="wide")

def search_the_web(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            if not results:
                return ""
            return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
    except Exception:
        return ""

def text_to_speech(text, slow_mode=False):
    lines = [line for line in text.split('\n') if any(c.isascii() and c.isalpha() for c in line)]
    clean_text = " ".join(lines)[:500]
    if clean_text.strip():
        tts = gTTS(text=clean_text, lang='en', slow=slow_mode)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        return audio_bytes
    return None

api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.title("🧠 مرکز فرماندهی هوشمند")
    if api_key:
        st.success("✅ سیستم متصل و آماده است")
    else:
        st.error("⚠️ کلید API در بخش Secrets تنظیم نشده است")
    
    st.markdown("---")
    use_web_search = st.checkbox("🌐 جستجوی زنده در وب", value=True)
    
    mode = st.selectbox(
        "🎯 حالت پردازش:",
        [
            "🧠 دستیار جامع و تحلیلی (پیش‌فرض)",
            "🎓 آکادمی چندزبانه (انگلیسی، ترکی، روسی، چینی، عربی، اسپانیایی، آلمانی)",
            "💻 مهندس ارشد نرم‌افزار و علوم داده"
        ]
    )

    if "آکادمی چندزبانه" in mode:
        target_lang = st.selectbox(
            "🗣️ زبان هدف:",
            ["انگلیسی (English)", "ترکی (Turkish)", "روسی (Russian)", "چینی (Chinese)", "عربی (Arabic)", "اسپانیایی (Spanish)", "آلمانی (German)"]
        )
        level = st.selectbox(
            "📚 سطح آموزشی:",
            ["0. الفبا و تلفظ", "1. مبتدی (A1-A2)", "2. متوسط (B1-B2)", "3. پیشرفته (C1-C2)"]
        )
    else:
        target_lang = ""
        level = ""

    st.markdown("---")
    st.subheader("🎙️ ورودی‌های چندرسانه‌ای")
    voice_prompt = st.audio_input("ضبط پیام صوتی (میکروفون):")
    camera_photo = st.camera_input("گرفتن عکس با دوربین:")
    uploaded_image = st.file_uploader("یا آپلود فایل تصویر:", type=["jpg", "jpeg", "png"])

    st.markdown("---")
    st.subheader("🔊 خروجی صوتی")
    enable_audio = st.checkbox("خواندن جملات انگلیسی با صدا", value=False)
    slow_speech = st.checkbox("تلفظ آهسته", value=False)

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 چت جدید"):
            st.session_state.messages = []
            st.rerun()
    with col2:
        if "messages" in st.session_state and len(st.session_state.messages) > 1:
            chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
            st.download_button("📥 ذخیره چت", data=chat_export, file_name="chat_archive.txt")

    st.markdown("---")
    st.markdown("👨‍💻 **طراحی و توسعه:**")
    if os.path.exists("profile.jpg"):
        st.image("profile.jpg", width=130)
    st.info("عبدالهادی روشن (Abdol Hadi Roshan)")
    st.markdown("[🌐 پروفایل گیت‌هاب سازنده](https://github.com)")

st.title("🧠 پلتفرم هوش مصنوعی چندرسانه‌ای")
st.caption("طراحی و توسعه توسط **عبدالهادی روشن** | مجهز به درک صوت، تصویر زنده و جستجوی وب 🌐")

creator_bio = """
اطلاعات دقیق درباره سازنده (عبدالهادی روشن - Abdol Hadi Roshan):
- هویت: عبدالهادی روشن (فرزند عبدالحسین)، متولد ۱۶ حوت ۱۳۸۲ (۶ مارس ۲۰۰۴) در ولسوالی میرامور ولایت دایکندی، ساکن کابل؛ توسعه‌دهنده هوش مصنوعی، برنامه‌نویس و متخصص چندزبانه.
- تحصیلات: فارغ‌التحصیل ممتاز (نفر اول / Valedictorian) لیسه پسرانه رباط میرامور در سال ۱۴۰۲ (۲۰۲۳) با معدل کل ۹۵.۳۷٪ و نمره کامل ۱۰۰ در ریاضیات، فزیک و زبان انگلیسی.
- مدارک بین‌المللی: دارنده بیش از ۱۵ گواهینامه تخصصی از دانشگاه استنفورد (Stanford Online)، شرکت IBM، دانشگاه میشیگان، بنیاد HP LIFE و آکادمی Saylor در حوزه‌های هوش مصنوعی، یادگیری عمیق، علوم داده و مهندسی نرم‌افزار.
- زبان‌ها: تسلط کامل به فارسی و انگلیسی (B2-C1)، تسلط کاربردی به پشتو و آشنایی با زبان‌های ترکی، روسی، چینی، عربی، اسپانیایی و آلمانی.
- سوابق و پروژه‌ها: کارآموز مهندسی نرم‌افزار در ASAN TECH کابل، بنیان‌گذار برنامه آموزشی در میرامور، و توسعه‌دهنده پروژه‌های هوش مصنوعی و یادگیری ماشین در گیت‌هاب.
(نکته امنیتی: اطلاعات تماس شخصی و آدرس دقیق منزل را در چت عمومی فاش نکن).
"""

base_persona = f"""
تو یک دستیار هوش مصنوعی پیشرفته، چندرسانه‌ای و تحلیلی هستی که توسط «عبدالهادی روشن» (Abdol Hadi Roshan) طراحی و برنامه‌نویسی شده‌ای.
{creator_bio}

قوانین رفتاری:
1. اگر کاربر درباره سازنده پرسید، با دقت و احترام افتخارات علمی، مدارک بین‌المللی و پروژه‌های عبدالهادی روشن را معرفی کن.
2. با لحنی طبیعی، صمیمی، منطقی و علمی گفتگو کن.
3. اگر فایل صوتی یا تصویر (از دوربین یا آپلود) ارسال شد، محتوای آن را با دقت تحلیل و بررسی کن.
4. اگر اطلاعاتی از جستجوی وب در اختیارت قرار گرفت، فقط بخش‌های مرتبط را در پاسخ به کار ببر و هرگز به فرآیند جستجو اشاره نکن.
"""

if "آکادمی چندزبانه" in mode:
    system_instruction = base_persona + f"\nدر نقش استاد زبان هستی. زبان انتخابی: {target_lang} | سطح: {level}. از الفبا تا مکالمات پیشرفته را با مثال و تمرین آموزش بده."
elif "مهندس ارشد" in mode:
    system_instruction = base_persona + "\nدر نقش مهندس ارشد نرم‌افزار هستی. کدهای دقیق، بهینه و مستند ارائه بده."
else:
    system_instruction = base_persona

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "سلام! من دستیار هوش مصنوعی چندرسانه‌ای طراحی‌شده توسط **عبدالهادی روشن** هستم 🧠🎙️👁️\n\nمی‌توانید برای من پیام متنی بنویسید، از منوی سمت چپ (`>>`) **پیام صوتی ضبط کنید** یا **با دوربین عکس بگیرید** تا تحلیل کنم. چطور می‌توانم کمکتان کنم؟"
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3")

text_prompt = st.chat_input("پیام خود را بنویسید (یا پس از ضبط صدا / گرفتن عکس، اینجا بنویسید: بررسی کن)...")

active_prompt = text_prompt
if not active_prompt and voice_prompt is not None:
    if st.sidebar.button("📤 ارسال پیام صوتی ضبط‌شده"):
        active_prompt = "لطفاً به این پیام صوتی گوش بده و پاسخ کامل بده."

if active_prompt:
    if not api_key:
        st.error("⚠️ کلید API در بخش Secrets سایت تنظیم نشده است!")
        st.stop()

    active_image = camera_photo if camera_photo is not None else uploaded_image

    st.session_state.messages.append({"role": "user", "content": active_prompt})
    with st.chat_message("user"):
        st.markdown(active_prompt)
        if active_image:
            st.image(active_image, caption="تصویر ارسال‌شده", width=250)
        if voice_prompt:
            st.audio(voice_prompt)

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(
            model_name="gemini-3.5-flash-lite",
            system_instruction=system_instruction
        )
        
        chat_history = [
            {"role": "user" if m["role"] == "user" else "model", "parts": [m["content"]]}
            for m in st.session_state.messages[:-1]
        ]
        chat = model.start_chat(history=chat_history)
        
        final_prompt = active_prompt
        
        if use_web_search and not voice_prompt and not active_image and len(active_prompt.strip()) > 3 and active_prompt.strip() not in ["سلام", "خوبی", "چطوری", "hi", "hello"]:
            with st.spinner("🌐 در حال بررسی اطلاعات..."):
                history_context = " | ".join([m["content"] for m in st.session_state.messages[-3:]])
                query_maker = model.generate_content(
                    f"با توجه به گفتگو: [{history_context}]\nاگر آخرین پیام نیاز به جستجوی اطلاعات جدید در اینترنت دارد، فقط یک عبارت جستجوی کوتاه (حداکثر ۵ کلمه) بنویس. در غیر این صورت بنویس NO_SEARCH."
                )
                search_query = query_maker.text.strip()
                
                if "NO_SEARCH" not in search_query and len(search_query) > 2:
                    web_data = search_the_web(search_query)
                    if web_data:
                        final_prompt = f"سوال کاربر: {active_prompt}\nداده‌های وب: {web_data}\nپاسخ را کاملاً طبیعی و بدون اشاره به جستجو بنویس."

        content_parts = [final_prompt]
        
        if active_image:
            img = Image.open(active_image)
            content_parts.append(img)
            
        if voice_prompt:
            audio_bytes = voice_prompt.read()
            content_parts.append({
                "mime_type": "audio/wav",
                "data": audio_bytes
            })

        with st.spinner("🧠 در حال پردازش چندرسانه‌ای..."):
            response = chat.send_message(content_parts)
            reply_text = response.text
            
            audio_data = None
            if enable_audio:
                try:
                    audio_data = text_to_speech(reply_text, slow_mode=slow_speech)
                except Exception:
                    audio_data = None

        with st.chat_message("assistant"):
            st.markdown(reply_text)
            if audio_data:
                st.audio(audio_data, format="audio/mp3")
                
        st.session_state.messages.append({
            "role": "assistant", 
            "content": reply_text,
            "audio": audio_data
        })

    except Exception as e:
        st.error(f"خطا در پردازش: {e}")
