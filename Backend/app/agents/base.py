from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class AgentResult(BaseModel):
    status: str
    provenance: dict[str, Any]
    output: dict[str, Any]
    errors: list[str] = []


class BaseAgent(ABC):
    name: str

    @abstractmethod
    def execute(self, input_data: dict[str, Any]) -> AgentResult:
        raise NotImplementedError

