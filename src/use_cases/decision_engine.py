from typing import List
from src.domain.models import (
    Possibility,
    DecisionDossier,
    AgentEvaluation,
    PossibilityStatus
)
from src.domain.config import ProviderConfig
from src.core.interfaces import IAgentProvider


class DecisionIntelligenceEngine:
    """
    Application Use Case that orchestrates the multi-agent adversarial debate.

    Responsibilities:
    - Invoke multiple adversarial agent roles
    - Aggregate evaluations
    - Explicitly surface trade-offs, disagreement, and posture
    - NEVER auto-approve decisions (human-in-the-loop by design)
    """

    # Explicit adversarial roles (institutional, non-negotiable)
    AGENT_ROLES = [
        "Proponent",
        "Counter-arguer",
        "Risk & Exposure",
        "Strategic Alignment",
        "Obsolescence"
    ]

    def __init__(self, provider: IAgentProvider):
        self.provider = provider

    async def evaluate_possibility(
        self,
        possibility: Possibility,
        config: ProviderConfig
    ) -> DecisionDossier:

        # --- Provider normalization (defensive) ---
        if config.active_provider == "local_stub":
            config.active_provider = "ollama"

        if not config.prompt_ref.system_prompt_id:
            config.prompt_ref.system_prompt_id = "default"

        if not config.prompt_ref.version:
            config.prompt_ref.version = "1.0"

        evaluations: List[AgentEvaluation] = []

        # --- Sequential adversarial evaluation ---
        # (Intentionally sequential for auditability; can be parallelized later)
        for role in self.AGENT_ROLES:
            evaluation = await self.provider.evaluate(
                possibility=possibility,
                role=role,
                prompt_ref=config.prompt_ref,
                active_provider=config.active_provider,
                shadow_providers=config.shadow_providers,
                fallback_providers=config.fallback_providers
            )
            evaluations.append(evaluation)

        # --- Aggregation logic (transparent & deterministic) ---
        avg_score = sum(e.score for e in evaluations) / len(evaluations)
        highest_risk = max(e.risk_exposure_score for e in evaluations)

        # Retained Capability (CR):
        # Conservative model: risk penalizes optimism
        proposed_cr = max(0.0, avg_score - (highest_risk * 2))

        # --- Explicit synthesis (institutional posture) ---
        if highest_risk >= 7:
            decision_posture = "BLOCKED"
            blocking_reason = "High risk exposure identified by adversarial agents"
            next_required_action = "Risk mitigation or redesign"
        elif highest_risk >= 4:
            decision_posture = "CONDITIONALLY_BLOCKED"
            blocking_reason = "Moderate risk requires human validation"
            next_required_action = "Human review (Legal / Compliance / Security)"
        else:
            decision_posture = "CONDITIONALLY_APPROVABLE"
            blocking_reason = None
            next_required_action = "Human approval required"

        # --- Structured synthesis summary (UI-friendly, audit-friendly) ---
        synthesis = {
            "decision_posture": decision_posture,
            "blocking_reason": blocking_reason,
            "next_required_action": next_required_action,
            "average_score": round(avg_score, 2),
            "highest_risk": round(highest_risk, 2),
            "confidence": round(
                sum(e.confidence_level for e in evaluations) / len(evaluations),
                2
            )
        }

        # --- AI-Driven Debate Synthesis ---
        # We ask the provider to synthesize the adversarial results into a concise UI-friendly dossier
        synthesis_data = await self.provider.synthesize(
            possibility=possibility,
            evaluations=evaluations,
            prompt_ref=config.prompt_ref
        )

        dossier = DecisionDossier(
            possibility_id=possibility.id,
            agent_evaluations=evaluations,
            tradeoffs_explicit=synthesis_data.get("tradeoffs_explicit", []),
            points_of_disagreement=synthesis_data.get("points_of_disagreement", []),
            synthesis_summary=synthesis_data.get("synthesis_summary", "Multi-agent adversarial debate concluded."),
            proposed_retained_capability=round(proposed_cr, 2),

            # --- New explicit institutional fields ---
            decision_posture=decision_posture,
            blocking_reason=blocking_reason,
            next_required_action=next_required_action,
            synthesis=synthesis
        )

        # Promotion here means: eligible for governance review,
        # NOT that it was approved or executed.
        possibility.status = PossibilityStatus.PROMOTED

        return dossier