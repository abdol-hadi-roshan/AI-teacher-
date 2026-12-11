import os
from pathlib import Path
from google import genai
from google.genai import types


class GeminiGitHubAssistant:
    """کلاس نمونه برای استفاده از قابلیت‌های Gemini در پروژه‌ها یا GitHub Actions."""

    def __init__(self, model: str = "gemini-2.5-flash", system_instruction: str | None = None):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("متغیر محیطی GEMINI_API_KEY تنظیم نشده است.")

        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.7,
        )
        self.chat = self.client.chats.create(model=self.model, config=self.config)

    def ask(self, prompt: str) -> str:
        """ارسال پیام متنی در بستر گفتگوی پیوسته."""
        response = self.chat.send_message(prompt)
        return response.text or ""

    def analyze_file(self, file_path: str, prompt: str) -> str:
        """آپلود و تحلیل یک فایل (مانند تصویر، PDF یا سند) و دریافت پاسخ متنی."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"فایل پیدا نشد: {file_path}")

        uploaded_file = self.client.files.upload(file=path)
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=[uploaded_file, prompt],
                config=self.config,
            )
            return response.text or ""
        finally:
            # پاکسازی فایل آپلودشده پس از دریافت پاسخ
            self.client.files.delete(name=uploaded_file.name)


if __name__ == "__main__":
    assistant = GeminiGitHubAssistant(
        system_instruction="شما یک دستیار فنی دقیق و کاربردی در محیط گیت‌هاب هستید."
    )
    print(assistant.ask("یک مثال کوتاه برای خودکارسازی بررسی کد با GitHub Actions بده."))
