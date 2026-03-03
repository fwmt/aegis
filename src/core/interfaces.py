from typing import List
from abc import ABC, abstractmethod
from src.domain.models import Possibility, AgentEvaluation
from src.domain.config import PromptRef

class IAgentProvider(ABC):
    """
    Core Contract for AI Agents.
    This ensures Model-Agnosticism and Anti-fragility. 
    Any new AI Model (M40, local LLM, Anthropic, etc) just needs to implement this interface.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """The identifier of the provider (e.g. 'openai', 'anthropic')"""
        pass

    @abstractmethod
    async def evaluate(self, possibility, role: str, prompt_ref) -> AgentEvaluation: ...

    @abstractmethod
    async def synthesize(self, possibility, evaluations, prompt_ref) -> dict:
        """
        Generates a concise synthesis of the multi-agent debate.
        Expected keys: synthesis_summary, tradeoffs_explicit, points_of_disagreement
        """
        ...
