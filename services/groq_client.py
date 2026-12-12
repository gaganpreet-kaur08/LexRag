from groq import Groq
from config.settings import Settings


class GroqClient:

    def __init__(self):
        if not Settings.GROQ_API_KEY:
            raise ValueError("Missing GROQ_API_KEY")

        self.client = Groq(api_key=Settings.GROQ_API_KEY)

        # Use model from .env or fallback safely
        self.model = Settings.GROQ_MODEL or "openai/gpt-oss-20b"
        self.fallback_models = [
            self.model,
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b",
            "openai/gpt-oss-safeguard-20b",
        ]

    def chat(self, system_prompt, user_prompt, temperature=0, max_tokens=1024):
        last_exception = None
        seen_models = set()
        for model in self.fallback_models:
            if model in seen_models:
                continue
            seen_models.add(model)
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                content = response.choices[0].message.content
                if content:
                    return content
            except Exception as e:
                last_exception = e
                continue

        if last_exception:
            raise last_exception
        raise RuntimeError("Failed to get response from Groq API")