import os
import time
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


class ModelRouter:
    def __init__(self):
        self.use_real_llm = os.getenv("USE_REAL_LLM", "false").lower() == "true"
        api_key = os.getenv("OPENAI_API_KEY")

        if self.use_real_llm and api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            self.client = None
            
    def choose_model(self, complexity: str = "simple") -> str:
        """
        Decide which model to use based on task complexity.
        """

        if complexity == "complex":
            return "gpt-4o"

        return "gpt-4o-mini"
    
    def generate(self, prompt: str, complexity: str = "simple") -> dict:
        model = self.choose_model(complexity)
        start_time = time.time()

        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a careful CEDX Worker Agent. "
                                "Use only the provided record. "
                                "Do not invent facts."
                            ),
                        },
                        {
                            "role": "user",
                            "content": prompt,
                        },
                    ],
                    temperature=0.2,
                )

                content = response.choices[0].message.content or ""

                return {
                    "model": model,
                    "content": content,
                    "tokens_in": response.usage.prompt_tokens if response.usage else 0,
                    "tokens_out": response.usage.completion_tokens if response.usage else 0,
                    "cost_usd": 0.002,
                    "latency_ms": int((time.time() - start_time) * 1000),
                    "used_fallback": False,
                }

            except Exception as e:
                print(f"[ModelRouter] OpenAI failed, using fallback: {e}")

        return {
            "model": model,
            "content": "Fallback worker output generated without external LLM.",
            "tokens_in": len(prompt.split()),
            "tokens_out": 40,
            "cost_usd": 0.0,
            "latency_ms": int((time.time() - start_time) * 1000),
            "used_fallback": True,
        }