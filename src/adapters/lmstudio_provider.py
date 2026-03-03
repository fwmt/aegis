import httpx
import json
import logging
import re
import os
from typing import Any, Dict, List, Optional

from src.domain.models import Possibility, AgentEvaluation
from src.domain.config import PromptRef
from src.adapters.base_provider import BaseProvider

logger = logging.getLogger(__name__)

class LMStudioProvider(BaseProvider):
    """
    LM Studio Adapter using OpenAI-compatible Local Server API.
    
    LM Studio typically runs at http://localhost:1234/v1
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        model_name: str = "local-model"
    ):
        base_url = base_url or os.environ.get("LMSTUDIO_HOST", "http://localhost:1234/v1")
        super().__init__(name="lmstudio", timeout_seconds=120.0, max_retries=1)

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

    def _normalize_payload(self, payload: Dict[str, Any], role: str) -> Dict[str, Any]:
        """Matches OllamaProvider's normalization for consistency."""
        payload["agent_role"] = role

        # score (0-100)
        score = payload.get("score")
        if isinstance(score, (int, float)):
            payload["score"] = max(0.0, min(float(score), 100.0))
        else:
            payload["score"] = 0.0

        # risk_exposure_score (0-10)
        risk = payload.get("risk_exposure_score")
        if isinstance(risk, (int, float)):
            if risk > 10: risk = risk / 10
            payload["risk_exposure_score"] = round(max(0.0, min(risk, 10.0)), 2)
        else:
            payload["risk_exposure_score"] = 10.0

        # confidence_level (0-1)
        confidence = payload.get("confidence_level")
        if isinstance(confidence, (int, float)):
            if confidence > 1: confidence = confidence / 100
            payload["confidence_level"] = round(max(0.0, min(confidence, 1.0)), 2)
        else:
            payload["confidence_level"] = 0.0

        # technical_justification
        justification = payload.get("technical_justification")
        if not justification or not isinstance(justification, str):
            payload["technical_justification"] = "Model output lacked a valid technical justification."

        return payload

    async def _call_model_api(self, possibility, role: str, prompt_ref) -> str:
        """Calls LM Studio /v1/chat/completions."""
        
        system_prompt = f"""
You are an institutional decision evaluator.
RETURN ONLY VALID JSON. 
Required JSON schema:
{{
  "agent_role": "{role}",
  "technical_justification": "Concise technical rationale (max 2 high-impact sentences).",
  "score": number,
  "risk_exposure_score": number,
  "expected_lifespan_months": number or null,
  "confidence_level": number
}}
"""
        user_prompt = f"Evaluate: {possibility.title}\n{possibility.description}"

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.0
        }

        try:
            response = await self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
            raw_text = data["choices"][0]["message"]["content"].strip()

            # Attempt JSON extraction
            match = re.search(r"\{.*\}", raw_text, re.DOTALL)
            if match:
                parsed = json.loads(match.group())
                normalized = self._normalize_payload(parsed, role)
                return json.dumps(normalized)

        except Exception as e:
            logger.error(f"[{self.name}] LM Studio call failed: {e}")

        # Fallback
        return json.dumps({
            "agent_role": role,
            "technical_justification": "LM Studio provider failed or returned invalid output.",
            "score": 0.0,
            "risk_exposure_score": 10.0,
            "expected_lifespan_months": None,
            "confidence_level": 0.0
        })

    async def synthesize(self, possibility, evaluations, prompt_ref) -> dict:
        """Synthesizes the multi-agent debate."""
        eval_summary = "\n".join([
            f"- [{e.agent_role}] (Score: {e.score}): {e.technical_justification}"
            for e in evaluations
        ])

        system_prompt = """
You are the Institutional Intelligence Synthesizer. Summarize the adversarial debate.
RETURN ONLY JSON. Max 250 chars for the summary.
{
  "synthesis_summary": "...",
  "tradeoffs_explicit": ["..."],
  "points_of_disagreement": ["..."]
}
"""
        user_prompt = f"Possibility: {possibility.title}\nEvaluations:\n{eval_summary}"

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.0
        }

        try:
            response = await self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            raw_text = response.json()["choices"][0]["message"]["content"].strip()
            
            match = re.search(r"\{.*\}", raw_text, re.DOTALL)
            if match:
                return json.loads(match.group())
        except Exception:
            pass

        return {
            "synthesis_summary": "Institutional debate concluded. Divergent agent views require human synthesis.",
            "tradeoffs_explicit": ["Speed versus structural integrity"],
            "points_of_disagreement": ["Risk tolerance levels"]
        }
