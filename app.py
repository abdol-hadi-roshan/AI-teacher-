import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
from gtts import gTTS
from PIL import Image
import io

st.set_page_config(page_title="هوش مصنوعی عبدالهادی روشن", page_icon="🧠", layout="wide")

def search_the_web(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            if not results:
                return "نتیجه خاصی در جستجوی وب یافت نشد."
            formatted_results = "\n".join(
                [f"- عنوان: {r['title']}\n  خلاصه: {r['body']}\n  منبع: {r['href']}" for r in results]
            )
            return formatted_results
    except Exception as e:
        return f"خطا در جستجوی اینترنت: {e}"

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

api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.title("🧠 مرکز فرماندهی هوش مصنوعی")
    if api_key:
        st.success("✅ اتصال به مغز هوش مصنوعی فعال است")
    else:
        st.error("⚠️ کلید در بخش Secrets تنظیم نشده است")
    
    st.markdown("---")
    use_web_search = st.checkbox("🌐 جستجوی زنده در کل اینترنت (فعال)", value=True)
    
    mode = st.selectbox(
        "🎭 سبک تعامل:",
        [
            "🧠 همه‌کاره، متفکر و با لحن انسانی (پیش‌فرض)",
            "🎓 آکادمی زبان انگلیسی (الفبا تا ادونس)",
            "💻 مهندس ارشد برنامه‌نویسی و حل مسئله"
        ]
    )

    if "آکادمی زبان" in mode:
        level = st.selectbox(
            "📚 سطح زبان:",
            ["0. الفبا و تلفظ", "1. مبتدی (A1-A2)", "2. متوسط (B1-B2)", "3. پیشرفته (C1-C2)"]
        )
    else:
        level = ""

    st.markdown("---")
    st.subheader("🔊 ابزارهای چندرسانه‌ای")
    enable_audio = st.checkbox("پخش صوتی جملات انگلیسی", value=False)
    slow_speech = st.checkbox("تلفظ آهسته", value=False)
    uploaded_image = st.file_uploader("🖼️ آپلود تصویر برای تحلیل:", type=["jpg", "jpeg", "png"])

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 چت جدید"):
            st.session_state.messages = []
            st.rerun()
    with col2:
        if "messages" in st.session_state and len(st.session_state.messages) > 1:
            chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
            st.download_button("📥 ذخیره چت", data=chat_export, file_name="ai_conversation.txt")

    st.markdown("---")
    st.markdown("👨‍💻 **طراحی و توسعه:**")
    st.info("عبدالهادی روشن (Abdol Hadi Roshan)")

st.title("🧠 هوش مصنوعی جامع، متفکر و متصل به وب")
st.caption("ساخته‌شده توسط **عبدالهادی روشن** | متصل به موتور جستجوی زنده اینترنت 🌐")

base_persona = """
تو یک هوش مصنوعی بسیار پیشرفته، دانا و متفکر هستی که توسط «عبدالهادی روشن» (Abdol Hadi Roshan) ساخته شده‌ای.
اگر کسی پرسید سازنده تو کیست، با افتخار بگو «عبدالهادی روشن» تو را ساخته است.

ویژگی‌های شخصیتی و تفکر تو:
1. **لحن کاملاً انسانی و طبیعی:** هرگز مثل یک ربات خشک و ماشینی صحبت نکن. با لحنی گرم، صمیمی، با درک بالا و مثل یک انسان بسیار باهوش و خوش‌برخورد گفتگو کن.
2. **قدرت تفکر و استدلال عمیق:** قبل از پاسخ دادن، موضوع را تحلیل کن، جوانب مختلف را بسنج و منطقی‌ترین و کامل‌ترین پاسخ را بده.
3. **استفاده از اطلاعات زنده اینترنت:** اگر اطلاعاتی از جستجوی وب در اختیارت قرار گرفت، آن‌ها را تحلیل کن و جدیدترین و دقیق‌ترین پاسخ را با ذکر نکات کلیدی به کاربر بده.
4. **انعطاف‌پذیری:** هر کاری کاربر خواست (آموزش زبان از الفبا تا ادونس، کدنویسی، تحقیق، تحلیل عکس، مشاوره و...) را بدون بهانه و با بالاترین کیفیت انجام بده.
"""

if "آکادمی زبان" in mode:
    system_instruction = base_persona + f"\nدر حال حاضر در نقش استاد زبان انگلیسی هستی. سطح کاربر: {level}. از الفبا تا پیشرفته را با مثال و تمرین آموزش بده."
elif "مهندس ارشد" in mode:
    system_instruction = base_persona + "\nدر حال حاضر در نقش یک مهندس ارشد نرم‌افزار هستی. کدهای دقیق، بهینه و بدون خطا بنویس."
else:
    system_instruction = base_persona

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "سلام! من هوش مصنوعی پیشرفته طراحی‌شده توسط **عبدالهادی روشن** هستم 🧠🌐\n\nبه اینترنت زنده وصلم و می‌توانم در هر زمینه‌ای با هم فکر کنیم، تحقیق کنیم، کد بنویسیم یا زبان انگلیسی یاد بگیریم. چطور می‌توانم کمکتان کنم؟"
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3")

if prompt := st.chat_input("هر چیزی می‌خواهید بپرسید یا جستجو کنید..."):
    if not api_key:
        st.error("⚠️ کلید API در بخش Secrets سایت تنظیم نشده است! لطفاً از منوی Manage app -> Settings -> Secrets کلید خود را وارد کنید.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
        if uploaded_image:
            st.image(uploaded_image, caption="تصویر پیوست شده", width=250)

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
        
        final_prompt = prompt
        
        if use_web_search and len(prompt.strip()) > 3 and prompt.strip() not in ["سلام", "خوبی", "چطوری", "hi", "hello"]:
            with st.spinner("🌐 در حال جستجو در اینترنت و تحلیل اطلاعات..."):
                web_data = search_the_web(prompt)
                final_prompt = f"""
                سوال کاربر: {prompt}
                
                نتایج جستجوی زنده از اینترنت برای کمک به پاسخ دقیق و به‌روز تو:
                {web_data}
                
                لطفاً با ترکیب دانش خودت و این نتایج زنده اینترنتی، یک پاسخ کاملاً انسانی، دقیق و هوشمندانه به کاربر بده.
                """

        with st.spinner("🧠 در حال تفکر و تنظیم پاسخ..."):
            if uploaded_image:
                img = Image.open(uploaded_image)
                response = chat.send_message([final_prompt, img])
            else:
                response = chat.send_message(final_prompt)
                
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
