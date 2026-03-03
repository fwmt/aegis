import pytest
import os
import uuid
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker

from src.api.dependencies import get_repository
from src.adapters.postgres_repository import PostgresRepository
from src.adapters.orm import DBDecision, Base
from src.domain.models import Decision, DecisionLevel, DecisionHorizon, DecisionStatus

# Override env for test
os.environ["AEGIS_ENV"] = "dev"
db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/aegis_dev")
engine = create_engine(db_url)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="module")
def setup_db():
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    yield
    # Keep data for manual inspection or drop if strict reset needed
    # Base.metadata.drop_all(bind=engine)

def test_postgres_repository_is_injected():
    import os
    os.environ["AEGIS_ENV"] = "dev"
    get_repository.cache_clear()
    repo = get_repository()
    assert isinstance(repo, PostgresRepository)

def test_postgres_append_only_immutability(setup_db):
    """
    Simulates a Decision state change and validates that the ORM did NOT execute an UPDATE,
    but instead inserted a new row (event) for the same UUID.
    """
    repo = PostgresRepository(TestingSessionLocal)
    
    decision_id = uuid.uuid4()
    possibility_id = uuid.uuid4()
    decisor_id = uuid.uuid4()
    
    # 1. Initial State
    decision = Decision(
        id=decision_id,
        title="Test Immutability",
        possibility_id=possibility_id,
        level=DecisionLevel.L1,
        horizon=DecisionHorizon.NOW,
        decisor_id=decisor_id,
        status=DecisionStatus.PENDING
    )
    repo.save_decision(decision)
    
    # 2. State Change (e.g., Execution)
    decision.status = DecisionStatus.EXECUTED
    repo.save_decision(decision)
    
    # 3. Validation via pure SQL
    with engine.connect() as conn:
        # Count rows for this exact UUID
        result = conn.execute(
            text("SELECT COUNT(*) FROM decisions WHERE id = :id"),
            {"id": decision_id}
        )
        row_count = result.scalar()
        
        # We must have EXACTLY 2 rows for the same entity ID
        assert row_count == 2, f"Expected 2 rows for append-only, got {row_count}"
        
        # 4. Validation via Repository Domain Fetch
        fetched_decision = repo.get_decision(decision_id)
        
        # The repository should correctly return the LATEST state
        assert fetched_decision is not None
        assert fetched_decision.id == decision_id
        assert fetched_decision.status == DecisionStatus.EXECUTED

    # 5. Contract Immutability validation (should fail to overwrite)
    from src.domain.models import DecisionContract
    contract = DecisionContract(
        decision_id=decision_id, intention="Test", scope_included="All",
        scope_excluded="None", review_clause="None", cr_proposed=1.0, 
        cr_accepted=1.0, human_justification="Test"
    )
    repo.save_contract(contract)
    
    # Attempting to save a mutated version of the EXACT same contract object must blow up natively
    contract.intention = "Hacked Intention"
    with pytest.raises(ValueError, match="Contract appending violation"):
        repo.save_contract(contract)
