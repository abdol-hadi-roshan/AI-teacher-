                    en_prompt_res = prompt_translator.generate_content(
                        f"Translate and enhance this image generation request into a detailed English prompt. Style: {design_type}. Request: {img_description}. Output ONLY the English prompt."
                    )
                    img_bytes = generate_ai_image(en_prompt_res.text.strip(), width=w, height=h)
                    if img_bytes:
                        st.success("✅ طراحی آماده شد!")
                        st.image(img_bytes, caption=img_description)
                        st.download_button("📥 دانلود تصویر", data=img_bytes, file_name=f"AHR_Studio_{random.randint(1000,9999)}.png", mime="image/png")
                    else:
                        st.error("خطا در دریافت تصویر. دوباره امتحان کنید.")
                except Exception as e:
                    st.error(f"Error: {e}")

base_persona = f"""
تو «مغز متفکر AHR» هستی که توسط «AHR» (عبدالهادی روشن) طراحی و برنامه‌نویسی شده‌ای.
{creator_bio}

قوانین کلیدی:
1. به تمام زبان‌های زنده دنیا مسلط هستی و می‌توانی آموزش دهی یا گفتگو کنی.
2. با لحنی کاملاً انسانی، صمیمی، منطقی و علمی پاسخ بده.
3. اگر تصویر یا پیام صوتی ارسال شد، با دقت تحلیل کن.
4. سازنده‌ات را با نام «AHR» یا «عبدالهادی روشن» بشناس.
"""

if "آکادمی تمام زبان‌های دنیا" in mode:
    system_instruction = base_persona + f"\nدر نقش استاد حرفه‌ای زبان هستی. زبان انتخابی: {target_lang} | سطح: {level}. گام‌به‌گام با مثال و ترجمه آموزش بده."
elif "مهندس ارشد" in mode:
    system_instruction = base_persona + "\nدر نقش مهندس ارشد نرم‌افزار هستی. کدهای دقیق و مستند بنویس."
else:
    system_instruction = base_persona

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "سلام! من **مغز متفکر (AHR)** هستم 🧠✨\n\nهمین پایین پیام خود را بنویسید، عکس آپلود کنید، یا از تب‌های بالا وارد **تماس ویدیویی/صوتی** و **استودیو طراحی لوگو** شوید!"
        }
    ]

st.markdown("---")
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "audio" in msg and msg["audio"]:
            st.audio(msg["audio"], format="audio/mp3", autoplay=False)

text_prompt = st.chat_input("پیام خود را اینجا بنویسید و ارسال کنید...")

active_prompt = text_prompt
if send_call_btn and not active_prompt:
    if voice_input is not None and (camera_frame is not None or uploaded_image is not None):
        active_prompt = "به صدای من گوش بده و به تصویر ارسال‌شده نگاه کن و پاسخ کامل بده."
    elif voice_input is not None:
        active_prompt = "به صدای من گوش بده و جواب بده."
    elif camera_frame is not None or uploaded_image is not None:
        active_prompt = "این تصویر را بررسی و تحلیل کن."

if active_prompt:
    if not api_key:
        st.error("⚠️ کلید API تنظیم نشده است!")
        st.stop()

    active_image = camera_frame if camera_frame is not None else uploaded_image

    st.session_state.messages.append({"role": "user", "content": active_prompt})
    with st.chat_message("user"):
        st.markdown(active_prompt)
        if active_image:
            st.image(active_image, width=220)
        if voice_input:
            st.audio(voice_input)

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
        
        if use_web_search and not voice_input and not active_image and len(active_prompt.strip()) > 3 and active_prompt.strip() not in ["سلام", "خوبی", "چطوری", "hi", "hello"]:
            with st.spinner("🌐 جستجو در وب..."):
                history_context = " | ".join([m["content"] for m in st.session_state.messages[-3:]])
                query_maker = model.generate_content(
                    f"با توجه به گفتگو: [{history_context}]\nاگر نیاز به جستجوی اینترنتی دارد فقط یک عبارت جستجوی کوتاه (حداکثر ۵ کلمه) بنویس، در غیر این صورت بنویس NO_SEARCH."
                )
                search_query = query_maker.text.strip()
                
                if "NO_SEARCH" not in search_query and len(search_query) > 2:
                    web_data = search_the_web(search_query)
                    if web_data:
                        final_prompt = f"سوال کاربر: {active_prompt}\nداده‌های وب: {web_data}\nپاسخ را کاملاً طبیعی و انسانی بنویس."

        content_parts = [final_prompt]
        if active_image:
            img = Image.open(active_image)
            content_parts.append(img)
        if voice_input:
            audio_bytes = voice_input.read()
            content_parts.append({
                "mime_type": "audio/wav",
                "data": audio_bytes
            })

        with st.spinner("🧠 مغز متفکر AHR در حال پاسخ‌گویی..."):
            response = chat.send_message(content_parts)
            reply_text = response.text
            
            audio_output = None
            if auto_speak or voice_input is not None:
                try:
                    audio_output = asyncio.run(generate_neural_voice(reply_text, selected_voice_id))
                except Exception:
                    audio_output = None

        with st.chat_message("assistant"):
            st.markdown(reply_text)
            if audio_output:
                st.audio(audio_output, format="audio/mp3", autoplay=True)
                
        st.session_state.messages.append({
            "role": "assistant", 
            "content": reply_text,
            "audio": audio_output
        })

    except Exception as e:
        st.error(f"Error: {e}")