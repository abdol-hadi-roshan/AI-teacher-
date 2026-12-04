import streamlit as st
import google.generativeai as genai
from gtts import gTTS
import io

st.set_page_config(page_title="آکادمی هوشمند زبان انگلیسی", page_icon="🎓", layout="wide")

def text_to_speech(text):
    english_lines = [line for line in text.split('\n') if any(c.isascii() and c.isalpha() for c in line)]
    clean_text = " ".join(english_lines)[:400]
    if clean_text.strip():
        tts = gTTS(text=clean_text, lang='en', slow=False)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        return audio_bytes
    return None

with st.sidebar:
    st.title("⚙️ تنظیمات آکادمی")
    api_key = st.text_input("کلید Gemini API را وارد کنید:", type="password")
    
    st.markdown("---")
    level = st.selectbox(
        "📚 سطح آموزشی خود را انتخاب کنید:",
        [
            "0. سطح صفر - الفبا و تلفظ (Alphabet & Phonics)",
            "1. مبتدی (Beginner - A1/A2)",
            "2. متوسط (Intermediate - B1/B2)",
            "3. پیشرفته (Advanced - C1/C2)"
        ]
    )
    
    mode = st.radio(
        "🎯 حالت آموزش را انتخاب کنید:",
        [
            "📖 تدریس گام‌به‌گام (درس به درس)",
            "💬 مکالمه و تمرین آزاد",
            "✍️ اصلاح گرامر و جمله‌سازی",
            "📝 آزمون و کوییز تعاملی"
        ]
    )
    
    enable_audio = st.checkbox("🔊 پخش صوتی تلفظ انگلیسی", value=True)
    
    st.markdown("---")
    if st.button("🔄 شروع مکالمه جدید"):
        st.session_state.messages = []
        st.rerun()

st.title("🎓 آکادمی هوشمند آموزش زبان انگلیسی (از الفبا تا پیشرفته)")
st.caption(f"سطح فعلی: **{level}** | حالت: **{mode}**")

system_instruction = f"""
تو یک استاد تمام‌عیار، دلسوز و بسیار حرفه‌ای زبان انگلیسی هستی که از سطح الفبا تا سطح C2 (ادونس) تدریس می‌کنی.
سطح انتخابی دانش‌آموز: {level}
حالت آموزش فعلی: {mode}

قوانین مهم تدریس تو:
1. اگر سطح «0. سطح صفر - الفبا» انتخاب شده: از حروف الفبای انگلیسی (A تا Z)، صدای حروف (Phonics)، نحوه خواندن و کلمات بسیار ساده شروع کن و توضیحات را کاملاً به فارسی روان بنویس.
2. اگر سطح «مبتدی» است: جملات کوتاه انگلیسی بنویس، معنی فارسی و تلفظ فارسی آن‌ها را هم بیاور و گرامر پایه (مثل افعال to be، زمان حال ساده) را آموزش بده.
3. اگر سطح «متوسط» است: بیشتر به انگلیسی صحبت کن، گرامرهای پیچیده‌تر (زمان‌های گذشته، آینده، شرطی‌ها) را آموزش بده و فقط نکات سخت را به فارسی توضیح بده.
4. اگر سطح «پیشرفته» است: کاملاً به انگلیسی طبیعی و نیتیو صحبت کن، اصطلاحات (Idioms)، افعال عبارتی (Phrasal Verbs) و نکات ظریف را آموزش بده.
5. بر اساس «حالت آموزش» عمل کن:
   - در حالت «تدریس گام‌به‌گام»: درس را به بخش‌های کوچک تقسیم کن، مثال بزن و تا دانش‌آموز یاد نگرفته به درس بعد نرو.
   - در حالت «اصلاح گرامر»: هر جمله‌ای که کاربر می‌نویسد را تحلیل کن، نسخه صحیح و طبیعی‌تر را بنویس و دلیل اشتباه را توضیح بده.
   - در حالت «آزمون»: از کاربر سوال چهارگزینه‌ای یا جای‌خالی بپرس، منتظر جواب بمان و سپس نمره و توضیح بده.
6. همیشه در پایان پاسخ یک سوال یا تمرین کوتاه بده تا دانش‌آموز درگیر یادگیری شود.
"""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "سلام! به آکادمی هوشمند زبان انگلیسی خوش آمدید 🎓\n\nمن آماده‌ام از **حروف الفبا (A, B, C)** تا **پیشرفته‌ترین مکالمات** را قدم‌به‌قدم به شما آموزش دهم. از منوی سمت چپ سطح و حالت دلخواهتان را انتخاب کنید و پیام بدهید تا شروع کنیم! (مثلاً بنویسید: **شروع درس اول**)"
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3")

if prompt := st.chat_input("اینجا بنویسید (مثلاً: درس اول الفبا رو شروع کن یا جمله‌ام رو چک کن)..."):
    if not api_key:
        st.error("⚠️ لطفاً ابتدا کلید Gemini API خود را در منوی سمت چپ وارد کنید.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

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
        
        with st.spinner("استاد در حال آماده کردن پاسخ..."):
            response = chat.send_message(prompt)
            reply_text = response.text
            
            audio_data = None
            if enable_audio:
                try:
                    audio_data = text_to_speech(reply_text)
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
        st.error(f"خطا در ارتباط با هوش مصنوعی: {e}")