"""DeepSeek client — used for exactly two steps: interpret and synthesise."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from openai import OpenAI


@dataclass
class LLMUsage:
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0

    def add(self, usage) -> None:
        self.calls += 1
        if usage is not None:
            self.prompt_tokens += usage.prompt_tokens or 0
            self.completion_tokens += usage.completion_tokens or 0


class LLMError(RuntimeError):
    pass


class DeepSeek:
    def __init__(self, api_key: str, model: str = "deepseek-chat",
                 base_url: str = "https://api.deepseek.com"):
        self.model = model
        self._client = OpenAI(api_key=api_key, base_url=base_url)
        self.usage = LLMUsage()

    # ---- JSON mode ----

    def json_call(self, system: str, user: str, *, max_tokens: int = 800,
                  temperature: float = 0.0) -> dict:
        resp = self._client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": user}],
            response_format={"type": "json_object"},
            temperature=temperature,
            max_tokens=max_tokens,
        )
        self.usage.add(resp.usage)
        content = resp.choices[0].message.content or "{}"
        try:
            return json.loads(content)
        except json.JSONDecodeError as exc:
            raise LLMError(f"DeepSeek returned invalid JSON: {content[:300]}") from exc

    # NOTE: there is deliberately NO plain-text method here.  Answer synthesis is
    # local (skill.answer_template) — no Fusion data is ever sent to the LLM.
