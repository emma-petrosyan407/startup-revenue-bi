import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / ".env")

DEFAULT_MODEL = "openai/gpt-oss-120b"


class LLMClient:

    def __init__(self, model=DEFAULT_MODEL):

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise RuntimeError("GROQ_API_KEY is missing")

        self.model = model

        self.client = Groq(
            api_key=api_key,
            timeout=60.0,
            max_retries=2
        )

    def generate(
        self,
        system_prompt,
        user_prompt,
        max_tokens=2048
    ):

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            max_completion_tokens=max_tokens
        )

        answer = response.choices[0].message.content

        if not answer or not answer.strip():
            raise RuntimeError("Empty LLM response")

        return answer.strip()
