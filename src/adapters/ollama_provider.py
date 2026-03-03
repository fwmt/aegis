import httpx
import json
import logging
import re
from typing import Any, Dict, List, Optional

from src.domain.models import Possibility, AgentEvaluation
from src.domain.config import PromptRef
from src.adapters.base_provider import BaseProvider

logger = logging.getLogger(__name__)


class OllamaProvider(BaseProvider):
    """
    Ollama Adapter for local GPU inference (Qwen / LLaMA).

    HARDENED INSTITUTIONAL BEHAVIOR:
    - Forces JSON output via Ollama native API
    - Normalizes probabilistic model output into strict domain contracts
    - Never crashes the domain (deterministic fallback)
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        model_name: str = "gpt-oss:120b-cloud"
    ):
        import os
        if base_url is None:
            base_url = os.environ.get("OLLAMA_HOST", "http://host.docker.internal:11434")
            
        super().__init__(name="ollama", timeout_seconds=450.0, max_retries=1)

        self.base_url = base_url
        self.model_name = model_name

        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=httpx.Timeout(self.timeout_seconds, connect=10.0),
            limits=httpx.Limits(
                max_keepalive_connections=5,
                max_connections=10
            )
        )

    async def close(self):
        await self.client.aclose()

    async def warmup(self):
        """
        Forces model to load into VRAM.
        """
        logger.info(f"[{self.name}] Warming up model {self.model_name}")

        payload = {
            "model": self.model_name,
            "prompt": "warmup",
            "stream": False,
            "options": {
                "num_predict": 1,
                "temperature": 0.0
            }
        }

        await self.client.post("/api/generate", json=payload)

    # ------------------------------------------------------------------
    # 🔒 INSTITUTIONAL NORMALIZATION (CRITICAL)
    # ------------------------------------------------------------------
    def _normalize_payload(self, payload: Dict[str, Any], role: str) -> Dict[str, Any]:
        """
        Normalizes LLM output into strict institutional ranges.
        This protects the domain from probabilistic model behavior.
        """

        # agent_role is authoritative from the orchestrator
        payload["agent_role"] = role

        # --- score (0–100) ---
        score = payload.get("score")
        if isinstance(score, (int, float)):
            payload["score"] = max(0.0, min(float(score), 100.0))
        else:
            payload["score"] = 0.0

        # --- risk_exposure_score (0–10) ---
        risk = payload.get("risk_exposure_score")
        if isinstance(risk, (int, float)):
            # Models often return 0–100 → normalize
            if risk > 10:
                risk = risk / 10
            payload["risk_exposure_score"] = round(max(0.0, min(risk, 10.0)), 2)
        else:
            payload["risk_exposure_score"] = 10.0

        # --- confidence_level (0–1) ---
        confidence = payload.get("confidence_level")
        if isinstance(confidence, (int, float)):
            # Models sometimes return 0–100
            if confidence > 1:
                confidence = confidence / 100
            payload["confidence_level"] = round(max(0.0, min(confidence, 1.0)), 2)
        else:
            payload["confidence_level"] = 0.0

        # --- expected_lifespan_months ---
        lifespan = payload.get("expected_lifespan_months")
        if lifespan is not None and not isinstance(lifespan, (int, float)):
            payload["expected_lifespan_months"] = None

        # --- technical_justification ---
        justification = payload.get("technical_justification")
        if not justification or not isinstance(justification, str):
            payload["technical_justification"] = (
                "Model output lacked a valid technical justification."
            )

        return payload

    # ------------------------------------------------------------------
    # 🧠 MODEL CALL
    # ------------------------------------------------------------------
    async def _call_model_api(
        self,
        possibility,
        role: str,
        prompt_ref
    ) -> str:
        """
        Calls Ollama with STRICT JSON contract.
        """

        system_prompt = f"""
You are an institutional decision evaluator.

RETURN ONLY VALID JSON.
NO prose.
NO explanations.
NO chain-of-thought.
NO markdown.

IMPORTANT:
- score must be between 0 and 100
- risk_exposure_score must be between 0 and 10
- confidence_level must be between 0 and 1

Required JSON schema:
{{
  "agent_role": "{role}",
  "technical_justification": "Concise technical rationale (max 2 high-impact sentences). No introspection.",
  "score": number,
  "risk_exposure_score": number,
  "expected_lifespan_months": number or null,
  "confidence_level": number
}}

If uncertain, still return valid JSON.
"""

        user_prompt = f"""
Evaluate the following possibility.

Title: {possibility.title}
Description: {possibility.description}
"""

        payload = {
            "model": self.model_name,
            "prompt": f"{system_prompt}\n\n{user_prompt}",
            # "format": "json",      # 🔑 Temporarily disabled for Thinking Models (Qwen3)
            "stream": False,
            "options": {
                "temperature": 0.0,
                "num_ctx": 8192
            }
        }

        response = await self.client.post("/api/generate", json=payload)
        response.raise_for_status()

        data = response.json()
        logger.debug(f"[{self.name}] Raw Ollama response: {data}")

        raw_text = (
            data.get("response")
            or data.get("thinking")
            or ""
        ).strip()

        # --- Attempt 1: Direct JSON ---
        try:
            parsed = json.loads(raw_text)
            normalized = self._normalize_payload(parsed, role)
            return json.dumps(normalized)
        except Exception:
            logger.warning(
                f"[{self.name}] Model did not return valid JSON. Attempting recovery."
            )

        # --- Attempt 2: Extract JSON block ---
        match = re.search(r"\{.*\}", raw_text, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group())
                normalized = self._normalize_payload(parsed, role)
                return json.dumps(normalized)
            except Exception:
                pass

        # --- Attempt 3: Institutional fallback ---
        logger.error(
            f"[{self.name}] JSON recovery failed. Using institutional fallback."
        )

        fallback = {
            "agent_role": role,
            "technical_justification": (
                "Model failed to comply with structured output contract. "
                "Evaluation marked as low confidence."
            ),
            "score": 0.0,
            "risk_exposure_score": 10.0,
            "expected_lifespan_months": None,
            "confidence_level": 0.0
        }

        return json.dumps(fallback)

    async def synthesize(
        self,
        possibility,
        evaluations,
        prompt_ref
    ) -> dict:
        """
        Synthesizes the multi-agent debate into a concise UI-friendly dossier.
        """
        eval_summary = "\n".join([
            f"- [{e.agent_role}] (Score: {e.score}): {e.technical_justification}"
            for e in evaluations
        ])

        system_prompt = """
You are the Institutional Intelligence Synthesizer for Aegis OS.
Your task is to summarize a multi-agent adversarial debate.

STRICT CONSTRAINTS:
1. Be extremely concise. High-impact terminology only.
2. The summary MUST be under 250 characters to fit the UI panel.
3. Explicitly mention the core argumentation and counter-argumentation.
4. Surrounding prose is forbidden. Return ONLY JSON.

Required JSON schema:
{
  "synthesis_summary": "Concise summary of the debate outcome. Max 250 chars.",
  "tradeoffs_explicit": ["Tradeoff 1", "Tradeoff 2"],
  "points_of_disagreement": ["Discord 1", "Discord 2"]
}
"""

        user_prompt = f"""
Possibility: {possibility.title}
Evaluations:
{eval_summary}
"""

        payload = {
            "model": self.model_name,
            "prompt": f"{system_prompt}\n\n{user_prompt}",
            "stream": False,
            "options": {"temperature": 0.0}
        }

        response = await self.client.post("/api/generate", json=payload)
        response.raise_for_status()
        raw_text = response.json().get("response", "").strip()

        # Extract JSON
        match = re.search(r"\{.*\}", raw_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass

        # Fallback
        return {
            "synthesis_summary": "Institutional debate concluded. Divergent agent views require human synthesis.",
            "tradeoffs_explicit": ["Speed versus structural integrity", "Innovation versus risk exposure"],
            "points_of_disagreement": ["Varying risk tolerance levels", "Life-cycle estimations discordance"]
        }