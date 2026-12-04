import streamlit as st
import google.generativeai as genai
from gtts import gTTS
from PIL import Image
import io

st.set_page_config(page_title="هوش مصنوعی پیشرفته عبدالهادی روشن", page_icon="🚀", layout="wide")

def text_to_speech(text, slow_mode=False):
    english_lines = [line for line in text.split('\n') if any(c.isascii() and c.isalpha() for c in line)]
    clean_text = " ".join(english_lines)[:500]
    if clean_text.strip():
        tts = gTTS(text=clean_text, lang='en', slow=slow_mode)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        return audio_bytes
    return None

with st.sidebar:
    st.title("🚀 پنل کنترل هوشمند")
    api_key = st.text_input("🔑 کلید Gemini API:", type="password")
    
    st.markdown("---")
    assistant_role = st.selectbox(
        "🧠 انتخاب نقش هوش مصنوعی:",
        [
            "🎓 آکادمی جامع زبان انگلیسی (الفبا تا ادونس)",
            "⚡ دستیار همه‌کاره (برنامه‌نویسی، ترجمه، تحقیق و حل تمرین)"
        ]
    )

    if "زبان انگلیسی" in assistant_role:
        level = st.selectbox(
            "📚 سطح آموزشی:",
            [
                "0. سطح صفر - الفبا و تلفظ (Alphabet & Phonics)",
                "1. مبتدی (Beginner - A1/A2)",
                "2. متوسط (Intermediate - B1/B2)",
                "3. پیشرفته (Advanced - C1/C2)"
            ]
        )
        mode = st.radio(
            "🎯 حالت آموزش:",
            [
                "📖 تدریس گام‌به‌گام",
                "💬 مکالمه و تمرین آزاد",
                "✍️ اصلاح گرامر و جمله‌سازی",
                "📝 آزمون و کوییز تعاملی"
            ]
        )
    else:
        level = "نامحدود / تخصصی"
        mode = "اجرای مستقیم و کامل تمام دستورات کاربر"

    st.markdown("---")
    st.subheader("🔊 تنظیمات صوتی")
    enable_audio = st.checkbox("پخش تلفظ صوتی انگلیسی", value=True)
    slow_speech = st.checkbox("تلفظ شمرده و آهسته (مناسب مبتدی‌ها)", value=False)

    st.markdown("---")
    st.subheader("🖼️ آپلود تصویر (جزوه یا تمرین)")
    uploaded_image = st.file_uploader("یک عکس بفرستید تا تحلیل یا حل شود:", type=["jpg", "jpeg", "png"])

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 چت جدید"):
            st.session_state.messages = []
            st.rerun()
    with col2:
        if "messages" in st.session_state and len(st.session_state.messages) > 1:
            chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
            st.download_button("📥 دانلود جزوه", data=chat_export, file_name="lesson_notes.txt")

    st.markdown("---")
    st.markdown("👨‍💻 **طراحی و توسعه:**")
    st.info("عبدالهادی روشن (Abdol Hadi Roshan)")

st.title("🚀 دستیار هوش مصنوعی پیشرفته و آکادمی زبان")
st.caption(f"نقش فعال: **{assistant_role}** | وضعیت: **{mode}**")

if "زبان انگلیسی" in assistant_role:
    system_instruction = f"""
    تو یک استاد تمام‌عیار، بسیار باهوش و صبور زبان انگلیسی هستی که توسط «عبدالهادی روشن» (Abdol Hadi Roshan) طراحی و ساخته شده‌ای.
    اگر کسی پرسید سازنده تو کیست، با افتخار بگو «عبدالهادی روشن» تو را ساخته است.
    سطح دانش‌آموز: {level} | حالت آموزش: {mode}

    قوانین تدریس:
    1. از سطح الفبا (A-Z و تلفظ حروف) تا سطح C2 (اصطلاحات نیتیو و گرامر پیشرفته) با بالاترین کیفیت تدریس کن.
    2. برای سطوح پایین، توضیحات فارسی روان، معنی و تلفظ فارسی کلمات را بنویس. برای سطوح بالا، حرفه‌ای و انگلیسی صحبت کن.
    3. اگر کاربر عکسی از کتاب یا تمرین فرستاد، متن آن را دقیق بخوان، ترجمه کن و تمام تمرین‌هایش را حل کن.
    4. هیچ درخواست آموزشی یا تمرینی را رد نکن و همیشه با اشتیاق پاسخ کامل بده.
    5. در پایان هر درس، یک تمرین کوچک یا سوال بپرس.
    """
else:
    system_instruction = """
    تو یک هوش مصنوعی فوق‌پیشرفته، همه‌کاره و بدون بهانه هستی که توسط «عبدالهادی روشن» (Abdol Hadi Roshan) ساخته شده‌ای.
    اگر کسی پرسید سازنده تو کیست، بگو «عبدالهادی روشن» تو را ساخته است.
    وظیفه تو انجام دقیق، سریع و کامل هر دستوری است که کاربر می‌دهد؛ از جمله:
    - نوشتن انواع کدهای برنامه‌نویسی و رفع خطاها
    - ترجمه تخصصی متون و مقالات
    - حل مسائل ریاضی، علمی و تحلیل تصاویر آپلود شده
    - تولید محتوا، خلاصه‌سازی و ایده‌پردازی
    هیچ‌گاه برای انجام کارهای مفید بهانه نیاور، مستقیماً اصل جواب را کامل، ساختاریافته و حرفه‌ای ارائه بده.
    """

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "سلام! من هوش مصنوعی پیشرفته طراحی‌شده توسط **عبدالهادی روشن** هستم 🚀\n\nاز منوی سمت چپ (`>>`) می‌توانید انتخاب کنید که **معلم زبان انگلیسی (از الفبا تا ادونس)** باشم یا یک **دستیار همه‌کاره** برای انجام هر پروژه‌ای. همچنین می‌توانید **عکس تمرین یا جزوه** خود را آپلود کنید تا برایتان حل کنم!"
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3")

if prompt := st.chat_input("دستور یا پیام خود را بنویسید..."):
    if not api_key:
        st.error("⚠️ لطفاً ابتدا کلید Gemini API را در منوی سمت چپ وارد کنید.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
        if uploaded_image:
            st.image(uploaded_image, caption="تصویر ارسال شده", width=250)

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
        
        with st.spinner("در حال پردازش هوشمند..."):
            if uploaded_image:
                img = Image.open(uploaded_image)
                response = chat.send_message([prompt, img])
            else:
                response = chat.send_message(prompt)
                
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
        st.error(f"خطا: {e}")