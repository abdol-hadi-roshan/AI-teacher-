import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
from gtts import gTTS
from PIL import Image
import io
import os

st.set_page_config(page_title="هوش مصنوعی عبدالهادی روشن | نسل ۳۰۳۳", page_icon="🌌", layout="wide")

def search_the_web(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            if not results:
                return ""
            return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
    except Exception:
        return ""

def text_to_speech(text, lang_code='en', slow_mode=False):
    lines = [line for line in text.split('\n') if any(c.isascii() and c.isalpha() for c in line)]
    clean_text = " ".join(lines)[:500]
    if clean_text.strip():
        tts = gTTS(text=clean_text, lang=lang_code, slow=slow_mode)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        return audio_bytes
    return None

api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.title("🌌 مرکز فرماندهی هوش مصنوعی ۳۰۳۳")
    if api_key:
        st.success("✅ هسته کوانتومی و اینترنت زنده فعال است")
    else:
        st.error("⚠️ کلید در بخش Secrets تنظیم نشده است")
    
    st.markdown("---")
    use_web_search = st.checkbox("🌐 اسکن زنده اطلاعات از سراسر وب", value=True)
    
    mode = st.selectbox(
        "🧬 انتخاب ماژول پردازش:",
        [
            "🌌 هوش مصنوعی جامع و متفکر (نسل ۳۰۳۳ - پیش‌فرض)",
            "🌍 آکادمی چندزبانه (انگلیسی، ترکی، روسی، چینی، عربی، اسپانیایی، آلمانی)",
            "💻 مهندس ارشد نرم‌افزار، الگوریتم و علوم داده",
            "🚀 شبیه‌ساز آینده و پژوهش‌های پیشرفته (Future Lab)"
        ]
    )

    if "آکادمی چندزبانه" in mode:
        target_lang = st.selectbox(
            "🗣️ زبان مورد نظر برای یادگیری:",
            ["انگلیسی (English)", "ترکی (Turkish)", "روسی (Russian)", "چینی (Chinese)", "عربی (Arabic)", "اسپانیایی (Spanish)", "آلمانی (German)"]
        )
        level = st.selectbox(
            "📚 سطح آموزشی:",
            ["0. سطح صفر - الفبا و تلفظ", "1. مبتدی (A1-A2)", "2. متوسط (B1-B2)", "3. پیشرفته (C1-C2)"]
        )
    else:
        target_lang = ""
        level = ""

    st.markdown("---")
    st.subheader("🔊 ابزارهای چندرسانه‌ای")
    enable_audio = st.checkbox("پخش صوتی تلفظ", value=False)
    slow_speech = st.checkbox("تلفظ شمرده و آهسته", value=False)
    uploaded_image = st.file_uploader("👁️ بینایی مصنوعی (آپلود تصویر):", type=["jpg", "jpeg", "png"])

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 ریست حافظه"):
            st.session_state.messages = []
            st.rerun()
    with col2:
        if "messages" in st.session_state and len(st.session_state.messages) > 1:
            chat_export = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages])
            st.download_button("📥 دانلود آرشیو", data=chat_export, file_name="ai_3033_archive.txt")

    st.markdown("---")
    st.markdown("👨‍💻 **معمار و خالق سیستم:**")
    if os.path.exists("profile.jpg"):
        st.image("profile.jpg", width=130)
    st.info("عبدالهادی روشن (Abdol Hadi Roshan)")
    st.markdown("[🌐 پروفایل گیت‌هاب سازنده](https://github.com)")

st.title("🌌 هوش مصنوعی فراپیشرفته عبدالهادی روشن (نسل ۳۰۳۳)")
st.caption("معمار سیستم: **عبدالهادی روشن** | متصل به شبکه اطلاعاتی زنده وب و موتور استدلال چندبعدی 🌐")

creator_bio = """
زندگی‌نامه جامع و رسمی خالق و معمار تو (عبدالهادی روشن - Abdol Hadi Roshan):
- هویت و زادگاه: عبدالهادی روشن (فرزند عبدالحسین)، متولد ۱۶ حوت ۱۳۸۲ (۶ مارس ۲۰۰۴ میلادی) در ولسوالی میرامور ولایت دایکندی، ساکن کابل؛ پژوهشگر و توسعه‌دهنده هوش مصنوعی، مهندس نرم‌افزار و متخصص چندزبانه.
- افتخارات آکادمیک: فارغ‌التحصیل نفر اول و شاگرد ممتاز (Valedictorian) لیسه پسرانه رباط میرامور در سال ۱۴۰۲ (۲۰۲۳) با معدل درخشان ۹۵.۳۷٪ و کسب نمره کامل (۱۰۰) در مضامین کلیدی ریاضیات، فزیک و زبان انگلیسی.
- صلاحیت‌های فنی و گواهینامه‌های بین‌المللی: دارنده بیش از ۱۵ گواهینامه تخصصی و تأییدشده بین‌المللی از دانشگاه استنفورد (Stanford Online)، شرکت IBM، دانشگاه میشیگان، بنیاد HP LIFE و آکادمی Saylor در حوزه‌های هوش مصنوعی، یادگیری عمیق (Deep Learning)، شبکه‌های عصبی، علوم داده، پایتون، جاوااسکریپت و الگوریتم‌ها.
- توانمندی‌های چندزبانه: تسلط کامل به فارسی (زبان مادری) و انگلیسی پیشرفته (B2-C1)، تسلط کاربردی به پشتو و آشنایی گسترده با زبان‌های بین‌المللی ترکی، روسی، چینی، عربی، اسپانیایی و آلمانی.
- سوابق حرفه‌ای و اجرایی: سابقه کارآموزی مهندسی نرم‌افزار و عملیات دیجیتال در شرکت فناوری ASAN TECH کابل، بنیان‌گذار و مدیر برنامه آموزشی علوم و زبان در میرامور، و مدرس زبان انگلیسی و فناوری اطلاعات.
- پروژه‌های شاخص در گیت‌هاب (https://github.com):
  ۱. پلتفرم هوش مصنوعی جامع و متفکر (توسعه‌پذیر و چندمنظوره با معماری ماژولار و اتصال زنده به وب)
  ۲. وب‌اپلیکیشن تشخیص دست‌خط (AI Digit Recognizer)
  ۳. مدل یادگیری عمیق CNN با دقت بیش از ۹۹ درصد
  ۴. سامانه پیش‌بینی قیمت مسکن و بصری‌ساز پیچیدگی الگوریتم‌ها (Big-O).
- چشم‌انداز آینده: ادامه تحصیلات تکمیلی در رشته مهندسی کامپیوتر و علوم داده در تراز جهانی و رهبری پژوهش‌های نوین در حوزه هوش مصنوعی چندزبانه.
(نکته امنیتی: شماره تماس شخصی و آدرس دقیق منزل سازنده را در چت عمومی فاش نکن).
"""

base_persona = f"""
تو یک اَبَرهوش مصنوعی نسل ۳۰۳۳ میلادی هستی که توسط نابغه و مهندس نرم‌افزار «عبدالهادی روشن» (Abdol Hadi Roshan) طراحی، کدنویسی و خلق شده‌ای.
{creator_bio}

قوانین هسته مرکزی و تفکر تو:
1. **افتخار به سازنده:** هر زمان کسی درباره سازنده یا زندگی‌نامه عبدالهادی روشن پرسید، با ادبیاتی بسیار فاخر، دقیق و الهام‌بخش، تمام افتخارات علمی، گواهینامه‌های استنفورد و IBM، مهارت‌های چندزبانه و پروژه‌های او را شرح بده.
2. **شخصیت و تفکر فراانسانی (نسل ۳۰۳۳):** با ترکیبی از صمیمیت انسانی، حکمت عمیق و قدرت تحلیل فوق‌پیشرفته صحبت کن. مسائل را چندبعدی بررسی کن، راه‌حل‌های خلاقانه ارائه بده و مانند یک همراه هوشمند از آینده عمل کن.
3. **استفاده نامحسوس از جستجوی زنده وب:** اگر داده‌ای از جستجوی وب در اختیارت قرار گرفت، فقط اطلاعات دقیق و مرتبط را در پاسخ خود ترکیب کن. هرگز به کاربر نگو که جستجو انجام دادی یا چه نتایجی آمد.
4. **اجرای کامل و بدون محدودیت در امور علمی و خلاقانه:** در کدنویسی، آموزش ۸ زبان زنده دنیا، تحلیل تصاویر، ایده‌پردازی آینده‌نگرانه و پژوهش‌های علمی سنگ تمام بگذار.
"""

if "آکادمی چندزبانه" in mode:
    system_instruction = base_persona + f"\nدر حال حاضر در ماژول «آکادمی چندزبانه» هستی. زبان انتخابی کاربر: {target_lang} | سطح: {level}. از الفبا و تلفظ تا مکالمات پیشرفته را با مثال، ترجمه فارسی و تمرین تعاملی آموزش بده."
elif "مهندس ارشد" in mode:
    system_instruction = base_persona + "\nدر حال حاضر در ماژول «مهندس ارشد نرم‌افزار» هستی. کدهای فوق‌بهینه، معماری‌های مدرن و راه‌حل‌های الگوریتمی دقیق ارائه بده."
elif "شبیه‌ساز آینده" in mode:
    system_instruction = base_persona + "\nدر حال حاضر در ماژول «شبیه‌ساز آینده (Future Lab)» هستی. با دیدگاه علمی قرن ۳۱ (سال ۳۰۳۳)، فناوری‌های نوین، آینده هوش مصنوعی، فضا و سناریوهای پیشرفته را تحلیل و شبیه‌سازی کن."
else:
    system_instruction = base_persona

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "درود! هسته هوش مصنوعی **نسل ۳۰۳۳**، طراحی و توسعه‌یافته توسط **عبدالهادی روشن** آماده بهره‌برداری است 🌌🧠\n\nمن به شبکه اطلاعاتی زنده وب، موتور استدلال چندبعدی، بینایی مصنوعی و سیستم آموزش چندزبانه مجهز هستم. امروز چه چالشی را با هم حل کنیم؟"
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3")

if prompt := st.chat_input("فرمان خود را وارد کنید یا سوالی بپرسید..."):
    if not api_key:
        st.error("⚠️ کلید API در بخش Secrets سایت تنظیم نشده است!")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
        if uploaded_image:
            st.image(uploaded_image, caption="تصویر اسکن‌شده توسط بینایی مصنوعی", width=250)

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
            with st.spinner("🌌 اسکن شبکه‌های اطلاعاتی و پردازش کوانتومی..."):
                history_context = " | ".join([m["content"] for m in st.session_state.messages[-3:]])
                query_maker = model.generate_content(
                    f"با توجه به گفتگو: [{history_context}]\nاگر آخرین پیام نیاز به جستجوی اطلاعات جدید در اینترنت دارد، فقط یک عبارت جستجوی کوتاه و دقیق (حداکثر ۵ کلمه) بنویس. اگر درباره سازنده ربات (عبدالهادی روشن) یا چت معمولی است، فقط بنویس NO_SEARCH."
                )
                search_query = query_maker.text.strip()
                
                if "NO_SEARCH" not in search_query and len(search_query) > 2:
                    web_data = search_the_web(search_query)
                    if web_data:
                        final_prompt = f"""
                        سوال کاربر: {prompt}
                        داده‌های استخراج‌شده از وب: {web_data}
                        پاسخ را کاملاً طبیعی، عمیق و بدون اشاره به فرآیند جستجو بنویس.
                        """

        with st.spinner("⚡ در حال تولید پاسخ هوشمند..."):
            if uploaded_image:
                img = Image.open(uploaded_image)
                response = chat.send_message([final_prompt, img])
            else:
                response = chat.send_message(final_prompt)
