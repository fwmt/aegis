"""
INSTITUTIONAL SERVICE
======================
Manages FoundationalAct, SystemEnvironment authority,
and lifecycle gating. Does NOT modify existing Domain/Governance.
"""
import os
import uuid
from typing import Optional, List, Dict
from datetime import datetime

from src.domain.institutional import (
    FoundationalAct, SystemEnvironment, SystemLifecycle,
    AIConfiguration, AISuggestion, AISuggestionType
)
from src.domain.models import SystemState


class InstitutionalService:
    """
    Manages the institutional lifecycle of the system.
    Enforces: no Possibility/Decision before FoundationalAct.
    """

    def __init__(self, repository):
        self.repo = repository

    def get_environment(self) -> SystemEnvironment:
        env = os.environ.get("AEGIS_ENV", "prod").lower()
        # test and dev both operate as DEV institutionally
        return SystemEnvironment.DEV if env in ("dev", "test") else SystemEnvironment.PROD

    def get_lifecycle(self) -> SystemLifecycle:
        act = self.repo.get_foundational_act()
        if act is None:
            return SystemLifecycle.UNINITIALIZED
        return SystemLifecycle.INITIALIZED

    def get_foundational_act(self) -> Optional[FoundationalAct]:
        return self.repo.get_foundational_act()

    def create_foundational_act(self, act: FoundationalAct) -> FoundationalAct:
        """Create the single FoundationalAct. Rejects if one already exists."""
        existing = self.repo.get_foundational_act()
        if existing is not None:
            raise ValueError("FoundationalAct already exists. The institution has been born.")

        env = self.get_environment()
        if env == SystemEnvironment.PROD and act.is_dev:
            raise ValueError("DEV FoundationalAct cannot be created in PROD environment.")

        self.repo.save_foundational_act(act)
        return act

    def can_create_possibilities(self) -> bool:
        """Possibilities are only allowed after FoundationalAct."""
        return self.get_lifecycle() == SystemLifecycle.INITIALIZED

    def get_system_status(self, governance_state: SystemState) -> Dict:
        """Build the full system status report. Read-only, no side effects."""
        env = self.get_environment()
        lifecycle = self.get_lifecycle()
        act = self.get_foundational_act()

        # AI classified by explicit institutional role
        from src.domain.institutional import AIInstitutionalRole

        ai_types = {
            AIInstitutionalRole.DECISION_INTELLIGENCE.value: {
                "label": "Decision Intelligence",
                "impact": "decision-critical",
                "active": None,
                "shadow": [],
                "providers": []
            },
            AIInstitutionalRole.ANALYTICAL_SIMULATION.value: {
                "label": "Analytical / Simulation",
                "impact": "advisory",
                "providers": []
            },
            AIInstitutionalRole.OBSERVABILITY_AUDIT.value: {
                "label": "Observability / Audit",
                "impact": "institutional-memory",
                "providers": []
            },
            AIInstitutionalRole.EXPERIMENTAL_LOCAL.value: {
                "label": "Experimental / Local",
                "impact": "non-critical",
                "providers": []
            }
        }

        if act:
            for p in act.ai_configuration.declared_providers:
                role_key = p.institutional_role.value
                
                provider_data = {
                    "provider": p.provider_name,
                    "status": "active" if p.is_active else "standby",
                    "authority": "NONE",
                    "entry_stage": p.entry_stage,
                    "inputs": p.inputs,
                    "outputs": p.outputs
                }

                if p.institutional_role == AIInstitutionalRole.DECISION_INTELLIGENCE:
                    if p.is_active:
                        provider_data["status"] = "online"
                        ai_types[role_key]["active"] = provider_data
                    elif p.is_shadow:
                        provider_data["status"] = "standby"
                        ai_types[role_key]["shadow"].append(provider_data)
                    else:
                        ai_types[role_key]["providers"].append(provider_data)
                else:
                    ai_types[role_key]["providers"].append(provider_data)

        warnings = []
        if lifecycle == SystemLifecycle.UNINITIALIZED:
            warnings.append("System has no FoundationalAct. Lifecycle is UNINITIALIZED.")
        if governance_state == SystemState.SAFE_MODE:
            warnings.append("System is in SAFE_MODE. Decision execution suspended.")

        return {
            "environment": env.value,
            "lifecycle": lifecycle.value,
            "governance_state": governance_state.value,
            "foundational_act": {
                "present": act is not None,
                "organization": act.organization_name if act else None,
                "holding": act.holding_name if act else None,
                "created_at": act.created_at.isoformat() if act else None,
                "is_dev": act.is_dev if act else None
            },
            "database": {
                "status": "connected",
                "type": "postgresql" if env == SystemEnvironment.DEV else "in-memory"
            },
            "api": {
                "status": "healthy",
                "version": "1.0.0"
            },
            "ai_types": ai_types,
            "observability": {
                "telemetry": "active",
                "access_logs": "active"
            },
            "warnings": warnings
        }


class AISelfAuditService:
    """
    AI self-audit: generates SUGGESTIONS ONLY. Never executes.
    Requires explicit human decision via Possibility → Decision.
    """

    def analyze_and_suggest(
        self,
        cr_timeline: List[float],
        signal_red_count: int,
        signal_yellow_count: int,
        active_provider: str,
        shadow_providers: List[str]
    ) -> List[AISuggestion]:
        suggestions = []

        # CR drift check
        if len(cr_timeline) >= 3:
            recent = cr_timeline[-3:]
            avg_recent = sum(recent) / len(recent)
            if avg_recent < 60:
                suggestions.append(AISuggestion(
                    suggestion_type=AISuggestionType.INVESTIGATE_DRIFT,
                    reasoning=f"Average CR over last 3 periods is {avg_recent:.1f}, below threshold of 60.",
                    data={"avg_cr": str(round(avg_recent, 1)), "threshold": "60"}
                ))

        # High red signal frequency
        if signal_red_count > 5:
            suggestions.append(AISuggestion(
                suggestion_type=AISuggestionType.UPDATE_GUARDRAILS,
                reasoning=f"{signal_red_count} RED PolicySignals detected. Guardrail review recommended.",
                data={"red_count": str(signal_red_count)}
            ))

        # No shadow providers
        if not shadow_providers:
            suggestions.append(AISuggestion(
                suggestion_type=AISuggestionType.ADD_SHADOW,
                reasoning="No shadow providers configured. Institutional resilience requires at least one shadow.",
                data={"active": active_provider}
            ))

        return suggestions
