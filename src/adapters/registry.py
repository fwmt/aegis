from typing import List, Dict, Optional
import asyncio
import logging
from src.domain.models import Possibility, AgentEvaluation
from src.domain.config import ProviderConfig, PromptRef
from src.core.interfaces import IAgentProvider

logger = logging.getLogger(__name__)

class ProviderRegistry:
    """
    Manages active, fallback, and shadow models.
    Provides complete isolation of the orchestration from any specific LLM.
    """
    
    def __init__(self, providers: List[IAgentProvider]):
        self._providers: Dict[str, IAgentProvider] = {p.name: p for p in providers}
        
    def _get_provider(self, name: str) -> IAgentProvider:
        if name not in self._providers:
            raise ValueError(f"Provider '{name}' not found in registry.")
        return self._providers[name]

    @property
    def providers(self) -> Dict[str, IAgentProvider]:
        return self._providers

    async def close(self):
        """Cleanly close all providers that support it (e.g. persistent HTTP clients)."""
        for provider in self._providers.values():
            # Support TelemetryWrapper which might wrap a provider with .close
            target = provider
            if hasattr(target, "inner"):
                target = getattr(target, "inner")
            
            if hasattr(target, "close"):
                await target.close()


    async def evaluate(
        self, 
        possibility: Possibility, 
        role: str, 
        prompt_ref: PromptRef,
        active_provider: str = "ollama",
        shadow_providers: List[str] = [],
        fallback_providers: List[str] = []
    ) -> AgentEvaluation:
        # Schedule Shadow executions without awaiting them immediately
        shadow_tasks = []
        for shadow_name in shadow_providers:
            if shadow_name in self._providers:
                shadow_tasks.append(
                    asyncio.create_task(
                        self._run_shadow(shadow_name, possibility, role, prompt_ref)
                    )
                )

        # Build fallback sequence
        execution_sequence = [active_provider] + fallback_providers
        
        last_error = None
        for provider_name in execution_sequence:
            try:
                provider = self._get_provider(provider_name)
                
                logger.info(f"Execution: [Provider: {provider_name}] [Role: {role}] [Prompt: {prompt_ref.system_prompt_id}@{prompt_ref.version}]")
                
                result = await provider.evaluate(possibility, role, prompt_ref)
                
                return result
            
            except Exception as e:
                logger.error(f"Provider {provider_name} failed: {e}")
                last_error = e
                continue
                
        raise RuntimeError(f"All configured providers failed. Last error: {last_error}")

    async def _run_shadow(self, provider_name: str, possibility: Possibility, role: str, prompt_ref: PromptRef):
        try:
            provider = self._get_provider(provider_name)
            logger.info(f"SHADOW Execution: [Provider: {provider_name}] [Role: {role}] [Prompt: {prompt_ref.system_prompt_id}@{prompt_ref.version}]")
            await provider.evaluate(possibility, role, prompt_ref)
        except Exception as e:
            logger.warning(f"Shadow Provider {provider_name} failed. Error is ignored: {e}")

    async def synthesize(self, possibility: Possibility, evaluations: List[AgentEvaluation], prompt_ref: PromptRef, active_provider: str = "ollama") -> dict:
        """
        Delegates synthesis to the active provider.
        """
        try:
            provider = self._get_provider(active_provider)
            logger.info(f"Synthesis Execution: [Provider: {active_provider}] [Prompt: {prompt_ref.system_prompt_id}@{prompt_ref.version}]")
            return await provider.synthesize(possibility, evaluations, prompt_ref)
        except Exception as e:
            logger.error(f"Synthesis failed on provider {active_provider}: {e}")
            # Fallback to a safe institutional response if synthesis fails
            return {
                "synthesis_summary": "Institutional debate concluded. Divergent agent views require human synthesis.",
                "tradeoffs_explicit": ["Speed versus structural integrity", "Innovation versus risk exposure"],
                "points_of_disagreement": ["Varying risk tolerance levels", "Life-cycle estimations discordance"]
            }
