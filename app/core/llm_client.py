import json
from typing import Any, Optional
from openai import AsyncAzureOpenAI

class AzureOpenAIClient:
    def __init__(self, api_key: str, endpoint: str, api_version: str, deployment_name: str):
        self.client = AsyncAzureOpenAI(api_key=api_key, api_version=api_version, azure_endpoint=endpoint)
        self.deployment_name = deployment_name

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, response_format: Optional[str] = None, temperature: float = 0.7, max_tokens: int = 2000) -> Any:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        kwargs = {"model": self.deployment_name, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        if response_format == "json":
            kwargs["response_format"] = {"type": "json_object"}
        response = await self.client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        if response_format == "json":
            try:
                return json.loads(content)
            except:
                return {"raw": content}
        return content