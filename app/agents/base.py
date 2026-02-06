from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging
from app.core.llm_client import AzureOpenAIClient

class BaseAgent(ABC):
    def __init__(self, name: str, llm_client: Optional[AzureOpenAIClient] = None):
        self.name = name
        self.llm = llm_client
        self.logger = logging.getLogger(f"agent.{name}")

    @abstractmethod
    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        pass

    async def _call_llm(self, prompt: str, system_prompt: Optional[str] = None, response_format: Optional[str] = None) -> Any:
        if not self.llm:
            raise RuntimeError(f"Agent {self.name} requires LLM")
        return await self.llm.generate(prompt=prompt, system_prompt=system_prompt, response_format=response_format)