from functools import lru_cache
from typing import Annotated
from fastapi import Depends
import os
import logging
from dotenv import load_dotenv

# Load .env if present
load_dotenv()

logger = logging.getLogger(__name__)

from src.use_cases.decision_engine import DecisionIntelligenceEngine
from src.use_cases.application_service import AegisApplicationService
from src.domain.services import GovernanceService
from src.domain.policy_engine import PolicyEngine
from src.adapters.registry import ProviderRegistry
from src.adapters.repositories import InMemoryRepository
from src.adapters.openai_provider import OpenAIProvider
from src.adapters.anthropic_provider import AnthropicProvider
from src.adapters.gemini_provider import GeminiProvider
from src.adapters.mock_providers import LocalModelProvider
from src.adapters.ollama_provider import OllamaProvider
from src.adapters.lmstudio_provider import LMStudioProvider

from src.infrastructure.telemetry.telemetry_provider import TelemetryProviderWrapper

@lru_cache()
def get_provider_registry() -> ProviderRegistry:
    # We must retrieve the initialized repository (which reads AEGIS_ENV to select InMemory or Postgres)
    repo = get_repository()
    
    # Instantiate all available adapters for the gateway
    raw_providers = [
        OpenAIProvider(),
        AnthropicProvider(),
        GeminiProvider(),
        LocalModelProvider(),
        OllamaProvider(),
        LMStudioProvider()
    ]
    
    # Non-Invasively decorate all providers with Telemetry capabilities
    traced_providers = [
        TelemetryProviderWrapper(inner, repo) for inner in raw_providers
    ]
    
    return ProviderRegistry(traced_providers)

def get_decision_engine(
    registry: Annotated[ProviderRegistry, Depends(get_provider_registry)]
) -> DecisionIntelligenceEngine:
    return DecisionIntelligenceEngine(provider=registry)

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.adapters.postgres_repository import PostgresRepository

# Global engine and session factory to avoid connection pool exhaustion
_engine = None
_session_factory = None

@lru_cache()
def get_repository():
    global _engine, _session_factory
    
    env = os.environ.get("AEGIS_ENV", "prod").lower()
    
    if env == "dev":
        if _engine is None:
            # Setup Postgres for DEV
            db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5433/aegis_dev")
            
            try:
                _engine = create_engine(
                    db_url, 
                    pool_size=5, 
                    max_overflow=10,
                    connect_args={"connect_timeout": 5}
                )
                
                # AUTOMATIC SCHEMA PROVISIONING
                from src.adapters.orm import Base
                Base.metadata.create_all(_engine)
                
                _session_factory = sessionmaker(bind=_engine)
                repo = PostgresRepository(_session_factory)
                
                # Trigger DEV Seed Deterministically
                from src.api.seeder import seed_dev_environment
                seed_dev_environment(repo)
            except Exception as e:
                error_msg = str(e)
                if "password authentication failed" in error_msg:
                    print("\n" + "="*80)
                    print("DATABASE AUTHENTICATION FAILURE")
                    print("The password for user 'postgres' is incorrect.")
                    print("Please check your .env or set DATABASE_URL environment variable.")
                    print("="*80 + "\n")
                elif "connection to server at \"localhost\"" in error_msg:
                    print("\n" + "="*80)
                    print("DATABASE CONNECTION FAILURE")
                    print("Could not connect to PostgreSQL on localhost:5432.")
                    print("Is PostgreSQL running? Have you created the 'aegis_dev' database?")
                    print("Run: .\\scripts\\setup_db.ps1 to attempt auto-setup.")
                    print("="*80 + "\n")
                
                # Re-raise so FastAPI lifecycle knows startup failed
                raise
        else:
            repo = PostgresRepository(_session_factory)
            
        return repo
    else:
        # PROD default (or test depending on usage). Memory retained as placeholder per rules
        return InMemoryRepository()
    
@lru_cache()
def get_governance_service() -> GovernanceService:
    return GovernanceService()

@lru_cache()
def get_policy_engine() -> PolicyEngine:
    return PolicyEngine()

def get_app_service(
    repo: Annotated[InMemoryRepository, Depends(get_repository)],
    gov: Annotated[GovernanceService, Depends(get_governance_service)],
    pol: Annotated[PolicyEngine, Depends(get_policy_engine)]
) -> AegisApplicationService:
    return AegisApplicationService(repository=repo, governance=gov, policy=pol)
