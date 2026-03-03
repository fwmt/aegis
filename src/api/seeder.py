from typing import Any
import uuid

from src.adapters.postgres_repository import PostgresRepository
from src.domain.models import (
    User, RoleAssignment, RoleType, ScopeLevel, RoleScope, UserStatus,
    Possibility, PossibilityOrigin, PossibilityStatus, CapabilityTag
)
from src.domain.institutional import (
    FoundationalAct, SystemEnvironment, AIConfiguration,
    AIInstitutionalRole, AIProviderDeclaration
)

def seed_dev_environment(repo: PostgresRepository) -> None:
    """
    Deterministically seeds the development environment with a Founder User,
    FoundationalAct, and semantically rich Possibilities. DEV ONLY. Idempotent.
    """
    
    # Founder mock UUID used across the frontend explicitly
    mock_founder_id = uuid.UUID("550e8400-e29b-41d4-a716-446655440000")
    mock_legal_id = uuid.UUID("660e8400-e29b-41d4-a716-446655440001")
    mock_fin_id = uuid.UUID("770e8400-e29b-41d4-a716-446655440002")
    
    # 1. Seed Users
    if not repo.get_user(mock_founder_id):
        repo.save_user(User(id=mock_founder_id, name="Mock Founder", email="founder@aegis.os", status=UserStatus.ACTIVE))
        repo.save_role(RoleAssignment(user_id=mock_founder_id, role=RoleType.DECISOR, scope=RoleScope(level=ScopeLevel.HOLDING)))

    if not repo.get_user(mock_legal_id):
        repo.save_user(User(id=mock_legal_id, name="Legal Counsel", email="legal@aegis.os", status=UserStatus.ACTIVE))
        repo.save_role(RoleAssignment(user_id=mock_legal_id, role=RoleType.GUARDIAN, scope=RoleScope(level=ScopeLevel.HOLDING)))

    if not repo.get_user(mock_fin_id):
        repo.save_user(User(id=mock_fin_id, name="Financial Officer", email="finance@aegis.os", status=UserStatus.ACTIVE))
        repo.save_role(RoleAssignment(user_id=mock_fin_id, role=RoleType.REVIEWER, scope=RoleScope(level=ScopeLevel.HOLDING)))
    
    # 2. Seed FoundationalAct
    if repo.get_foundational_act() is None:
        act = FoundationalAct(
            environment=SystemEnvironment.DEV,
            organization_name="Aegis Development",
            holding_name="AEGIS HOLDING DEV",
            initial_decisors=[mock_founder_id],
            initial_capabilities=["C1", "C2", "C3", "C4", "C5", "C6", "C7"],
            ai_configuration=AIConfiguration(
                declared_providers=[
                    AIProviderDeclaration(
                        provider_name="ollama_llama3.1",
                        institutional_role=AIInstitutionalRole.DECISION_INTELLIGENCE,
                        entry_stage="AnalysisPipeline",
                        inputs=["Possibility"],
                        outputs=["DecisionDossier"],
                        is_active=False
                    ),
                    AIProviderDeclaration(
                        provider_name="lmstudio",
                        institutional_role=AIInstitutionalRole.DECISION_INTELLIGENCE,
                        entry_stage="AnalysisPipeline",
                        inputs=["Possibility"],
                        outputs=["DecisionDossier"],
                        is_active=True
                    )
                ],
                prompt_ref="aegis_prompt@v1",
                guardrails=["no_pii", "no_bias", "institutional_memory"]
            ),
            declaration="Aegis OS Development Environment Establishment Act.",
            is_dev=True
        )
        repo.save_foundational_act(act)

    # 3. Seed Possibilities (Semantic Content)
    scenarios = [
        {
            "id": uuid.UUID("a1a1a1a1-a1a1-a1a1-a1a1-a1a1a1a1a1a1"),
            "title": "Project Chronos: Automated Latency Arbitrage",
            "description": "Implementation of a high-frequency trading sub-module using quantum-resistant encryption. Aim: 15% margin increase via 2ms latency reduction in EMEA markets.",
            "capabilities": [CapabilityTag.C1, CapabilityTag.C5]
        },
        {
            "id": uuid.UUID("b2b2b2b2-b2b2-b2b2-b2b2-b2b2b2b2b2b2"),
            "title": "Aegis Mars: Infrastructure Blueprint v1",
            "description": "Establishing the first digital sovereign zone on Mars (Simulated). Requires coordination of autonomous robotics and solar-powered data centers.",
            "capabilities": [CapabilityTag.C2, CapabilityTag.C7]
        },
        {
            "id": uuid.UUID("c3c3c3c3-c3c3-c3c3-c3c3-c3c3c3c3c3c3"),
            "title": "Neutrality Protocol: Ethical AI Governance",
            "description": "Standardizing the model weights audit process across all institutional AI providers to prevent political or corporate bias in decision synthesis.",
            "capabilities": [CapabilityTag.C3, CapabilityTag.C6]
        }
    ]

    for scenario in scenarios:
        if not repo.get_possibility(scenario["id"]):
            repo.save_possibility(Possibility(
                id=scenario["id"],
                title=scenario["title"],
                description=scenario["description"],
                origin=PossibilityOrigin.HUMAN,
                proposed_by=mock_founder_id,
                capabilities=scenario["capabilities"],
                status=PossibilityStatus.DRAFT
            ))
